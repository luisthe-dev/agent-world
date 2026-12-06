#!/usr/bin/env python3
"""Compare original shadow decisions with their offline replay."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

VERDICTS = {"QUALIFIED", "STAND_ASIDE"}


def review(report):
    counts = Counter()
    reasons = Counter()
    exceptions = []
    rows = report["decisions"]
    if not rows or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Review requires at least one decision and unique IDs.")
    for row in rows:
        recorded, replayed = row["recorded_verdict"], row["verdict"]
        if replayed not in VERDICTS:
            raise ValueError(f"Unknown replay verdict for {row['id']}.")
        counts[replayed] += 1
        reasons.update(row["reasons"])
        if row["stage"] == "data_quality":
            counts["evidence_gaps"] += 1
        if recorded not in VERDICTS or not row.get("recorded_reason"):
            finding = "ORIGINAL_DECISION_UNVERIFIED"
        elif recorded == replayed:
            finding = "MATCHED"
        elif replayed == "QUALIFIED":
            finding = "REPLAY_QUALIFIED_ORIGINAL_STOOD_ASIDE"
        else:
            finding = "ORIGINAL_QUALIFIED_REPLAY_STOOD_ASIDE"
        counts[finding] += 1
        if finding != "MATCHED" or row["stage"] == "data_quality":
            exceptions.append({
                "id": row["id"], "finding": finding, "stage": row["stage"],
                "recorded_reason": row.get("recorded_reason"), "replay_reasons": row["reasons"],
            })
    return {
        "session_id": report["session_id"], "evidence_kind": report["evidence_kind"],
        "input_sha256": report["input_sha256"], "decisions_reviewed": len(rows),
        "counts": dict(counts), "stand_aside_reasons": dict(reasons), "exceptions": exceptions,
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="JSON report from replay_session.py")
    args = parser.parse_args()
    try:
        result = review(json.loads(args.input.read_bytes()))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
