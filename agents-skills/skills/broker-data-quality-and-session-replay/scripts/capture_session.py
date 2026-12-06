#!/usr/bin/env python3
"""Record a local session's decision snapshots and export them for offline replay."""

from argparse import ArgumentParser
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS session (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
    metadata TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS decisions (
    sequence INTEGER PRIMARY KEY,
    id TEXT NOT NULL UNIQUE,
    snapshot TEXT NOT NULL
);
"""


def read_object(path):
    obj = json.loads(path.read_bytes())
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object.")
    return obj


def json_text(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False)


def initialize(db, metadata):
    if not isinstance(metadata["session_id"], str) or not metadata["session_id"].strip():
        raise ValueError("Session metadata requires a nonempty session_id.")
    if "decisions" in metadata:
        raise ValueError("Provide session metadata without its decisions list.")
    db.execute("INSERT INTO session VALUES (1, ?)", (json_text(metadata),))
    return {"session_id": metadata["session_id"], "status": "INITIALIZED"}


def record(db, metadata, snapshot):
    if not isinstance(snapshot["id"], str) or not snapshot["id"].strip():
        raise ValueError("Decision requires a nonempty ID.")
    if snapshot["recorded_verdict"] not in {"QUALIFIED", "STAND_ASIDE"} or not snapshot["recorded_reason"].strip():
        raise ValueError("Decision requires an original verdict and reason.")
    now = datetime.now(timezone.utc)
    decision_at = datetime.fromisoformat(snapshot["decision_at"].replace("Z", "+00:00"))
    if decision_at.tzinfo is None or decision_at > now:
        raise ValueError("Original decision time must use an explicit offset and cannot be in the future.")
    snapshot["captured_at"] = now.isoformat()
    db.execute("INSERT INTO decisions(id, snapshot) VALUES (?, ?)", (snapshot["id"], json_text(snapshot)))
    return {"session_id": metadata["session_id"], "decision_id": snapshot["id"], "status": "RECORDED"}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="Private SQLite file for a single session")
    sub = parser.add_subparsers(dest="action", required=True)
    init_args = sub.add_parser("init")
    init_args.add_argument("metadata", type=Path)
    record_args = sub.add_parser("record")
    record_args.add_argument("snapshot", type=Path)
    sub.add_parser("export")
    args = parser.parse_args()

    try:
        with closing(sqlite3.connect(args.db)) as db:
            db.executescript(SCHEMA)
            with db:
                if args.action == "init":
                    result = initialize(db, read_object(args.metadata))
                else:
                    row = db.execute("SELECT metadata FROM session WHERE singleton = 1").fetchone()
                    if row is None:
                        raise ValueError("Initialize the session first.")
                    metadata = json.loads(row[0])
                    if args.action == "record":
                        result = record(db, metadata, read_object(args.snapshot))
                    else:
                        rows = db.execute("SELECT snapshot FROM decisions ORDER BY sequence")
                        result = {**metadata, "decisions": [json.loads(row[0]) for row in rows]}
    except (OSError, KeyError, TypeError, AttributeError, ValueError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
