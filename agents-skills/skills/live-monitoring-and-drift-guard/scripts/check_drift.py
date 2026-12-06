#!/usr/bin/env python3
"""Live/demo strategy drift monitor: CUSUM, Page-Hinkley, slippage drift, and circuit breakers."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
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


def check_drift(
    rows: list[dict],
    baseline_mean_r: float,
    baseline_std_r: float,
    baseline_slippage_bps: float | None = None,
    cusum_k: float = 0.5,
    cusum_warn_h: float = 3.5,
    cusum_halt_h: float = 5.0,
    ph_delta: float = 0.05,
    ph_lambda: float = 4.0,
    max_dd_r: float = 6.0,
    max_consec_losses: int = 5,
    unknown_orders: int = 0,
    min_observations: int = 1,
) -> dict:
    if unknown_orders > 0:
        trigger = f"{unknown_orders} unresolved/unknown broker order state(s) require reconciliation first."
        return {
            "status": "HALT_ABSTAIN",
            "n_trades": len(rows),
            "triggers": [trigger],
            "halt_triggers": [trigger],
        }
    if not rows:
        return {
            "status": "INSUFFICIENT_DATA", "n_trades": 0, "min_observations": min_observations,
            "note": "No trades recorded yet.",
        }

    r_vals: list[float] = []
    slippages: list[float] = []
    for index, row in enumerate(rows, 1):
        try:
            if row.get("r_multiple") not in (None, ""):
                r_multiple = float(row["r_multiple"])
            else:
                risk = float(row["risk_amount"])
                if not math.isfinite(risk) or risk <= 0:
                    raise ValueError("risk_amount must be finite and positive")
                r_multiple = float(row["net_pnl"]) / risk
            if not math.isfinite(r_multiple):
                raise ValueError("return must be finite")
            if row.get("slippage_bps") not in (None, ""):
                slippage = float(row["slippage_bps"])
                if not math.isfinite(slippage):
                    raise ValueError("slippage must be finite")
                slippages.append(slippage)
        except (KeyError, AttributeError, TypeError, ValueError, OverflowError) as exc:
            return {
                "status": "INSUFFICIENT_DATA", "n_trades": len(rows), "min_observations": min_observations,
                "note": f"Trade {index} has missing or invalid drift evidence: {exc}.",
            }
        r_vals.append(r_multiple)

    n = len(r_vals)
    std = baseline_std_r if baseline_std_r > 0 else 1.0

    # Lower-tail standardized CUSUM (detects negative expectancy drift)
    cusum_neg = 0.0
    max_cusum_neg = 0.0
    for r in r_vals:
        z = (baseline_mean_r - r) / std
        cusum_neg = max(0.0, cusum_neg + z - cusum_k)
        max_cusum_neg = max(max_cusum_neg, cusum_neg)

    # Page-Hinkley detector for downward mean shift
    ph_sum = 0.0
    ph_min = 0.0
    ph_max_stat = 0.0
    for r in r_vals:
        ph_sum += (baseline_mean_r - r) - ph_delta
        ph_min = min(ph_min, ph_sum)
        ph_max_stat = max(ph_max_stat, ph_sum - ph_min)

    # Drawdown & consecutive losses
    cum = 0.0
    peak = 0.0
    max_dd = 0.0
    cur_consec = 0
    max_consec = 0
    for r in r_vals:
        cum += r
        peak = max(peak, cum)
        max_dd = max(max_dd, peak - cum)
        if r < 0:
            cur_consec += 1
            max_consec = max(max_consec, cur_consec)
        else:
            cur_consec = 0

    realized_mean_r = sum(r_vals) / n
    z_score = (realized_mean_r - baseline_mean_r) / (std / math.sqrt(n))

    halt_triggers: list[str] = []
    warn_triggers: list[str] = []

    if max_dd >= max_dd_r:
        halt_triggers.append(f"Drawdown circuit breaker hit: {max_dd:.2f}R >= {max_dd_r}R.")
    if cur_consec >= max_consec_losses:
        halt_triggers.append(f"Consecutive loss breaker hit: {cur_consec} >= {max_consec_losses}.")
    if cusum_neg >= cusum_halt_h:
        halt_triggers.append(f"Negative expectancy CUSUM breached halt threshold ({cusum_neg:.2f} >= {cusum_halt_h}).")
    elif cusum_neg >= cusum_warn_h:
        warn_triggers.append(f"Negative expectancy CUSUM warning ({cusum_neg:.2f} >= {cusum_warn_h}).")

    if ph_max_stat >= ph_lambda:
        warn_triggers.append(f"Page-Hinkley downward shift detected ({ph_max_stat:.2f} >= {ph_lambda}).")

    avg_slip = (sum(slippages) / len(slippages)) if slippages else None
    if baseline_slippage_bps is not None and avg_slip is not None and baseline_slippage_bps > 0:
        if avg_slip >= baseline_slippage_bps * 2.0:
            halt_triggers.append(
                f"Realized slippage ({avg_slip:.2f} bps) >= 2.0x baseline ({baseline_slippage_bps:.2f} bps)."
            )
        elif avg_slip >= baseline_slippage_bps * 1.5:
            warn_triggers.append(
                f"Realized slippage ({avg_slip:.2f} bps) >= 1.5x baseline ({baseline_slippage_bps:.2f} bps)."
            )

    if halt_triggers:
        status = "HALT_ABSTAIN"
    elif n < min_observations:
        status = "INSUFFICIENT_DATA"
    elif warn_triggers:
        status = "WARN_REDUCE_SIZE"
    else:
        status = "OK"

    return {
        "status": status,
        "n_trades": n,
        "min_observations": min_observations,
        "metrics": {
            "realized_mean_r": round(realized_mean_r, 4),
            "baseline_mean_r": baseline_mean_r,
            "mean_z_score": round(z_score, 3),
            "current_cusum_neg": round(cusum_neg, 3),
            "max_cusum_neg": round(max_cusum_neg, 3),
            "page_hinkley_stat": round(ph_max_stat, 3),
            "current_drawdown_r": round(peak - cum, 3),
            "max_drawdown_r": round(max_dd, 3),
            "current_consec_losses": cur_consec,
            "max_consec_losses": max_consec,
            "avg_slippage_bps": round(avg_slip, 3) if avg_slip is not None else None,
        },
        "halt_triggers": halt_triggers,
        "warn_triggers": warn_triggers,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Monitor live/demo strategy drift and circuit breakers.")
    p.add_argument("--input", required=True, help="CSV, JSON, or JSONL trade log")
    p.add_argument("--baseline-mean-r", type=float, required=True)
    p.add_argument("--baseline-std-r", type=float, default=1.0)
    p.add_argument("--baseline-slippage-bps", type=float, default=None)
    p.add_argument("--cusum-k", type=float, default=0.5)
    p.add_argument("--cusum-warn-h", type=float, default=3.5)
    p.add_argument("--cusum-halt-h", type=float, default=5.0)
    p.add_argument("--ph-delta", type=float, default=0.05)
    p.add_argument("--ph-lambda", type=float, default=4.0)
    p.add_argument("--max-dd-r", type=float, default=6.0)
    p.add_argument("--max-consec-losses", type=int, default=5)
    p.add_argument("--unknown-orders", type=int, default=0)
    p.add_argument("--min-observations", type=int, default=1)
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    if args.min_observations < 1:
        p.error("--min-observations must be at least 1")

    rows = load_rows(Path(args.input))
    report = check_drift(
        rows=rows,
        baseline_mean_r=args.baseline_mean_r,
        baseline_std_r=args.baseline_std_r,
        baseline_slippage_bps=args.baseline_slippage_bps,
        cusum_k=args.cusum_k,
        cusum_warn_h=args.cusum_warn_h,
        cusum_halt_h=args.cusum_halt_h,
        ph_delta=args.ph_delta,
        ph_lambda=args.ph_lambda,
        max_dd_r=args.max_dd_r,
        max_consec_losses=args.max_consec_losses,
        unknown_orders=args.unknown_orders,
        min_observations=args.min_observations,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Status: {report['status']} | Trades: {report['n_trades']}")
        if "note" in report:
            print(report["note"])
        for t in report.get("halt_triggers", []):
            print(f"  [HALT] {t}")
        for t in report.get("warn_triggers", []):
            print(f"  [WARN] {t}")
    return {"OK": 0, "WARN_REDUCE_SIZE": 1, "HALT_ABSTAIN": 2, "INSUFFICIENT_DATA": 3}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
