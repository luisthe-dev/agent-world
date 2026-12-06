#!/usr/bin/env python3
"""Replay recorded intraday decisions through the bundled setup and sizing helpers."""

from argparse import ArgumentParser
from datetime import datetime, timezone
from decimal import Decimal, DecimalException
from hashlib import sha256
import json
import math
from pathlib import Path
import runpy

SKILLS = Path(__file__).resolve().parents[2]
HELPERS = {
    "setup": SKILLS / "intraday-setup-playbooks/scripts/qualify_setup.py",
    "sizing": SKILLS / "position-sizing-and-risk-engine/scripts/size_trade.py",
}
RISK_FIELDS = (
    "equity", "risk_pct", "contract_size", "lot_step", "min_lot", "max_lot", "leverage",
    "slippage_price", "commission_per_lot", "quote_to_acct", "existing_risk", "daily_loss_used",
    "daily_loss_cap", "max_margin_pct", "drawdown_pct", "factor_cap",
)
SETUP_FIELDS = ("direction", "regime", "entry", "stop", "target", "atr")


def timestamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("Timestamps require an explicit UTC offset.")
    return result.astimezone(timezone.utc)


def number(value):
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError("Numeric evidence must be finite.")
    return result


def args_for(parser, inputs):
    tokens = []
    for field, value in inputs.items():
        values = value if isinstance(value, list) else [value]
        tokens.extend(f"--{field.replace('_', '-')}={item}" for item in values)
    return parser.parse_args(tokens)


def replay_decision(row, session, setup_parser, qualify, sizing_parser, size):
    result = {
        "id": row["id"],
        "decision_at": row.get("decision_at"),
        "recorded_verdict": row.get("recorded_verdict"),
        "recorded_reason": row.get("recorded_reason"),
        "captured_at": row.get("captured_at"),
        "verdict": "STAND_ASIDE",
    }
    try:
        decision_at = timestamp(row["decision_at"])
        quote, context = row["quote"], row["context"]
        if quote["source"] != session["quote_source"] or quote["kind"] != session["evidence_kind"]:
            raise ValueError("Quote source or kind does not match the captured session.")
        if quote["symbol"] != session["symbol"]:
            raise ValueError("Quote symbol does not match the broker contract.")
        quoted_at, received_at = timestamp(quote["quoted_at"]), timestamp(quote["received_at"])
        if not quoted_at <= received_at <= decision_at:
            raise ValueError("Quote and receipt timestamps must precede the decision.")
        age = math.ceil((decision_at - quoted_at).total_seconds())
        bid, ask = number(quote["bid"]), number(quote["ask"])
        if bid <= 0 or ask < bid:
            raise ValueError("Quote must have a positive bid and an ask at or above bid.")
        if timestamp(context["available_at"]) > decision_at or not context["source"].strip():
            raise ValueError("Market context requires a known source available by decision time.")
        minutes = context["minutes_to_high_impact"]
        if minutes is not None and type(minutes) is not int:
            raise ValueError("Macro distance must be a signed integer or null with verified coverage.")
        if context["calendar_coverage"] != "verified":
            raise ValueError("Macro calendar coverage is unverified.")
        if session["playbook"] == "news-fade" and (
            minutes is None or minutes >= -session["blackout_min"] or context.get("post_event_confirmed") is not True
        ):
            raise ValueError("News fade requires a past release, elapsed blackout, and recorded confirmation.")

        setup = {field: context[field] for field in SETUP_FIELDS}
        for field in ("entry", "stop", "target", "atr"):
            if number(setup[field]) <= 0:
                raise ValueError(f"{field} must be positive.")
        if setup["direction"] not in {"long", "short"} or setup["regime"] not in {
            "trend", "range", "spike", "transition", "unknown"
        }:
            raise ValueError("Setup direction or regime is invalid.")
        result["quote"] = {"source": quote["source"], "age_seconds": age, "spread": str(ask - bid)}
        setup.update(
            symbol=session["symbol"], playbook=session["playbook"], spread=ask - bid, quote_age_sec=age,
            max_quote_age_sec=session["max_quote_age_sec"], blackout_min=session["blackout_min"],
            min_rr=session["min_rr"], max_spread_atr=session["max_spread_atr"],
        )
        if minutes is not None:
            setup["minutes_to_high_impact"] = minutes
        if "model_prob" in context or "min_model_prob" in context:
            for field in ("model_prob", "min_model_prob"):
                probability = number(context[field])
                if not 0 <= probability <= 1:
                    raise ValueError(f"{field} must be between zero and one.")
                setup[field] = probability
        qualification = qualify(args_for(setup_parser, setup))
        result["qualification"] = qualification
        if qualification["verdict"] != "QUALIFIED_FOR_SIZING":
            return {**result, "stage": "setup", "reasons": qualification["blocks"]}

        risk = row["risk"]
        risk_age = (decision_at - timestamp(risk["available_at"])).total_seconds()
        if not 0 <= risk_age <= session["max_risk_age_sec"] or risk["symbol"] != session["symbol"]:
            raise ValueError("Risk snapshot must be fresh at decision time and match the symbol.")
        if not risk["account_currency"].strip() or not risk["source"].strip():
            raise ValueError("Risk snapshot requires its source and account currency.")
        free_margin = number(risk["free_margin"])
        if free_margin < 0:
            raise ValueError("Free margin must be nonnegative.")
        sizing = {field: number(risk[field]) for field in RISK_FIELDS}
        nonnegative = {"slippage_price", "commission_per_lot", "existing_risk", "daily_loss_used", "drawdown_pct"}
        for field, value in sizing.items():
            if value < 0 or (value == 0 and field not in nonnegative):
                raise ValueError(f"Invalid value for {field}.")
        if sizing["max_lot"] < sizing["min_lot"] or not 0 < sizing["max_margin_pct"] <= 100:
            raise ValueError("Invalid lot range or margin percentage.")
        supported_factor_names = set(session["factor_names"])
        if set(risk["factor_risk"]) != supported_factor_names:
            raise ValueError("Risk snapshot must cover all declared factors.")
        sizing.update(
            symbol=setup["symbol"], direction=setup["direction"], entry=setup["entry"], stop=setup["stop"],
            spread_price=setup["spread"],
            factor_risk=[f"{name}:{number(value)}" for name, value in sorted(risk["factor_risk"].items())],
        )
        calculated = size(args_for(sizing_parser, sizing))
        if number(calculated["margin"]["required_margin"]) > free_margin:
            return {**result, "stage": "sizing", "reasons": ["Required margin exceeds recorded free margin."]}
        verdict = "QUALIFIED" if calculated["status"] == "APPROVED" else "STAND_ASIDE"
        return {**result, "verdict": verdict, "stage": "sizing", "reasons": calculated["reasons"], "sizing": calculated}
    except (KeyError, TypeError, AttributeError, ValueError, DecimalException, OverflowError) as exc:
        return {**result, "stage": "data_quality", "reasons": [f"Missing or invalid decision evidence: {exc}"]}


