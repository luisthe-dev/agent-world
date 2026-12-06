#!/usr/bin/env python3
"""Backtest qualification: DSR, walk-forward purged/embargoed splits, drawdown, and cost sensitivity."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import sys


EULER_GAMMA = 0.5772156649015329


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Acklam's rational approximation for standard normal inverse CDF."""
    if p <= 0.0 or p >= 1.0:
        raise ValueError("p must be in (0, 1)")
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d_coef = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00, 3.754408661907416e00]
    plow, phigh = 0.02425, 1.0 - 0.02425
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d_coef[0] * q + d_coef[1]) * q + d_coef[2]) * q + d_coef[3]) * q + 1.0
        )
    if p <= phigh:
        q = p - 0.5
        r = q * q
        return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
            ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0
        )
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
        (((d_coef[0] * q + d_coef[1]) * q + d_coef[2]) * q + d_coef[3]) * q + 1.0
    )


def expected_max_sharpe(n_trials: int, sr_std: float = 1.0) -> float:
    """Expected maximum non-annualized Sharpe under null across n_trials independent trials."""
    if n_trials <= 1:
        return 0.0
    z1 = norm_ppf(1.0 - 1.0 / n_trials)
    z2 = norm_ppf(1.0 - 1.0 / (n_trials * math.e))
    return sr_std * ((1.0 - EULER_GAMMA) * z1 + EULER_GAMMA * z2)


def deflated_sharpe_ratio(sr: float, n_obs: int, skew: float, kurt: float, n_trials: int) -> tuple[float, float]:
    """Bailey & Lopez de Prado (2014) Deflated Sharpe Ratio probability."""
    if n_obs <= 2:
        return 0.0, 0.0
    sr_benchmark = expected_max_sharpe(n_trials, sr_std=1.0 / math.sqrt(max(n_obs - 1, 1)))
    denom_sq = 1.0 - skew * sr + ((kurt - 1.0) / 4.0) * (sr ** 2)
    if denom_sq <= 0:
        return 0.0, sr_benchmark
    z = ((sr - sr_benchmark) * math.sqrt(n_obs - 1)) / math.sqrt(denom_sq)
    return norm_cdf(z), sr_benchmark


def build_walkforward_splits(
    total_bars: int,
    train_bars: int,
    test_bars: int,
    purge_bars: int,
    embargo_bars: int,
    anchored: bool,
) -> list[dict]:
    splits: list[dict] = []
    fold = 1
    test_start = train_bars + purge_bars
    while test_start + test_bars <= total_bars:
        train_end = test_start - purge_bars - 1
        train_start = 0 if anchored else max(0, train_end - train_bars + 1)
        test_end = test_start + test_bars - 1
        splits.append(
            {
                "fold": fold,
                "train_start": train_start,
                "train_end": train_end,
                "purge_start": train_end + 1,
                "purge_end": test_start - 1,
                "test_start": test_start,
                "test_end": test_end,
                "embargo_end": min(total_bars - 1, test_end + embargo_bars),
            }
        )
        fold += 1
        test_start = test_end + 1 + embargo_bars + purge_bars
    return splits


def load_records(path: Path) -> list[dict]:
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


