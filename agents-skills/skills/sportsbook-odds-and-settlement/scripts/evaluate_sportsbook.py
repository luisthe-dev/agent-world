#!/usr/bin/env python3
"""Evaluate a normalized sportsbook snapshot and optional paper settlement scenarios."""
import argparse
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path


def exact(value):
    result = Decimal(value)
    if not result.is_finite():
        raise ValueError("decimal values must be finite")
    return result


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("timestamps require a timezone")
    return parsed


def odds_decimal(quote):
    value = quote["odds"]
    if quote["format"] == "fractional":
        numerator, denominator = (exact(part) for part in value.split("/"))
        if numerator <= 0 or denominator <= 0:
            raise ValueError("fractional odds require positive terms")
        return 1 + numerator / denominator
    number = exact(value)
    if quote["format"] == "american" and abs(number) >= 100 and number % 1 == 0:
        return 1 + (number / 100 if number > 0 else 100 / -number)
    if quote["format"] == "decimal" and number > 1:
        return number
    raise ValueError("invalid odds or unsupported format")


def evaluate(snapshot):
    as_of = timestamp(snapshot["as_of"])
    age_limit = exact(snapshot["max_age_seconds"])
    skew_limit = exact(snapshot["max_skew_seconds"])
    if age_limit <= 0 or skew_limit < 0 or snapshot["phase"] not in ("pregame", "in_play"):
        raise ValueError("provide a valid phase, quote age limit and capture skew")
    event_clock_at = None
    if snapshot["phase"] == "in_play":
        if not snapshot["event_state_id"] or not snapshot["event_state_source"]:
            raise ValueError("in-play analysis requires verified event state")
        event_clock_at = timestamp(snapshot["event_state_at"])
        if event_clock_at > as_of or exact(str((as_of - event_clock_at).total_seconds())) > age_limit:
            raise ValueError("event state is stale or future")
    fields = ("operator", "event_id", "market_id", "period", "line_key", "rules_version", "snapshot_id")
    for field in fields:
        if not isinstance(snapshot[field], str) or not snapshot[field].strip():
            raise ValueError(f"snapshot requires {field}")
    selections = snapshot["expected_selections"]
    if (len(selections) < 2 or len(set(selections)) != len(selections)
            or any(not isinstance(item, str) or not item.strip() for item in selections)):
        raise ValueError("declare a complete set of unique canonical selections")
    prices, times = {}, []
    for quote in snapshot["quotes"]:
        selection = quote["selection"]
        if (selection not in selections or selection in prices or quote["status"] != "open"
                or any(quote[field] != snapshot[field] for field in fields)):
            raise ValueError("unmatched, duplicate, or closed quote in snapshot")
        provider_at = timestamp(quote["provider_at"])
        retrieved_at = timestamp(quote["retrieved_at"])
        if (not provider_at <= retrieved_at <= as_of
                or exact(str((as_of - provider_at).total_seconds())) > age_limit):
            raise ValueError("quote is stale or has inconsistent timestamps")
        if quote.get("valid_until") and timestamp(quote["valid_until"]) <= as_of:
            raise ValueError("quote has expired")
        if event_clock_at is not None and (
            quote["event_state_id"] != snapshot["event_state_id"]
            or exact(str(abs(provider_at - event_clock_at).total_seconds())) > skew_limit
        ):
            raise ValueError("quote and in-play event state are out of sync")
        prices[selection] = odds_decimal(quote)
        times.append(provider_at)
    if set(prices) != set(selections):
        raise ValueError("incomplete market snapshot")
    if exact(str((max(times) - min(times)).total_seconds())) > skew_limit:
        raise ValueError("snapshot exceeds capture skew")

    implied = {selection: 1 / price for selection, price in prices.items()}
    total = sum(implied.values())
    result = {"decimal_odds": prices, "break_even": implied, "overround": total - 1,
              "proportional_no_vig": {key: p / total for key, p in implied.items()}}
    if "paper" in snapshot:
        paper = snapshot["paper"]
        price = prices[paper["selection"]]
        probability_sum = Decimal(0)
        returns = {}
        expected = Decimal(0)
        for state in paper["states"]:
            name, probability = state["name"], exact(state["probability"])
            win, loss = exact(state["win_fraction"]), exact(state["loss_fraction"])
            cost = exact(state["cost_per_unit"])
            if (name in returns or not name or not 0 <= probability <= 1
                    or min(win, loss, cost) < 0 or win + loss > 1):
                raise ValueError("invalid or duplicated settlement state")
            returns[name] = win * (price - 1) - loss - cost
            probability_sum += probability
            expected += probability * returns[name]
        if probability_sum != 1:
            raise ValueError("settlement-state probabilities must sum to one")
        result.update(net_per_unit_by_state=returns, expected_net_per_unit=expected)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.snapshot.read_text(encoding="utf-8"), parse_float=Decimal))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
