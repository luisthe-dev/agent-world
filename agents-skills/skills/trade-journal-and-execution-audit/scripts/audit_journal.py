#!/usr/bin/env python3
"""Trade journal execution audit: slippage, MAE/MFE, attribution, tilt flags, and broker reconciliation."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import statistics
import sys


def load_rows(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if path.suffix.lower() == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        return data if isinstance(data, list) else data.get("trades", [])
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def parse_adherence(val: object) -> bool | None:
    if isinstance(val, bool):
        return val
    flag = str(val).strip().lower()
    if flag in {"true", "1", "yes", "y"}:
        return True
    if flag in {"false", "0", "no", "n"}:
        return False
    return None


def opt_float(row: dict, key: str) -> float | None:
    val = row.get(key)
    if val in (None, ""):
        return None
    return float(val)


def summarize_group(r_list: list[float]) -> dict:
    n = len(r_list)
    wins = sum(1 for x in r_list if x > 0)
    return {
        "trades": n,
        "win_rate": round(wins / n, 4) if n else 0.0,
        "mean_r": round(sum(r_list) / n, 4) if n else 0.0,
        "total_r": round(sum(r_list), 4),
    }


def audit_journal(rows: list[dict], broker_net_pnl: float | None = None, recon_tol: float = 0.05) -> dict:
    if not rows:
        return {"n_trades": 0, "warnings": ["Empty journal."]}

    r_vals: list[float] = []
    net_pnls: list[float] = []
    risks: list[float] = []
    costs: list[float] = []
    slippages_bps: list[float] = []
    mae_vals: list[float] = []
    mfe_vals: list[float] = []
    givebacks: list[float] = []
    adherent_count = 0
    assessed_count = 0

    by_setup: dict[str, list[float]] = defaultdict(list)
    by_regime: dict[str, list[float]] = defaultdict(list)
    by_symbol: dict[str, list[float]] = defaultdict(list)
    by_session: dict[str, list[float]] = defaultdict(list)

    for row in rows:
        risk = float(row.get("risk_amount", 1.0) or 1.0)
        net_pnl = float(row.get("net_pnl", 0.0) or 0.0)
        cost = abs(float(row.get("cost", 0.0) or 0.0))
        r_mult = opt_float(row, "r_multiple")
        if r_mult is None:
            r_mult = net_pnl / risk if risk > 0 else 0.0

        r_vals.append(r_mult)
        net_pnls.append(net_pnl)
        risks.append(risk)
        costs.append(cost)

        adherence = parse_adherence(row.get("rule_adherent"))
        if adherence is not None:
            assessed_count += 1
            adherent_count += int(adherence)

        p_entry = opt_float(row, "planned_entry")
        f_entry = opt_float(row, "filled_entry")
        direction = str(row.get("direction", "long")).lower()
        if p_entry and f_entry and p_entry > 0:
            # Positive slippage_bps means adverse (worse fill than planned)
            adverse = (f_entry - p_entry) if direction == "long" else (p_entry - f_entry)
            slippages_bps.append((adverse / p_entry) * 10000.0)

        mae = opt_float(row, "mae_r")
        mfe = opt_float(row, "mfe_r")
        if mae is not None:
            mae_vals.append(abs(mae))
        if mfe is not None:
            mfe_vals.append(mfe)
            givebacks.append(mfe - r_mult)

        by_setup[str(row.get("setup") or "untagged")].append(r_mult)
        by_regime[str(row.get("regime") or "untagged")].append(r_mult)
        by_symbol[str(row.get("symbol") or "untagged").upper()].append(r_mult)
        by_session[str(row.get("session") or "untagged").lower()].append(r_mult)

    n = len(rows)
    total_pnl = sum(net_pnls)
    total_cost = sum(costs)
    total_risk = sum(risks)
    adherence_rate = adherent_count / assessed_count if assessed_count else None

    # Tilt / behavioral flags
    warnings: list[str] = []
    median_risk = statistics.median(risks) if risks else 0.0
    post_loss_spikes = 0
    for i in range(1, n):
        if r_vals[i - 1] < 0 and median_risk > 0 and risks[i] > median_risk * 1.25:
            post_loss_spikes += 1
    if post_loss_spikes > 0:
        warnings.append(f"Detected {post_loss_spikes} post-loss risk sizing spike(s) (>1.25x median risk).")
    if assessed_count < n:
        warnings.append(f"Rule adherence is unknown for {n - assessed_count} of {n} trades.")
    if adherence_rate is not None and adherence_rate < 0.90:
        warnings.append(f"Rule adherence ({adherence_rate:.1%}) is below 90% threshold.")

    avg_slippage_bps = sum(slippages_bps) / len(slippages_bps) if slippages_bps else None
    if avg_slippage_bps is not None and avg_slippage_bps > 3.0:
        warnings.append(f"Elevated adverse entry slippage ({avg_slippage_bps:.2f} bps).")

    reconciliation = None
    if broker_net_pnl is not None:
        diff = round(total_pnl - broker_net_pnl, 4)
        reconciled = abs(diff) <= recon_tol
        reconciliation = {
            "journal_net_pnl": round(total_pnl, 4),
            "broker_net_pnl": round(broker_net_pnl, 4),
            "difference": diff,
            "reconciled": reconciled,
        }
        if not reconciled:
            warnings.append(f"Broker reconciliation mismatch: diff={diff} (tolerance={recon_tol}).")

    wins = [x for x in r_vals if x > 0]
    losses = [x for x in r_vals if x < 0]
    pf = (sum(wins) / abs(sum(losses))) if losses else (float("inf") if wins else 0.0)

    return {
        "n_trades": n,
        "summary": {
            "win_rate": round(len(wins) / n, 4),
            "mean_r": round(sum(r_vals) / n, 4),
            "total_r": round(sum(r_vals), 4),
            "total_net_pnl": round(total_pnl, 4),
            "total_cost": round(total_cost, 4),
            "cost_pct_of_risk": round((total_cost / total_risk) * 100.0, 2) if total_risk > 0 else 0.0,
            "profit_factor": round(pf, 4) if pf != float("inf") else "inf",
            "rule_adherence_rate": round(adherence_rate, 4) if adherence_rate is not None else None,
            "rule_adherence_assessed_count": assessed_count,
            "rule_adherence_unknown_count": n - assessed_count,
        },
        "execution": {
            "avg_adverse_slippage_bps": round(avg_slippage_bps, 3) if avg_slippage_bps is not None else None,
            "avg_mae_r": round(sum(mae_vals) / len(mae_vals), 4) if mae_vals else None,
            "avg_mfe_r": round(sum(mfe_vals) / len(mfe_vals), 4) if mfe_vals else None,
            "avg_giveback_r": round(sum(givebacks) / len(givebacks), 4) if givebacks else None,
        },
        "attribution": {
            "by_setup": {k: summarize_group(v) for k, v in sorted(by_setup.items())},
            "by_regime": {k: summarize_group(v) for k, v in sorted(by_regime.items())},
            "by_symbol": {k: summarize_group(v) for k, v in sorted(by_symbol.items())},
            "by_session": {k: summarize_group(v) for k, v in sorted(by_session.items())},
        },
        "reconciliation": reconciliation,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Audit trade journal execution quality and attribution.")
    p.add_argument("--input", required=True, help="Path to CSV, JSON, or JSONL journal")
    p.add_argument("--broker-net-pnl", type=float, default=None, help="Broker statement net P&L for reconciliation")
    p.add_argument("--recon-tol", type=float, default=0.05, help="Reconciliation tolerance in account currency")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    rows = load_rows(Path(args.input))
    report = audit_journal(rows, args.broker_net_pnl, args.recon_tol)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        s = report.get("summary", {})
        rate = s.get("rule_adherence_rate")
        adherence = f"{rate:.1%} of {s['rule_adherence_assessed_count']} assessed" if rate is not None else "unknown"
        print(
            f"Trades: {report['n_trades']} | Net P&L: {s.get('total_net_pnl', 0)} | "
            f"Total R: {s.get('total_r', 0)} | Mean R: {s.get('mean_r', 0)} | Adherence: {adherence}"
        )
        if report.get("warnings"):
            print("Warnings:")
            for w in report["warnings"]:
                print(f"  - {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
