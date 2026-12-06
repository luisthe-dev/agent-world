#!/usr/bin/env python3
"""Deterministic intraday setup qualifier against regime, freshness, spread/ATR, blackout, and R:R gates."""
from __future__ import annotations

import argparse
from decimal import Decimal
import json
import sys


PLAYBOOK_REGIMES: dict[str, set[str]] = {
    "session-breakout": {"trend", "transition"},
    "trend-pullback": {"trend"},
    "liquidity-sweep": {"range", "transition"},
    "volatility-expansion": {"trend", "transition"},
    "news-fade": {"spike"},
}


def d(v: str | float | int) -> Decimal:
    return Decimal(str(v))


def qualify_setup(args: argparse.Namespace) -> dict:
    entry = d(args.entry)
    stop = d(args.stop)
    target = d(args.target)
    spread = d(args.spread)
    atr = d(args.atr)
    max_spread_atr = d(args.max_spread_atr)
    min_rr = d(args.min_rr)

    blocks: list[str] = []

    allowed_regimes = PLAYBOOK_REGIMES[args.playbook]
    if args.regime not in allowed_regimes:
        blocks.append(
            f"Regime '{args.regime}' is incompatible with '{args.playbook}' (allowed: {sorted(allowed_regimes)})."
        )

    if args.quote_age_sec > args.max_quote_age_sec:
        blocks.append(f"Quote age {args.quote_age_sec}s exceeds freshness limit {args.max_quote_age_sec}s.")

    if args.minutes_to_high_impact is not None and args.playbook != "news-fade":
        if abs(args.minutes_to_high_impact) <= args.blackout_min:
            blocks.append(
                f"Inside high-impact macro blackout window ({args.minutes_to_high_impact} min vs +/-{args.blackout_min} min)."
            )

    if args.direction == "long":
        risk_dist = entry - stop
        reward_dist = target - entry
    else:
        risk_dist = stop - entry
        reward_dist = entry - target

    if risk_dist <= 0:
        blocks.append("Invalid stop placement: stop must be on the protective side of entry.")
    if reward_dist <= 0:
        blocks.append("Invalid target placement: target must be on the profitable side of entry.")

    spread_atr_ratio = (spread / atr) if atr > 0 else Decimal("999")
    if atr <= 0:
        blocks.append("ATR must be positive.")
    elif spread_atr_ratio > max_spread_atr:
        blocks.append(
            f"Spread/ATR ratio ({spread_atr_ratio.quantize(Decimal('0.001'))}) exceeds cap ({max_spread_atr})."
        )

    net_reward = reward_dist - spread
    net_risk = risk_dist + spread
    net_rr = (net_reward / net_risk) if (net_risk > 0 and net_reward > 0) else Decimal("0")
    if net_rr < min_rr:
        blocks.append(f"Net reward-to-risk ({net_rr.quantize(Decimal('0.01'))}) < minimum ({min_rr}).")

    if args.model_prob is not None and args.min_model_prob is not None:
        if args.model_prob < args.min_model_prob:
            blocks.append(
                f"Quant model probability ({args.model_prob:.3f}) < abstention threshold ({args.min_model_prob:.3f})."
            )

    verdict = "QUALIFIED_FOR_SIZING" if not blocks else "STAND_ASIDE"
    return {
        "verdict": verdict,
        "symbol": args.symbol.upper(),
        "playbook": args.playbook,
        "direction": args.direction,
        "regime": args.regime,
        "levels": {
            "entry": str(entry),
            "stop": str(stop),
            "target": str(target),
            "risk_distance": str(risk_dist),
            "reward_distance": str(reward_dist),
            "net_rr": str(net_rr.quantize(Decimal("0.01"))),
        },
        "friction": {
            "spread": str(spread),
            "atr": str(atr),
            "spread_atr_ratio": str(spread_atr_ratio.quantize(Decimal("0.0001"))),
        },
        "quote_age_sec": args.quote_age_sec,
        "blocks": blocks,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Qualify an intraday setup against regime, cost, blackout, and R:R gates.")
    p.add_argument("--symbol", required=True)
    p.add_argument("--playbook", choices=sorted(PLAYBOOK_REGIMES.keys()), required=True)
    p.add_argument("--direction", choices=("long", "short"), required=True)
    p.add_argument("--regime", choices=("trend", "range", "spike", "transition", "unknown"), required=True)
    p.add_argument("--entry", required=True)
    p.add_argument("--stop", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--spread", required=True)
    p.add_argument("--atr", required=True)
    p.add_argument("--max-spread-atr", default="0.15")
    p.add_argument("--min-rr", default="1.5")
    p.add_argument("--quote-age-sec", type=int, default=0)
    p.add_argument("--max-quote-age-sec", type=int, default=60)
    p.add_argument("--minutes-to-high-impact", type=int, default=None)
    p.add_argument("--blackout-min", type=int, default=15)
    p.add_argument("--model-prob", type=float, default=None)
    p.add_argument("--min-model-prob", type=float, default=None)
    p.add_argument("--json", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    result = qualify_setup(args)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(
            f"Verdict: {result['verdict']} | {result['symbol']} {result['direction'].upper()} "
            f"({result['playbook']} in {result['regime']}) | Net R:R = {result['levels']['net_rr']}"
        )
        if result["blocks"]:
            print("Blocking Gates:")
            for b in result["blocks"]:
                print(f"  - {b}")
    return 0 if result["verdict"] == "QUALIFIED_FOR_SIZING" else 2


if __name__ == "__main__":
    sys.exit(main())
