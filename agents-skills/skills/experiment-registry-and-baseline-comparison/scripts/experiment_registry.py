#!/usr/bin/env python3
"""Register strategies and compare completed trials on the same held-out folds."""

from argparse import ArgumentParser
from datetime import date
from decimal import Decimal, DecimalException
import json
from pathlib import Path
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS experiments (
    id TEXT PRIMARY KEY,
    spec TEXT NOT NULL,
    registered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS trials (
    experiment_id TEXT NOT NULL REFERENCES experiments(id),
    id TEXT NOT NULL,
    variant TEXT NOT NULL,
    started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    outcome TEXT,
    finished_at TEXT,
    PRIMARY KEY (experiment_id, id)
);
"""


def read_json(path):
    return json.loads(path.read_bytes())


def encoded(data):
    return json.dumps(data, sort_keys=True, allow_nan=False)


def decimal(value):
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError("Metrics must be finite.")
    return result


def required_text(record, field):
    value = record[field]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text.")


def get_spec(db, experiment_id):
    row = db.execute("SELECT spec FROM experiments WHERE id = ?", (experiment_id,)).fetchone()
    if row is None:
        raise ValueError(f"Unknown experiment {experiment_id}.")
    return json.loads(row[0])


def register(db, spec):
    for field in ("id", "hypothesis", "baseline", "dataset_version", "cost_model", "split_plan_version"):
        required_text(spec, field)
    threshold = decimal(spec["min_incremental_net_r"])
    if threshold < 0:
        raise ValueError("Minimum incremental net R must be nonnegative.")
    previous_end = None
    ids = set()
    for fold in spec["folds"]:
        required_text(fold, "id")
        start, end = date.fromisoformat(fold["start"]), date.fromisoformat(fold["end"])
        if start >= end or (previous_end is not None and start < previous_end) or fold["id"] in ids:
            raise ValueError("Held-out folds must have unique IDs and chronological, non-overlapping date ranges.")
        previous_end = end
        ids.add(fold["id"])
    if not ids:
        raise ValueError("Register at least one held-out fold.")
    db.execute("INSERT INTO experiments(id, spec) VALUES (?, ?)", (spec["id"], encoded(spec)))
    return {"experiment_id": spec["id"], "status": "REGISTERED"}


def start_trial(db, experiment_id, trial_id, variant):
    spec = get_spec(db, experiment_id)
    if not trial_id.strip() or not variant.strip():
        raise ValueError("Trial ID and variant must be nonempty.")
    if trial_id == "baseline" and variant != spec["baseline"]:
        raise ValueError("The baseline description must match the registered baseline.")
    db.execute(
        "INSERT INTO trials(experiment_id, id, variant) VALUES (?, ?, ?)", (experiment_id, trial_id, variant)
    )
    return {"experiment_id": experiment_id, "trial_id": trial_id, "status": "STARTED"}


def finish_trial(db, experiment_id, trial_id, outcome):
    spec = get_spec(db, experiment_id)
    if outcome["status"] == "failed":
        required_text(outcome, "reason")
    elif outcome["status"] == "completed":
        required_text(outcome, "evidence_ref")
        for field in ("dataset_version", "cost_model", "split_plan_version"):
            if outcome[field] != spec[field]:
                raise ValueError(f"Outcome {field} differs from the registered experiment.")
        ids = [fold["id"] for fold in outcome["folds"]]
        if ids != [fold["id"] for fold in spec["folds"]]:
            raise ValueError("Outcome must cover every registered held-out fold in order.")
        for fold in outcome["folds"]:
            net, cost = decimal(fold["net_r"]), decimal(fold["cost_r"])
            trades = fold["n_trades"]
            if cost < 0 or type(trades) is not int or trades < 0 or (trades == 0 and (net != 0 or cost != 0)):
                raise ValueError("Fold requires explicit nonnegative costs and consistent trade counts.")
    else:
        raise ValueError("Outcome status must be completed or failed.")
    update = db.execute(
        "UPDATE trials SET outcome = ?, finished_at = CURRENT_TIMESTAMP "
        "WHERE experiment_id = ? AND id = ? AND outcome IS NULL",
        (encoded(outcome), experiment_id, trial_id),
    )
    if update.rowcount != 1:
        raise ValueError("Trial must be registered before evaluation and can be finished only once.")
    return {"experiment_id": experiment_id, "trial_id": trial_id, "status": outcome["status"]}


def report(db, experiment_id):
    spec = get_spec(db, experiment_id)
    rows = db.execute(
        "SELECT id, variant, started_at, outcome, finished_at FROM trials WHERE experiment_id = ? ORDER BY id",
        (experiment_id,),
    )
    trials = {
        row[0]: {
            "variant": row[1], "started_at": row[2], "outcome": json.loads(row[3]) if row[3] else None,
            "finished_at": row[4],
        }
        for row in rows
    }
    baseline = trials.get("baseline", {}).get("outcome")
    comparisons = {}
    if baseline and baseline["status"] == "completed":
        for trial_id, trial in trials.items():
            outcome = trial["outcome"]
            if trial_id == "baseline" or not outcome or outcome["status"] != "completed":
                continue
            deltas = {
                candidate["id"]: decimal(candidate["net_r"]) - decimal(reference["net_r"])
                for candidate, reference in zip(outcome["folds"], baseline["folds"])
            }
            total = sum(deltas.values(), Decimal(0))
            comparisons[trial_id] = {
                "incremental_net_r": str(total),
                "incremental_net_r_by_fold": {key: str(value) for key, value in deltas.items()},
                "exceeds_prespecified_threshold": total > decimal(spec["min_incremental_net_r"]),
            }
    return {
        "experiment": spec, "trials_accounted": len(trials), "trials": trials,
        "baseline_status": baseline["status"] if baseline else "pending", "comparisons": comparisons,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="Local SQLite file in your private research workspace")
    sub = parser.add_subparsers(dest="action", required=True)
    register_args = sub.add_parser("register")
    register_args.add_argument("spec", type=Path)
    start_args = sub.add_parser("start")
    start_args.add_argument("experiment_id")
    start_args.add_argument("trial_id")
    start_args.add_argument("variant")
    finish_args = sub.add_parser("finish")
    finish_args.add_argument("experiment_id")
    finish_args.add_argument("trial_id")
    finish_args.add_argument("outcome", type=Path)
    report_args = sub.add_parser("report")
    report_args.add_argument("experiment_id")
    args = parser.parse_args()

    try:
        db = sqlite3.connect(args.db)
        try:
            db.execute("PRAGMA foreign_keys = ON")
            db.executescript(SCHEMA)
            with db:
                if args.action == "register":
                    result = register(db, read_json(args.spec))
                elif args.action == "start":
                    result = start_trial(db, args.experiment_id, args.trial_id, args.variant)
                elif args.action == "finish":
                    result = finish_trial(db, args.experiment_id, args.trial_id, read_json(args.outcome))
                else:
                    result = report(db, args.experiment_id)
        finally:
            db.close()
    except (OSError, ValueError, KeyError, TypeError, DecimalException, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
