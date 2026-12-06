#!/usr/bin/env python3
"""Exact-Decimal CFD position sizing, margin, Kelly, drawdown throttle, and factor-heat calculator."""
from __future__ import annotations

import argparse
from decimal import Decimal, ROUND_DOWN, InvalidOperation
import json
import sys


def d(value: str | int | float | Decimal) -> Decimal:
    try:
        return Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid decimal value: {value}") from exc


def round_down_step(value: Decimal, step: Decimal) -> Decimal:
    if step <= 0:
        raise ValueError("lot_step must be positive")
    return (value / step).to_integral_value(rounding=ROUND_DOWN) * step


def drawdown_throttle(drawdown_pct: Decimal) -> Decimal:
    if drawdown_pct < Decimal("3"):
        return Decimal("1.00")
    if drawdown_pct < Decimal("5"):
        return Decimal("0.75")
    if drawdown_pct < Decimal("8"):
        return Decimal("0.50")
    if drawdown_pct < Decimal("10"):
        return Decimal("0.25")
    return Decimal("0.00")


def parse_factor_risks(items: list[str]) -> dict[str, Decimal]:
    factors: dict[str, Decimal] = {}
    for item in items:
        if ":" not in item:
            raise ValueError(f"Factor risk must be FACTOR:AMOUNT, got: {item}")
        key, raw_amt = item.split(":", 1)
        factors[key.strip().upper()] = d(raw_amt.strip())
    return factors


def infer_symbol_factors(symbol: str, direction: str) -> dict[str, int]:
    """Return directional signs (+1 long factor, -1 short factor) for common 6-char FX/metals pairs."""
    clean = "".join(ch for ch in symbol.upper() if ch.isalpha())
    sign = 1 if direction == "long" else -1
    if len(clean) >= 6:
        base, quote = clean[:3], clean[3:6]
        if base in {"EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "JPY", "XAU", "XAG", "BTC", "ETH"} and quote in {
            "USD",
            "EUR",
            "GBP",
            "JPY",
            "CHF",
            "CAD",
            "AUD",
            "NZD",
            "USDT",
        }:
            return {base: sign, quote: -sign}
    return {clean or symbol.upper(): sign}