def evaluate_trades(
    records: list[dict],
    trials: int,
    periods_per_year: float,
    min_trades: int,
    min_dsr: float,
    max_dd_r: float,
) -> dict:
    n = len(records)
    if n == 0:
        return {"verdict": "REJECTED", "reasons": ["No trades in input."], "n_trades": 0}

    r_vals: list[float] = []
    gross_r_vals: list[float] = []
    cost_r_vals: list[float] = []
    for index, row in enumerate(records, 1):
        in_r = row.get("r_multiple") not in ("", None)
        cost_field = "cost_r" if in_r else "cost"
        try:
            cost = float(row[cost_field])
            if not math.isfinite(cost) or (in_r and cost < 0):
                raise ValueError(f"{cost_field} must be finite and cost_r must be nonnegative")
            if in_r:
                net_r = float(row["r_multiple"])
                cost_r = cost
            else:
                risk = float(row["risk_amount"])
                if not math.isfinite(risk) or risk <= 0:
                    raise ValueError("risk_amount must be finite and positive")
                net_r = float(row["net_pnl"]) / risk
                cost_r = abs(cost) / risk
                if row.get("gross_pnl") not in ("", None):
                    gross_r_reported = float(row["gross_pnl"]) / risk
                    if not math.isclose(gross_r_reported, net_r + cost_r, abs_tol=1e-8):
                        raise ValueError("gross_pnl does not reconcile to net_pnl plus costs")
            gross_r = net_r + cost_r
            if not all(map(math.isfinite, (net_r, cost_r, gross_r))):
                raise ValueError("returns and normalized costs must be finite")
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            return {
                "verdict": "REJECTED",
                "n_trades": n,
                "reasons": [f"Trade {index} has missing or invalid return/cost evidence: {exc}."],
            }
        r_vals.append(net_r)
        gross_r_vals.append(gross_r)
        cost_r_vals.append(cost_r)

    mean_r = sum(r_vals) / n
    var_r = sum((x - mean_r) ** 2 for x in r_vals) / max(n - 1, 1)
    std_r = math.sqrt(var_r)
    skew = (
        sum(((x - mean_r) / std_r) ** 3 for x in r_vals) / n if std_r > 0 else 0.0
    )
    kurt = (
        sum(((x - mean_r) / std_r) ** 4 for x in r_vals) / n if std_r > 0 else 3.0
    )

    sr_per_trade = mean_r / std_r if std_r > 0 else 0.0
    sr_ann = sr_per_trade * math.sqrt(periods_per_year)
    dsr, sr_bench = deflated_sharpe_ratio(sr_per_trade, n, skew, kurt, trials)

    wins = [x for x in r_vals if x > 0]
    losses = [x for x in r_vals if x < 0]
    win_rate = len(wins) / n
    profit_factor = (sum(wins) / abs(sum(losses))) if losses else (float("inf") if wins else 0.0)

    # Max drawdown in R
    cum = 0.0
    peak = 0.0
    max_dd = 0.0
    for x in r_vals:
        cum += x
        if cum > peak:
            peak = cum
        dd = peak - cum
        if dd > max_dd:
            max_dd = dd

    # Cost sensitivity stress (1.0x, 1.5x, 2.0x cost)
    cost_stress = {}
    for mult in (1.0, 1.5, 2.0):
        stressed = [g - mult * c for g, c in zip(gross_r_vals, cost_r_vals)]
        cost_stress[f"{mult:.1f}x_cost_mean_r"] = round(sum(stressed) / n, 4)

    reasons: list[str] = []
    if n < min_trades:
        reasons.append(f"Trade count {n} < min_trades {min_trades}.")
    if mean_r <= 0:
        reasons.append(f"Net expectancy ({mean_r:.4f}R) is non-positive.")
    if dsr < min_dsr:
        reasons.append(f"Deflated Sharpe Ratio ({dsr:.4f}) < min_dsr ({min_dsr}).")
    if max_dd > max_dd_r:
        reasons.append(f"Max drawdown ({max_dd:.2f}R) exceeds cap ({max_dd_r}R).")
    if cost_stress["1.5x_cost_mean_r"] <= 0:
        reasons.append("Strategy turns negative under 1.5x transaction cost stress.")

    verdict = "QUALIFIED_FOR_FORWARD_EVAL" if not reasons else "REJECTED"
    return {
        "verdict": verdict,
        "n_trades": n,
        "trials_accounted": trials,
        "win_rate": round(win_rate, 4),
        "mean_r": round(mean_r, 4),
        "std_r": round(std_r, 4),
        "total_r": round(cum, 4),
        "profit_factor": round(profit_factor, 4) if math.isfinite(profit_factor) else "inf",
        "max_drawdown_r": round(max_dd, 4),
        "sharpe_per_trade": round(sr_per_trade, 4),
        "sharpe_annualized": round(sr_ann, 4),
        "skew": round(skew, 4),
        "kurtosis": round(kurt, 4),
        "dsr_probability": round(dsr, 4),
        "dsr_null_benchmark": round(sr_bench, 4),
        "cost_sensitivity": cost_stress,
        "reasons": reasons,
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Backtest qualification and purged walk-forward split utility.")
    p.add_argument("--input", help="CSV, JSON, or JSONL trade log")
    p.add_argument("--trials", type=int, default=1, help="Total strategy/parameter trials tested")
    p.add_argument("--periods-per-year", type=float, default=252.0)
    p.add_argument("--min-trades", type=int, default=30)
    p.add_argument("--min-dsr", type=float, default=0.95)
    p.add_argument("--max-dd-r", type=float, default=10.0)
    p.add_argument("--split-plan", action="store_true", help="Generate purged/embargoed walk-forward splits")
    p.add_argument("--total-bars", type=int, default=5000)
    p.add_argument("--train-bars", type=int, default=1500)
    p.add_argument("--test-bars", type=int, default=500)
    p.add_argument("--purge-bars", type=int, default=20)
    p.add_argument("--embargo-bars", type=int, default=20)
    p.add_argument("--anchored", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    if args.split_plan:
        splits = build_walkforward_splits(
            args.total_bars, args.train_bars, args.test_bars, args.purge_bars, args.embargo_bars, args.anchored
        )
        print(json.dumps({"folds": len(splits), "splits": splits}, indent=2))
        return 0

    if not args.input:
        p.error("--input is required unless --split-plan is used")

    records = load_records(Path(args.input))
    report = evaluate_trades(
        records, args.trials, args.periods_per_year, args.min_trades, args.min_dsr, args.max_dd_r
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Verdict: {report['verdict']} | Trades: {report['n_trades']} | Trials: {report.get('trials_accounted', 0)}")
        if "mean_r" in report:
            print(
                f"Mean R: {report['mean_r']} | Total R: {report['total_r']} | "
                f"Win Rate: {report['win_rate']:.1%} | PF: {report['profit_factor']} | MaxDD: {report['max_drawdown_r']}R"
            )
            print(f"DSR Prob: {report['dsr_probability']} | 1.5x Cost Mean R: {report['cost_sensitivity']['1.5x_cost_mean_r']}")
        if report["reasons"]:
            print("Failed Gates:")
            for r in report["reasons"]:
                print(f"  - {r}")
    return 0 if report["verdict"] == "QUALIFIED_FOR_FORWARD_EVAL" else 2


if __name__ == "__main__":
    sys.exit(main())
