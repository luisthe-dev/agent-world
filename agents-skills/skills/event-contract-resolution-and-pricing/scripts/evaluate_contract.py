#!/usr/bin/env python3
"""Validate event-contract rules and optionally price a hypothetical buy."""
import argparse
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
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


def required_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a nonempty identifier or evidence source")
    return value


def rule_snapshot(rules, as_of):
    captured_at = timestamp(rules["captured_at"])
    if captured_at > as_of:
        raise ValueError("rules capture is later than the evaluation time")
    required_text(rules["source"])
    required_text(rules["version"])
    return sha256(required_text(rules["text"]).encode("utf-8")).hexdigest()


def checked_rules(contract, as_of):
    original, current = contract["frozen_rules"], contract["current_rules"]
    original_hash, current_hash = (rule_snapshot(rules, as_of) for rules in (original, current))
    if timestamp(current["captured_at"]) < timestamp(original["captured_at"]):
        raise ValueError("current rules capture predates frozen rules")
    changed = original_hash != current_hash or original["version"] != current["version"]
    if changed:
        return {"status": "rules_changed", "frozen_rules_sha256": original_hash,
                "current_rules_sha256": current_hash}

    close_at = timestamp(contract["market_close_at"])
    timestamp(contract["observation_cutoff"])
    timestamp(contract["expected_resolution_at"])
    currency = required_text(contract["currency"])
    payout = {required_text(state): exact(value) for state, value in contract["terminal_payouts"].items()}
    if len(payout) < 2 or min(payout.values()) < 0:
        raise ValueError("declare at least two terminal states with nonnegative payouts")
    result = {"status": "rules_checked", "rules_sha256": current_hash, "currency": currency,
              "terminal_payouts_per_contract": payout}
    if "settlement_history" in contract:
        previous, previous_at = None, None
        seen = set()
        for entry in contract["settlement_history"]:
            evidence_at = timestamp(entry["recorded_at"])
            entry_id = required_text(entry["id"])
            required_text(entry["source"])
            status = entry["status"]
            if (entry.get("supersedes") != previous or entry_id in seen
                    or (previous_at and evidence_at <= previous_at) or evidence_at > as_of):
                raise ValueError("invalid settlement history ordering or revision link")
            if status not in ("pending", "disputed", "final"):
                raise ValueError("invalid settlement lifecycle state")
            if status == "final" and entry["outcome"] not in payout:
                raise ValueError("final settlement must match a declared payout state")
            if status != "final" and "outcome" in entry:
                raise ValueError("pending or disputed settlement cannot declare a terminal outcome")
            result["settlement_status"] = status
            result.pop("settled_payout_per_contract", None)
            if status == "final":
                result["settled_payout_per_contract"] = payout[entry["outcome"]]
            seen.add(entry_id)
            previous, previous_at = entry_id, evidence_at
    if "paper" in contract:
        if as_of >= close_at or "settlement_status" in result:
            raise ValueError("paper pricing requires a currently open contract before settlement")
        result.update(price_buy(contract, payout, as_of))
    return result


def price_buy(contract, payout, as_of):
    paper, book = contract["paper"], contract["book"]
    if (book["status"] != "open" or book["contract_id"] != contract["contract_id"]
            or book["outcome_side"] != contract["outcome_side"]
            or book["rules_version"] != contract["current_rules"]["version"]):
        raise ValueError("order book does not match the open contract, side and rules")
    provider_at, retrieved_at = timestamp(book["provider_at"]), timestamp(book["retrieved_at"])
    max_age = exact(book["max_age_seconds"])
    if (max_age <= 0 or not provider_at <= retrieved_at <= as_of
            or exact(str((as_of - provider_at).total_seconds())) > max_age):
        raise ValueError("book is stale or has inconsistent timestamps")
    quantity = exact(paper["quantity"])
    if quantity <= 0:
        raise ValueError("paper quantity must be positive")
    asks = [(exact(level["price"]), exact(level["quantity"])) for level in book["asks"]]
    maximum_payout = max(payout.values())
    previous_price = Decimal(-1)
    remaining, cost, fills = quantity, Decimal(0), []
    for price, available in asks:
        if not previous_price < price <= maximum_payout or available <= 0:
            raise ValueError("asks require distinct ascending prices and positive depth")
        previous_price = price
        filled = min(remaining, available)
        if filled:
            fills.append({"price": price, "quantity": filled})
            cost += price * filled
            remaining -= filled
    if remaining:
        raise ValueError("displayed ask depth is insufficient for the requested quantity")

    probabilities = {state: exact(value) for state, value in paper["probabilities"].items()}
    fee_model = paper["rounded_fees"]
    fees = {state: exact(value) for state, value in fee_model["total_by_state"].items()}
    required_text(fee_model["source"])
    model_fills = [(exact(fill["price"]), exact(fill["quantity"])) for fill in fee_model["for_fills"]]
    if model_fills != [(fill["price"], fill["quantity"]) for fill in fills]:
        raise ValueError("rounded fees must be supplied for the exact modeled fills")
    if (probabilities.keys() != payout.keys() or fees.keys() != payout.keys()
            or min(probabilities.values()) < 0 or sum(probabilities.values()) != 1
            or min(fees.values()) < 0):
        raise ValueError("require probabilities and total rounded fees for all terminal states")
    net = {state: cash * quantity - cost - fees[state] for state, cash in payout.items()}
    return {"status": "paper_priced", "hypothetical_fills": fills, "quote_cost": cost,
            "average_ask": cost / quantity, "net_total_by_state": net,
            "expected_net_total": sum(probabilities[state] * value for state, value in net.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    args = parser.parse_args()
    try:
        contract = json.loads(args.contract.read_text(encoding="utf-8"), parse_float=Decimal)
        required_text(contract["contract_id"])
        required_text(contract["outcome_side"])
        result = checked_rules(contract, timestamp(contract["as_of"]))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