def compute_sizing(args: argparse.Namespace) -> dict:
    equity = d(args.equity)
    risk_pct = d(args.risk_pct)
    entry = d(args.entry)
    stop = d(args.stop)
    contract_size = d(args.contract_size)
    lot_step = d(args.lot_step)
    min_lot = d(args.min_lot)
    max_lot = d(args.max_lot)
    leverage = d(args.leverage)
    spread_price = d(args.spread_price)
    slippage_price = d(args.slippage_price)
    commission_per_lot = d(args.commission_per_lot)
    quote_to_acct = d(args.quote_to_acct)
    existing_risk = d(args.existing_risk)
    daily_loss_used = d(args.daily_loss_used)
    daily_loss_cap = d(args.daily_loss_cap) if args.daily_loss_cap is not None else None
    max_margin_pct = d(args.max_margin_pct)
    dd_pct = d(args.drawdown_pct)

    reasons: list[str] = []
    if equity <= 0:
        reasons.append("Equity must be positive.")
    if entry <= 0 or stop <= 0:
        reasons.append("Entry and stop prices must be positive.")
    if args.direction == "long" and stop >= entry:
        reasons.append("For a long trade, stop must be strictly below entry.")
    if args.direction == "short" and stop <= entry:
        reasons.append("For a short trade, stop must be strictly above entry.")
    if leverage <= 0 or contract_size <= 0 or quote_to_acct <= 0:
        reasons.append("Leverage, contract size, and quote-to-account rate must be positive.")

    stop_distance = abs(entry - stop)
    friction_price = spread_price + slippage_price
    if stop_distance > 0 and friction_price > 0 and stop_distance < friction_price * Decimal("2"):
        reasons.append(
            f"Stop distance ({stop_distance}) is less than 2x spread+slippage ({friction_price * Decimal('2')}); cost-dominated setup."
        )

    throttle = d(args.throttle) if args.throttle is not None else drawdown_throttle(dd_pct)
    if throttle <= 0:
        reasons.append(f"Drawdown throttle halted new entries (drawdown={dd_pct}%).")

    effective_risk_pct = risk_pct * throttle
    kelly_note = None
    if args.win_rate is not None and args.payoff_ratio is not None:
        p = d(args.win_rate)
        b = d(args.payoff_ratio)
        k_frac = d(args.kelly_fraction)
        if b <= 0 or p <= 0 or p >= 1:
            reasons.append("Invalid win_rate or payoff_ratio for Kelly calculation.")
        else:
            full_kelly = p - (Decimal("1") - p) / b
            capped_kelly_pct = max(Decimal("0"), full_kelly * k_frac * Decimal("100"))
            kelly_note = {
                "full_kelly_pct": str((full_kelly * Decimal("100")).quantize(Decimal("0.0001"))),
                "fractional_kelly_pct": str(capped_kelly_pct.quantize(Decimal("0.0001"))),
            }
            if capped_kelly_pct <= 0:
                reasons.append("Non-positive Kelly expectancy; stand aside.")
            else:
                effective_risk_pct = min(effective_risk_pct, capped_kelly_pct)

    base_budget = equity * effective_risk_pct / Decimal("100")

    # Apply daily loss remaining budget if provided
    budget = base_budget
    if daily_loss_cap is not None:
        daily_remaining = daily_loss_cap - daily_loss_used - existing_risk
        if daily_remaining <= 0:
            reasons.append("Daily loss cap exhausted after existing risk.")
            budget = Decimal("0")
        else:
            budget = min(budget, daily_remaining)

    # Currency-factor correlation cap check
    factor_cap = d(args.factor_cap) if args.factor_cap is not None else None
    existing_factors = parse_factor_risks(args.factor_risk or [])
    trade_factors = infer_symbol_factors(args.symbol, args.direction)
    if factor_cap is not None and budget > 0:
        for fac, sign in trade_factors.items():
            cur = existing_factors.get(fac, Decimal("0"))
            # Same-sign exposure increases absolute directional risk on this factor
            if (cur >= 0 and sign > 0) or (cur <= 0 and sign < 0):
                room = factor_cap - abs(cur)
                if room <= 0:
                    reasons.append(f"Factor cap reached for {fac} (current={cur}, cap={factor_cap}).")
                    budget = Decimal("0")
                else:
                    budget = min(budget, room)

    # Loss per 1.0 lot in account currency
    loss_per_lot = ((stop_distance + friction_price) * contract_size * quote_to_acct) + commission_per_lot
    margin_per_lot = (entry * contract_size * quote_to_acct) / leverage if leverage > 0 else Decimal("0")
    max_margin_allowed = equity * max_margin_pct / Decimal("100")

    if reasons or budget <= 0 or loss_per_lot <= 0:
        lots = Decimal("0")
    else:
        raw_lots_risk = budget / loss_per_lot
        raw_lots_margin = max_margin_allowed / margin_per_lot if margin_per_lot > 0 else raw_lots_risk
        raw_lots = min(raw_lots_risk, raw_lots_margin, max_lot)
        lots = round_down_step(raw_lots, lot_step)
        if lots < min_lot:
            reasons.append(
                f"Rounded size ({lots}) is below min_lot ({min_lot}) given budget ({budget.quantize(Decimal('0.01'))}) and margin cap."
            )
            lots = Decimal("0")

    planned_risk = (lots * loss_per_lot).quantize(Decimal("0.01"))
    gap_1_5x_risk = (
        lots * (((stop_distance * Decimal("1.5") + friction_price) * contract_size * quote_to_acct) + commission_per_lot)
    ).quantize(Decimal("0.01"))
    gap_2_0x_risk = (
        lots * (((stop_distance * Decimal("2.0") + friction_price) * contract_size * quote_to_acct) + commission_per_lot)
    ).quantize(Decimal("0.01"))
    required_margin = (lots * margin_per_lot).quantize(Decimal("0.01"))
    margin_util_pct = (
        (required_margin / equity * Decimal("100")).quantize(Decimal("0.01")) if equity > 0 else Decimal("0")
    )

    post_factors = dict(existing_factors)
    for fac, sign in trade_factors.items():
        post_factors[fac] = post_factors.get(fac, Decimal("0")) + (planned_risk * Decimal(sign))

    status = "APPROVED" if (lots >= min_lot and not reasons) else "STAND_ASIDE"
    return {
        "status": status,
        "symbol": args.symbol.upper(),
        "direction": args.direction,
        "lots": str(lots),
        "planned_risk": str(planned_risk),
        "effective_risk_pct": str(effective_risk_pct.quantize(Decimal("0.0001"))),
        "drawdown_throttle": str(throttle),
        "risk_budget": str(budget.quantize(Decimal("0.01"))),
        "loss_per_lot": str(loss_per_lot.quantize(Decimal("0.01"))),
        "stress_scenarios": {
            "gap_1_5x_stop_loss": str(gap_1_5x_risk),
            "gap_2_0x_stop_loss": str(gap_2_0x_risk),
        },
        "margin": {
            "required_margin": str(required_margin),
            "margin_utilization_pct": str(margin_util_pct),
            "max_margin_pct": str(max_margin_pct),
        },
        "post_trade_factor_risk": {k: str(v.quantize(Decimal("0.01"))) for k, v in post_factors.items()},
        "kelly": kelly_note,
        "reasons": reasons,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Exact-Decimal CFD position sizing and risk engine.")
    p.add_argument("--symbol", required=True)
    p.add_argument("--direction", choices=("long", "short"), required=True)
    p.add_argument("--equity", required=True, help="Account equity in account currency")
    p.add_argument("--risk-pct", required=True, help="Base risk percentage per trade (e.g. 0.5)")
    p.add_argument("--entry", required=True)
    p.add_argument("--stop", required=True)
    p.add_argument("--contract-size", default="100000", help="Units per 1.0 lot (FX=100000, XAUUSD=100)")
    p.add_argument("--lot-step", default="0.01")
    p.add_argument("--min-lot", default="0.01")
    p.add_argument("--max-lot", default="100")
    p.add_argument("--leverage", default="100")
    p.add_argument("--spread-price", default="0", help="Expected spread in price units")
    p.add_argument("--slippage-price", default="0", help="Expected slippage in price units")
    p.add_argument("--commission-per-lot", default="0", help="Round-trip commission per 1.0 lot in account currency")
    p.add_argument("--quote-to-acct", default="1", help="Conversion from quote currency to account currency")
    p.add_argument("--existing-risk", default="0", help="Open planned risk across active trades")
    p.add_argument("--daily-loss-used", default="0", help="Realized + unrealized loss already incurred today")
    p.add_argument("--daily-loss-cap", default=None, help="Maximum permitted daily loss in account currency")
    p.add_argument("--max-margin-pct", default="30", help="Max single-trade margin utilization percent of equity")
    p.add_argument("--drawdown-pct", default="0", help="Current rolling drawdown percentage")
    p.add_argument("--throttle", default=None, help="Explicit override multiplier (0..1)")
    p.add_argument("--factor-risk", action="append", default=[], help="Existing signed factor risk e.g. USD:-50")
    p.add_argument("--factor-cap", default=None, help="Max absolute risk per currency/asset factor")
    p.add_argument("--win-rate", default=None, help="Qualified OOS win rate (0..1) for Kelly cap")
    p.add_argument("--payoff-ratio", default=None, help="Qualified OOS avg_win / avg_loss for Kelly cap")
    p.add_argument("--kelly-fraction", default="0.25", help="Fractional Kelly multiplier (default 0.25)")
    p.add_argument("--json", action="store_true", help="Emit JSON output")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    result = compute_sizing(args)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Status: {result['status']} | {result['symbol']} {result['direction'].upper()}")
        print(f"Lots: {result['lots']} | Planned Risk: {result['planned_risk']} (budget {result['risk_budget']})")
        print(
            f"Gap Stress: 1.5x={result['stress_scenarios']['gap_1_5x_stop_loss']}, "
            f"2.0x={result['stress_scenarios']['gap_2_0x_stop_loss']}"
        )
        print(
            f"Margin: {result['margin']['required_margin']} "
            f"({result['margin']['margin_utilization_pct']}% / max {result['margin']['max_margin_pct']}%)"
        )
        if result["reasons"]:
            print("Blocks / Warnings:")
            for r in result["reasons"]:
                print(f"  - {r}")
    return 0 if result["status"] == "APPROVED" else 2


if __name__ == "__main__":
    sys.exit(main())
