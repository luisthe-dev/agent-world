#!/usr/bin/env python3
"""Validate and score an append-only JSONL forecast journal."""
import argparse
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
import json
import math
from pathlib import Path


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("timestamps require a timezone")
    return parsed


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a nonempty identifier or source")
    return value


def distribution(values):
    result = {label(key): Decimal(value) for key, value in values.items()}
    if (len(result) < 2 or any(not p.is_finite() or not 0 <= p <= 1 for p in result.values())
            or sum(result.values()) != 1):
        raise ValueError("probabilities must be finite, in [0, 1], and sum to one")
    return result


def read_journal(rows, as_of):
    seen = set()
    forecasts, outcomes = {}, {}
    latest, latest_outcome, signatures = {}, {}, {}
    for number, line in enumerate(rows, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_float=Decimal)
            record_id, target = label(row["id"]), label(row["target_id"])
            if record_id in seen:
                raise ValueError("duplicate record id")
            seen.add(record_id)
            if row["type"] == "forecast":
                key = (target, row["mode"])
                prior = latest.get(key)
                issue = timestamp(row["issued_at"])
                cutoff = timestamp(row["information_cutoff"])
                if row["mode"] not in ("prospective", "historical_replay") or cutoff > issue:
                    raise ValueError("invalid mode or information cutoff")
                if row["mode"] == "prospective" and cutoff != issue:
                    raise ValueError("prospective information cutoff must be its issue time")
                if row.get("supersedes") != (prior["id"] if prior else None):
                    raise ValueError("forecast revision must link to the previous forecast for its target and mode")
                if prior and (issue <= prior["issue"] or cutoff < prior["cutoff"]):
                    raise ValueError("forecast revision timestamps must advance")
                for field in ("event_id", "horizon", "model_version", "rules_version", "baseline_id"):
                    label(row[field])
                if row["target_kind"] not in ("event", "settlement"):
                    raise ValueError("target kind must be event or settlement")
                if not row["evidence"] or any(
                    not label(item["source"]) or timestamp(item["available_at"]) > cutoff
                    for item in row["evidence"]
                ):
                    raise ValueError("forecast evidence must be available at its information cutoff")
                model, baseline = distribution(row["forecast"]), distribution(row["baseline"])
                if model.keys() != baseline.keys():
                    raise ValueError("forecast and baseline must define the same outcomes")
                signature = (row["event_id"], row["horizon"], row["target_kind"], frozenset(model))
                if signatures.setdefault(target, signature) != signature:
                    raise ValueError("target identity cannot change across revisions or modes")
                if prior and row["baseline_id"] != prior["baseline_id"]:
                    raise ValueError("baseline identity cannot change within a target and mode")
                row.update(issue=issue, cutoff=cutoff, model=model, base=baseline)
                latest[key] = row
                if issue <= as_of:
                    forecasts.setdefault(target, []).append(row)
            elif row["type"] == "outcome":
                label(row["source"])
                observed_value = row.get("first_observable_at")
                observed = timestamp(observed_value) if observed_value else None
                recorded = timestamp(row["recorded_at"])
                status = row["status"]
                if (observed is not None and recorded < observed
                        or status not in ("pending", "disputed", "resolved", "void")):
                    raise ValueError("invalid outcome status or timestamps")
                if status == "resolved":
                    label(row["outcome"])
                    if observed is None:
                        raise ValueError("resolved outcome requires first-observable evidence")
                prior = latest_outcome.get(target)
                if row.get("supersedes") != (prior["id"] if prior else None):
                    raise ValueError("outcome revision must link to the previous outcome")
                if prior and recorded <= prior["recorded"]:
                    raise ValueError("outcome revision timestamps must advance")
                # Preserve the earliest time any result was observable through corrections.
                known_times = [value for value in (observed, prior["observed"] if prior else None)
                               if value is not None]
                row.update(observed=min(known_times, default=None), recorded=recorded)
                latest_outcome[target] = row
                if recorded <= as_of:
                    outcomes[target] = row
            else:
                raise ValueError("unknown record type")
        except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as error:
            raise ValueError(f"line {number}: {error}") from error
    return forecasts, outcomes


def scores(values, outcome, epsilon):
    brier = sum((float(probability) - (name == outcome)) ** 2 for name, probability in values.items())
    return brier, -math.log(max(float(values[outcome]), epsilon))


def evaluate(rows, as_of, epsilon):
    forecasts, outcomes = read_journal(rows, as_of)
    groups = defaultdict(lambda: {"scored": 0, "excluded": defaultdict(int),
                                  "model_total": [0., 0.], "baseline_total": [0., 0.],
                                  "calibration": defaultdict(lambda: [0, 0., 0])})
    for target, records in forecasts.items():
        outcome = outcomes.get(target)
        selected = set()
        for row in records:
            key = (row["mode"], row["target_kind"], row["baseline_id"])
            group = groups[key]
            if outcome is None:
                reason = "missing_outcome"
            elif outcome["observed"] is not None and row["cutoff"] >= outcome["observed"]:
                reason = "outcome_already_observable"
            elif outcome["status"] != "resolved":
                reason = outcome["status"]
            elif outcome["outcome"] not in row["model"]:
                reason = "outcome_not_in_forecast"
            elif row["mode"] in selected:
                reason = "later_revision"
            else:
                selected.add(row["mode"])
                group["scored"] += 1
                for field, source in (("model_total", "model"), ("baseline_total", "base")):
                    for index, score in enumerate(scores(row[source], outcome["outcome"], epsilon)):
                        group[field][index] += score
                    for name, probability in row[source].items():
                        bin_index = min(int(probability * 10), 9)
                        bucket = group["calibration"][source, name, bin_index]
                        bucket[0] += 1
                        bucket[1] += float(probability)
                        bucket[2] += name == outcome["outcome"]
                continue
            group["excluded"][reason] += 1

    report = []
    for (mode, kind, baseline_id), group in sorted(groups.items()):
        count = group["scored"]
        summary = {"mode": mode, "target_kind": kind, "baseline_id": baseline_id,
                   "scored": count, "excluded": dict(group["excluded"])}
        summary["calibration"] = [
            {"series": source, "outcome": name, "bin": [index / 10, (index + 1) / 10],
             "count": total, "mean_probability": predicted / total, "observed_rate": realized / total}
            for (source, name, index), (total, predicted, realized) in sorted(group["calibration"].items())
        ]
        for field, label_name in (("model_total", "forecast"), ("baseline_total", "baseline")):
            summary[label_name] = (
                dict(zip(("brier", "log_loss"), (value / count for value in group[field])))
                if count else None
            )
        report.append(summary)
    return {"as_of": as_of.isoformat(), "log_loss_floor": epsilon, "groups": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("journal", type=Path)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--log-loss-floor", type=float, default=1e-15)
    args = parser.parse_args()
    try:
        if not 0 < args.log_loss_floor < 0.5:
            raise ValueError("log-loss floor must be between zero and 0.5")
        with args.journal.open(encoding="utf-8") as rows:
            result = evaluate(rows, timestamp(args.as_of), args.log_loss_floor)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
