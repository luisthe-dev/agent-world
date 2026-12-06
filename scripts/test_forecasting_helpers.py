"""Behavioral fixtures for the bundled forecast research CLI helpers."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "agents-skills" / "skills"
JOURNAL = "forecast-journal-and-calibration/scripts/score_journal.py"
SPORTS = "sportsbook-odds-and-settlement/scripts/evaluate_sportsbook.py"
CONTRACT = "event-contract-resolution-and-pricing/scripts/evaluate_contract.py"


def at(clock):
    return f"2026-12-03T{clock}Z"


def run(script, data, *args):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "input"
        text = "\n".join(map(json.dumps, data)) if isinstance(data, list) else json.dumps(data)
        path.write_text(text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SKILLS / script), str(path), *args],
            capture_output=True, text=True, check=False,
        )


def forecast(record_id, issue, target="release", **updates):
    return dict(type="forecast", id=record_id, target_id=target, event_id=target,
                horizon="same day", target_kind="settlement", mode="prospective",
                issued_at=at(issue), information_cutoff=at(issue), model_version="v1",
                rules_version="first release", baseline_id="frequency",
                forecast={"yes": "0.75", "no": "0.25"}, baseline={"yes": "0.5", "no": "0.5"},
                evidence=[{"source": "Official preview", "available_at": at("09:00:00")}]) | updates


def sportsbook():
    key = dict(operator="book", event_id="fixture", market_id="moneyline",
               period="regulation", line_key="none", rules_version="house-v1", snapshot_id="capture")
    quotes = [
        key | dict(selection=selection, status="open", provider_at=at("11:59:59"),
                   retrieved_at=at("12:00:00"), format=fmt, odds=odds)
        for selection, fmt, odds in (("home", "fractional", "11/10"), ("draw", "american", "+300"),
                                     ("away", "decimal", "3"))
    ]
    return key | dict(as_of=at("12:00:00"), phase="pregame", max_age_seconds="3",
                      max_skew_seconds="1", expected_selections=["home", "draw", "away"], quotes=quotes)


def contract():
    rules = dict(version="first print", text="Resolve using the first published release.",
                 source="official rules snapshot", captured_at=at("10:00:00"))
    fills = [{"price": "0.55", "quantity": "1"}, {"price": "0.60", "quantity": "1"}]
    return dict(
        contract_id="release-yes", outcome_side="YES", currency="USD", as_of=at("12:00:00"),
        market_close_at=at("13:00:00"), observation_cutoff=at("13:30:00"),
        expected_resolution_at=at("14:00:00"), frozen_rules=rules,
        current_rules=rules | {"captured_at": at("11:59:00")},
        terminal_payouts={"yes": "1", "no": "0", "invalid": "0.50"},
        book=dict(contract_id="release-yes", outcome_side="YES", rules_version="first print",
                  status="open", provider_at=at("11:59:58"), retrieved_at=at("11:59:59"),
                  max_age_seconds=3, asks=[fills[0], fills[1] | {"quantity": "4"}]),
        paper=dict(quantity="2", probabilities={"yes": "0.65", "no": "0.30", "invalid": "0.05"},
                   rounded_fees={"for_fills": fills, "source": "venue schedule and rounding",
                                 "total_by_state": {"yes": "0.07", "no": "0.04", "invalid": "0"}}),
    )


class ForecastingHelpersTest(unittest.TestCase):
    def result(self, script, data, *args):
        response = run(script, data, *args)
        self.assertEqual(response.returncode, 0, response.stderr)
        return json.loads(response.stdout)

    def rejected(self, script, data, message, *args):
        response = run(script, data, *args)
        self.assertEqual(response.returncode, 2)
        self.assertIn(message, response.stderr)

    def test_journal_scores_first_eligible_and_separates_replay(self):
        rows = [
            forecast("original", "10:00:00"),
            forecast("revision", "10:30:00", supersedes="original"),
            forecast("too-late", "11:15:00", supersedes="revision"),
            forecast("replay", "15:00:00", information_cutoff=at("10:00:00"), mode="historical_replay"),
            dict(type="outcome", id="official", target_id="release", status="resolved",
                 outcome="yes", source="official venue", first_observable_at=at("11:00:00"),
                 recorded_at=at("14:00:00")),
        ]
        report = self.result(JOURNAL, rows, "--as-of", at("16:00:00"))
        groups = {row["mode"]: row for row in report["groups"]}
        self.assertEqual(groups["historical_replay"]["scored"], 1)
        prospective = groups["prospective"]
        self.assertEqual(prospective["scored"], 1)
        self.assertEqual(prospective["excluded"], {"later_revision": 1, "outcome_already_observable": 1})
        self.assertEqual(prospective["forecast"]["brier"], 0.125)
        self.assertEqual(prospective["baseline"]["brier"], 0.5)
        self.assertEqual(sum(row["count"] for row in prospective["calibration"]), 4)

    def test_journal_validates_duplicates_and_future_evidence(self):
        row = forecast("one", "10:00:00")
        self.rejected(JOURNAL, [row, row], "duplicate record id", "--as-of", at("16:00:00"))
        row["evidence"][0]["available_at"] = at("10:00:01")
        self.rejected(JOURNAL, [row], "available at its information cutoff", "--as-of", at("16:00:00"))

    def test_journal_appends_corrections_and_applies_declared_log_floor(self):
        row = forecast("one", "10:00:00", forecast={"yes": "1", "no": "0"})
        outcome = dict(type="outcome", id="initial", target_id="release", status="resolved",
                       outcome="yes", source="venue", first_observable_at=at("11:00:00"),
                       recorded_at=at("14:00:00"))
        correction = outcome | dict(id="correction", supersedes="initial", outcome="no",
                                    recorded_at=at("15:30:00"), first_observable_at=at("15:00:00"))
        rows = [row, forecast("too-late", "12:00:00", supersedes="one"), outcome, correction]
        earlier = self.result(JOURNAL, rows, "--as-of", at("15:00:00"))
        later = self.result(JOURNAL, rows, "--as-of", at("16:00:00"), "--log-loss-floor", "0.01")
        self.assertEqual(earlier["groups"][0]["forecast"]["brier"], 0)
        self.assertAlmostEqual(later["groups"][0]["forecast"]["log_loss"], 4.605170185988091)
        self.assertEqual(later["groups"][0]["excluded"], {"outcome_already_observable": 1})

    def test_sports_three_way_and_quarter_line_returns(self):
        report = self.result(SPORTS, sportsbook())
        self.assertEqual(report["decimal_odds"], {"home": "2.1", "draw": "4", "away": "3"})
        snapshot = sportsbook()
        snapshot.update(market_id="handicap", line_key="home -0.25", expected_selections=["home", "away"])
        snapshot["quotes"] = [quote | dict(market_id="handicap", line_key="home -0.25")
                              for quote in snapshot["quotes"] if quote["selection"] != "draw"]
        snapshot["paper"] = {"selection": "home", "states": [
            dict(name="win", probability="0.50", win_fraction="1", loss_fraction="0", cost_per_unit="0"),
            dict(name="draw", probability="0.25", win_fraction="0", loss_fraction="0.5", cost_per_unit="0"),
            dict(name="loss", probability="0.25", win_fraction="0", loss_fraction="1", cost_per_unit="0"),
        ]}
        report = self.result(SPORTS, snapshot)
        self.assertEqual(report["net_per_unit_by_state"]["draw"], "-0.5")
        self.assertEqual(report["expected_net_per_unit"], "0.175")

    def test_sports_rejects_mismatched_closed_stale_and_incomplete_books(self):
        for update, message in [
            ({"period": "includes overtime"}, "unmatched"),
            ({"status": "suspended"}, "closed quote"),
            ({"provider_at": at("11:59:50")}, "stale"),
        ]:
            with self.subTest(update=update):
                snapshot = sportsbook()
                snapshot["quotes"][0].update(update)
                self.rejected(SPORTS, snapshot, message)
        snapshot = sportsbook()
        snapshot["quotes"].pop(1)
        self.rejected(SPORTS, snapshot, "incomplete market")

    def test_sports_in_play_requires_matching_event_state(self):
        snapshot = sportsbook() | dict(phase="in_play", event_state_id="clock-v2",
                                      event_state_at=at("12:00:00"), event_state_source="official feed")
        for quote in snapshot["quotes"]:
            quote["event_state_id"] = "clock-v2"
        self.result(SPORTS, snapshot)
        snapshot["quotes"][0]["event_state_id"] = "clock-v1"
        self.rejected(SPORTS, snapshot, "out of sync")

    def test_contract_depth_and_state_based_fees(self):
        data = contract()
        report = self.result(CONTRACT, data)
        self.assertEqual(report["quote_cost"], "1.15")
        self.assertEqual(report["expected_net_total"], "0.1425")
        data["paper"]["quantity"] = "6"
        self.rejected(CONTRACT, data, "depth is insufficient")
        data["book"]["asks"] = []
        self.rejected(CONTRACT, data, "depth is insufficient")

    def test_contract_rejects_stale_book_and_unmatched_rounded_fees(self):
        data = contract()
        data["book"]["provider_at"] = at("11:59:50")
        self.rejected(CONTRACT, data, "book is stale")
        data = contract()
        data["paper"]["rounded_fees"]["for_fills"] = [{"price": "0.55", "quantity": "2"}]
        self.rejected(CONTRACT, data, "exact modeled fills")

    def test_contract_amendment_and_pending_dispute_then_corrected_payout(self):
        data = contract()
        changed = deepcopy(data)
        changed["current_rules"]["text"] = "Resolve using a revised release."
        self.assertEqual(self.result(CONTRACT, changed)["status"], "rules_changed")
        data.pop("paper")
        data["as_of"] = at("16:00:00")
        data["settlement_history"] = [
            dict(id="pending", status="disputed", recorded_at=at("14:00:00"), source="venue"),
        ]
        pending = self.result(CONTRACT, data)
        self.assertEqual(pending["settlement_status"], "disputed")
        self.assertNotIn("settled_payout_per_contract", pending)
        data["settlement_history"].extend([
            dict(id="final", supersedes="pending", status="final", outcome="no",
                 recorded_at=at("15:00:00"), source="venue"),
            dict(id="correction", supersedes="final", status="final", outcome="invalid",
                 recorded_at=at("15:30:00"), source="venue"),
        ])
        self.assertEqual(self.result(CONTRACT, data)["settled_payout_per_contract"], "0.50")
