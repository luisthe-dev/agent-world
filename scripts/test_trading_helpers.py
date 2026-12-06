#!/usr/bin/env python3
"""CLI tests for the bundled trading skill Python helpers."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "agents-skills" / "skills"


def run_cli(rel_path: str, args: list[str]) -> subprocess.CompletedProcess[str]:
    script = SKILLS / rel_path
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def run_script(rel_path: str, args: list[str]) -> tuple[int, dict]:
    proc = run_cli(rel_path, [*args, "--json"])
    return proc.returncode, json.loads(proc.stdout)


class TradingHelpersTest(unittest.TestCase):
    def test_size_trade_approved_and_factor_cap(self) -> None:
        code, res = run_script(
            "position-sizing-and-risk-engine/scripts/size_trade.py",
            [
                "--symbol", "XAUUSD",
                "--direction", "long",
                "--equity", "10000",
                "--risk-pct", "1.0",
                "--entry", "2650.00",
                "--stop", "2640.00",
                "--contract-size", "100",
                "--lot-step", "0.01",
                "--min-lot", "0.01",
                "--leverage", "200",
                "--spread-price", "0.25",
                "--slippage-price", "0.25",
                "--commission-per-lot", "7.00",
                "--factor-risk", "USD:-50",
                "--factor-cap", "120",
            ],
        )
        self.assertEqual(code, 0)
        self.assertEqual(res["status"], "APPROVED")
        # Budget capped by USD factor room = 120 - 50 = 70; loss_per_lot = 10.50*100 + 7 = 1057 -> 0.06 lots
        self.assertEqual(res["lots"], "0.06")
        self.assertEqual(res["post_trade_factor_risk"]["USD"], "-113.42")

    def test_size_trade_halts_on_drawdown(self) -> None:
        code, res = run_script(
            "position-sizing-and-risk-engine/scripts/size_trade.py",
            [
                "--symbol", "EURUSD",
                "--direction", "long",
                "--equity", "10000",
                "--risk-pct", "1.0",
                "--entry", "1.1000",
                "--stop", "1.0950",
                "--drawdown-pct", "10.5",
            ],
        )
        self.assertEqual(code, 2)
        self.assertEqual(res["status"], "STAND_ASIDE")
        self.assertEqual(res["lots"], "0")

    def test_validate_backtest_splits_and_dsr(self) -> None:
        code, splits = run_script(
            "backtesting-and-walkforward/scripts/validate_backtest.py",
            [
                "--split-plan",
                "--total-bars", "5000",
                "--train-bars", "1500",
                "--test-bars", "500",
                "--purge-bars", "25",
                "--embargo-bars", "25",
                "--anchored",
            ],
        )
        self.assertEqual(code, 0)
        self.assertGreaterEqual(splits["folds"], 4)
        first = splits["splits"][0]
        self.assertEqual(first["test_start"] - first["train_end"] - 1, 25)

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "trades.jsonl"
            # 40 trades with solid positive expectancy and modest cost
            lines = []
            for i in range(40):
                net_pnl = 180.0 if i % 3 != 0 else -100.0
                lines.append(json.dumps({"net_pnl": net_pnl, "cost": 10.0, "risk_amount": 100.0}))
            p.write_text("\n".join(lines), encoding="utf-8")
            code2, rep = run_script(
                "backtesting-and-walkforward/scripts/validate_backtest.py",
                ["--input", str(p), "--trials", "5", "--min-trades", "30", "--min-dsr", "0.90"],
            )
            self.assertEqual(code2, 0)
            self.assertEqual(rep["verdict"], "QUALIFIED_FOR_FORWARD_EVAL")
            self.assertGreater(rep["dsr_probability"], 0.90)

    def test_audit_journal_flags_tilt_and_reconciliation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "journal.jsonl"
            rows = [
                {
                    "symbol": "XAUUSD", "direction": "long", "session": "london", "setup": "trend-pullback",
                    "regime": "trend", "planned_entry": 2650.0, "filled_entry": 2650.5,
                    "risk_amount": 100.0, "net_pnl": -100.0, "cost": 7.0, "mae_r": 1.0, "mfe_r": 0.4,
                    "rule_adherent": True,
                },
                {
                    "symbol": "XAUUSD", "direction": "long", "session": "new_york", "setup": "trend-pullback",
                    "regime": "trend", "planned_entry": 2655.0, "filled_entry": 2655.2,
                    "risk_amount": 200.0, "net_pnl": 300.0, "cost": 14.0, "mae_r": 0.3, "mfe_r": 2.0,
                    "rule_adherent": False,
                },
            ]
            p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            code, rep = run_script(
                "trade-journal-and-execution-audit/scripts/audit_journal.py",
                ["--input", str(p), "--broker-net-pnl", "195.0"],
            )
            self.assertEqual(code, 0)
            self.assertFalse(rep["reconciliation"]["reconciled"])
            self.assertTrue(any("post-loss" in w for w in rep["warnings"]))
            self.assertTrue(any("adherence" in w.lower() for w in rep["warnings"]))

    def test_check_drift_halts_on_consecutive_losses_and_unknown_orders(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "live.jsonl"
            rows = [{"r_multiple": -1.0, "slippage_bps": 2.0} for _ in range(5)]
            p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            code, rep = run_script(
                "live-monitoring-and-drift-guard/scripts/check_drift.py",
                ["--input", str(p), "--baseline-mean-r", "0.25", "--baseline-std-r", "1.0", "--max-consec-losses", "5"],
            )
            self.assertEqual(code, 2)
            self.assertEqual(rep["status"], "HALT_ABSTAIN")

            code2, rep2 = run_script(
                "live-monitoring-and-drift-guard/scripts/check_drift.py",
                ["--input", str(p), "--baseline-mean-r", "0.25", "--unknown-orders", "1"],
            )
            self.assertEqual(code2, 2)
            self.assertEqual(rep2["status"], "HALT_ABSTAIN")

    def test_qualify_setup_pass_and_blackout_block(self) -> None:
        code, ok = run_script(
            "intraday-setup-playbooks/scripts/qualify_setup.py",
            [
                "--symbol", "XAUUSD", "--playbook", "trend-pullback", "--direction", "long",
                "--regime", "trend", "--entry", "2650", "--stop", "2642", "--target", "2668",
                "--spread", "0.25", "--atr", "6.50", "--quote-age-sec", "10", "--minutes-to-high-impact", "45",
            ],
        )
        self.assertEqual(code, 0)
        self.assertEqual(ok["verdict"], "QUALIFIED_FOR_SIZING")

        code2, blocked = run_script(
            "intraday-setup-playbooks/scripts/qualify_setup.py",
            [
                "--symbol", "XAUUSD", "--playbook", "trend-pullback", "--direction", "long",
                "--regime", "range", "--entry", "2650", "--stop", "2642", "--target", "2668",
                "--spread", "0.25", "--atr", "6.50", "--quote-age-sec", "10", "--minutes-to-high-impact", "5",
            ],
        )
        self.assertEqual(code2, 2)
        self.assertEqual(blocked["verdict"], "STAND_ASIDE")
        self.assertGreaterEqual(len(blocked["blocks"]), 2)

    def test_backtest_requires_explicit_costs_and_accepts_explicit_zero(self) -> None:
        script = "backtesting-and-walkforward/scripts/validate_backtest.py"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "trades.json"
            rows = [{"r_multiple": value} for value in (0.5, 1, -0.1, 0.5) * 10]
            p.write_text(json.dumps(rows))
            code, report = run_script(script, ["--input", str(p)])
            self.assertEqual(code, 2)
            self.assertIn("cost_r", report["reasons"][0])
            p.write_text(json.dumps([dict(row, cost_r=0) for row in rows]))
            code, report = run_script(script, ["--input", str(p)])
            self.assertEqual(code, 0)
            self.assertEqual(report["verdict"], "QUALIFIED_FOR_FORWARD_EVAL")

    def test_journal_adherence_reports_partial_and_missing_evidence(self) -> None:
        script = "trade-journal-and-execution-audit/scripts/audit_journal.py"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "journal.csv"
            p.write_text("r_multiple,rule_adherent\n1,yes\n1,false\n1,\n1,unknown\n")
            code, report = run_script(script, ["--input", str(p)])
            self.assertEqual(code, 0)
            self.assertEqual(report["summary"]["rule_adherence_rate"], 0.5)
            self.assertEqual(report["summary"]["rule_adherence_assessed_count"], 2)
            self.assertEqual(report["summary"]["rule_adherence_unknown_count"], 2)
            p.write_text("r_multiple,rule_adherent\n1,\n")
            _, report = run_script(script, ["--input", str(p)])
            self.assertIsNone(report["summary"]["rule_adherence_rate"])

    def test_drift_startup_never_reports_healthy_without_required_observations(self) -> None:
        script = "live-monitoring-and-drift-guard/scripts/check_drift.py"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "journal.json"
            p.write_text("[]")
            args = ["--input", str(p), "--baseline-mean-r", "0", "--min-observations", "3"]
            code, report = run_script(script, args)
            self.assertEqual((code, report["status"]), (3, "INSUFFICIENT_DATA"))
            code, report = run_script(script, [*args, "--unknown-orders", "1"])
            self.assertEqual((code, report["status"]), (2, "HALT_ABSTAIN"))
            p.write_text('[{"r_multiple": 0}]')
            code, report = run_script(script, args)
            self.assertEqual((code, report["status"]), (3, "INSUFFICIENT_DATA"))
            p.write_text(json.dumps([{"r_multiple": 0}] * 3))
            code, report = run_script(script, args)
            self.assertEqual((code, report["status"]), (0, "OK"))
            p.write_text(json.dumps([{"r_multiple": 0}, {}, {"r_multiple": 0}]))
            code, report = run_script(script, args)
            self.assertEqual((code, report["status"]), (3, "INSUFFICIENT_DATA"))
            self.assertIn("Trade 2", report["note"])

    def test_recorded_session_replay_is_deterministic_and_reviewable(self) -> None:
        skill = "broker-data-quality-and-session-replay"
        fixture = SKILLS / skill / "examples/xauusd-trend-pullback.json"
        script = f"{skill}/scripts/replay_session.py"
        args = ["--input", str(fixture)]
        replay = run_cli(script, args)
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(replay.stdout, run_cli(script, args).stdout)
        decisions = {item["id"]: item for item in json.loads(replay.stdout)["decisions"]}
        self.assertEqual(decisions["qualified"]["sizing"]["lots"], "0.05")
        for key, stage in (
            ("stale-quote", "setup"), ("wide-spread", "setup"),
            ("missing-contract", "data_quality"), ("proxy-quote", "data_quality"),
        ):
            self.assertEqual(decisions[key]["verdict"], "STAND_ASIDE")
            self.assertEqual(decisions[key]["stage"], stage)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "replay.json"
            p.write_text(replay.stdout)
            result = run_cli("shadow-session-review/scripts/review_session.py", ["--input", str(p)])
            self.assertEqual(result.returncode, 0, result.stderr)
            review = json.loads(result.stdout)
            self.assertEqual(review["counts"]["REPLAY_QUALIFIED_ORIGINAL_STOOD_ASIDE"], 1)
            self.assertEqual(review["counts"]["evidence_gaps"], 2)

    def test_capture_records_original_once_and_exports_to_replay(self) -> None:
        skill = "broker-data-quality-and-session-replay"
        session = json.loads((SKILLS / skill / "examples/xauusd-trend-pullback.json").read_text())
        decision = session.pop("decisions")[0]
        observed = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
        decision["decision_at"] = observed
        decision["quote"].update(quoted_at=observed, received_at=observed)
        decision["context"]["available_at"] = observed
        decision["risk"]["available_at"] = observed
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            db = root / "capture.sqlite"
            data = root / "input.json"
            script = f"{skill}/scripts/capture_session.py"

            def capture(*args):
                return run_cli(script, ["--db", str(db), *args])

            data.write_text(json.dumps(session))
            init = capture("init", str(data))
            self.assertEqual(init.returncode, 0, init.stderr)
            data.write_text(json.dumps(decision))
            record = capture("record", str(data))
            self.assertEqual(record.returncode, 0, record.stderr)
            decision["recorded_reason"] = "Attempted replacement"
            data.write_text(json.dumps(decision))
            self.assertEqual(capture("record", str(data)).returncode, 2)
            export = capture("export")
            self.assertEqual(export.returncode, 0, export.stderr)
            data.write_text(export.stdout)
            replay = run_cli(f"{skill}/scripts/replay_session.py", ["--input", str(data)])
            self.assertEqual(replay.returncode, 0, replay.stderr)
            row, = json.loads(replay.stdout)["decisions"]
            self.assertEqual(row["verdict"], "QUALIFIED")
            self.assertNotEqual(row["recorded_reason"], "Attempted replacement")
            self.assertGreaterEqual(datetime.fromisoformat(row["captured_at"]), datetime.fromisoformat(observed))

    def test_registry_preserves_trials_and_compares_matched_folds(self) -> None:
        script = "experiment-registry-and-baseline-comparison/scripts/experiment_registry.py"
        with tempfile.TemporaryDirectory() as td:
            data = Path(td) / "input.json"
            db = Path(td) / "experiments.sqlite"
            versions = {"dataset_version": "capture-v1", "cost_model": "cost-v1", "split_plan_version": "splits-v1"}
            spec = {
                "id": "exp", "hypothesis": "The filter improves the baseline.", "baseline": "Unfiltered",
                **versions, "min_incremental_net_r": "0.25",
                "folds": [{"id": "fold", "start": "2026-01-01", "end": "2026-01-02"}],
            }

            def command(*args, code=0):
                result = run_cli(script, ["--db", str(db), *args])
                self.assertEqual(result.returncode, code, result.stderr)
                return json.loads(result.stdout) if code == 0 else None

            data.write_text(json.dumps(spec))
            command("register", str(data))
            command("register", str(data), code=2)
            command("start", "exp", "baseline", "Unfiltered")
            command("start", "exp", "filter", "Frozen filter")
            command("start", "exp", "failed", "Unavailable feed")
            data.write_text(json.dumps({"status": "failed", "reason": "Missing data."}))
            command("finish", "exp", "failed", str(data))
            for trial, net_r in (("baseline", "1.10"), ("filter", "1.50")):
                outcome = {
                    "status": "completed", **versions, "evidence_ref": f"runs/{trial}.json",
                    "folds": [{"id": "fold", "net_r": net_r, "cost_r": "0.15", "n_trades": 3}],
                }
                data.write_text(json.dumps(dict(outcome, cost_model="unregistered")))
                command("finish", "exp", trial, str(data), code=2)
                data.write_text(json.dumps(outcome))
                command("finish", "exp", trial, str(data))
                command("finish", "exp", trial, str(data), code=2)
            report = command("report", "exp")
            self.assertEqual(report["trials_accounted"], 3)
            self.assertEqual(report["trials"]["failed"]["outcome"]["status"], "failed")
            self.assertEqual(report["comparisons"]["filter"]["incremental_net_r"], "0.40")
            self.assertTrue(report["comparisons"]["filter"]["exceeds_prespecified_threshold"])


if __name__ == "__main__":
    unittest.main()