def replay(raw):
    session = json.loads(raw)
    helpers = {name: runpy.run_path(str(path)) for name, path in HELPERS.items()}
    setup, sizing = helpers["setup"], helpers["sizing"]
    for field in ("session_id", "symbol", "quote_source", "policy_version"):
        if not session[field].strip():
            raise ValueError(f"{field} must be populated.")
    if session["evidence_kind"] not in {"broker", "synthetic"}:
        raise ValueError("Evidence kind must be broker or synthetic.")
    if session["playbook"] not in setup["PLAYBOOK_REGIMES"]:
        raise ValueError("Unknown replay playbook.")
    for field in ("max_quote_age_sec", "max_risk_age_sec", "blackout_min"):
        if type(session[field]) is not int or session[field] < 0:
            raise ValueError(f"{field} must be a nonnegative integer.")
    if number(session["min_rr"]) <= 0 or number(session["max_spread_atr"]) < 0:
        raise ValueError("Invalid setup thresholds.")
    rows = session["decisions"]
    ids = [row["id"] for row in rows]
    if not ids or not all(isinstance(item, str) and item.strip() for item in ids) or len(set(ids)) != len(ids):
        raise ValueError("A session requires unique, nonempty decision IDs.")
    setup_parser, sizing_parser = setup["build_parser"](), sizing["build_parser"]()
    factor_names = session["factor_names"]
    if not factor_names or len(set(factor_names)) != len(factor_names) or any(
        not name or name.upper() != name or not name.replace("_", "").isalnum() for name in factor_names
    ):
        raise ValueError("A session requires unique portfolio factor names.")
    relevant = sizing["infer_symbol_factors"](session["symbol"], "long")
    if not set(relevant).issubset(factor_names):
        raise ValueError("Session factors must cover the sizing helper's symbol factors.")
    return {
        "session_id": session["session_id"], "symbol": session["symbol"], "playbook": session["playbook"],
        "evidence_kind": session["evidence_kind"], "policy_version": session["policy_version"],
        "input_sha256": sha256(raw).hexdigest(),
        "helper_sha256": {name: sha256(path.read_bytes()).hexdigest() for name, path in HELPERS.items()},
        "decisions": [
            replay_decision(row, session, setup_parser, setup["qualify_setup"], sizing_parser, sizing["compute_sizing"])
            for row in rows
        ],
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = replay(args.input.read_bytes())
    except (OSError, KeyError, TypeError, AttributeError, ValueError, DecimalException) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
