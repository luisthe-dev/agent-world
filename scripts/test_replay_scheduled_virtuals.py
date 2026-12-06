"""Replay gates for point-in-time Virtuals research."""

from decimal import Decimal
import json
import unittest

from replay_scheduled_virtuals import evaluate, load_decisions, select_ticket, ticket_status
from review_scheduled_virtuals_patterns import review_market


def candidate(event, round_id, odds, baseline, model, settlement="win"):
    return {"event_id": event, "round_id": round_id, "market": "full time 2.5", "selection": "under",
            "odds": odds, "baseline_probability": baseline, "candidate_probability": model,
            "captured_at": "2026-12-03T12:00:00+01:00", "closes_at": "2026-12-03T12:05:00+01:00",
            "outcome_at": "2026-12-03T12:08:00+01:00", "settlement": settlement}


def decision(*rows):
    return json.dumps({"decision_at": "2026-12-03T12:01:00+01:00", "candidates": rows})


class VirtualsReplayTest(unittest.TestCase):
    def test_pattern_review_embargoes_the_immediately_preceding_round(self):
        rounds = [(None, i + 1, [(i, "Home", "Away", 1, 1)]) for i in range(6)]
        revised = rounds.copy()
        revised[4] = (None, 5, [(4, "Home", "Away", 0, 0)])
        original = review_market(rounds, lambda total: total >= 2)
        changed = review_market(revised, lambda total: total >= 2)
        self.assertEqual(original["models"], changed["models"])
        self.assertNotEqual(original["forecast_at_capture"], changed["forecast_at_capture"])

    def test_exact_threshold_and_no_duplicate_fixtures(self):
        a = candidate("A", "round1", "1.9", "0.80", "0.79996")
        alt = a | {"selection": "over", "baseline_probability": "0.85"}
        b = candidate("B", "round1", "1.8", "0.83", "0.81")
        rows, = load_decisions([decision(a, alt, b)])
        self.assertIsNone(select_ticket(rows, "candidate_probability", 2, Decimal(3), Decimal("0.8"), False))
        self.assertIsNone(select_ticket(rows, "baseline_probability", 2, Decimal(3), Decimal("0.8"), True))
        legs, odds, _ = select_ticket(rows, "baseline_probability", 2, Decimal(3), Decimal("0.8"), False)
        self.assertEqual({row["event_id"] for row in legs}, {"A", "B"})
        self.assertEqual(odds, Decimal("3.42"))

    def test_replay_exposes_baseline_outperformance_and_voids(self):
        a = candidate("A", "round1", "1.9", "0.83", "0.51")
        b = candidate("B", "round2", "1.8", "0.86", "0.80", "void")
        rows = list(load_decisions([decision(a, b)]))
        result = evaluate(rows, Decimal(3), 2, Decimal("0.5"))
        self.assertLess(result["leg_scores"]["baseline_probability"]["binary_brier"],
                        result["leg_scores"]["candidate_probability"]["binary_brier"])
        two_legs = next(r for r in result["ticket_policies"] if r["legs"] == 2 and r["distinct_rounds_required"])
        self.assertEqual(two_legs["baseline_probability"]["settlements"], {"void_adjusted": 1})
        self.assertIsNone(two_legs["candidate_probability"]["matched_full_win_rate"])
        self.assertEqual(ticket_status([a, b | {"settlement": None}]), "pending")

    def test_rejects_duplicate_and_unavailable_evidence(self):
        row = candidate("A", "round1", "1.9", "0.83", "0.51")
        with self.assertRaisesRegex(ValueError, "duplicate event"):
            list(load_decisions([decision(row, row)]))
        with self.assertRaisesRegex(ValueError, "unavailable or closed"):
            list(load_decisions([decision(row | {"captured_at": row["closes_at"]})]))
        with self.assertRaisesRegex(ValueError, "at or before close"):
            list(load_decisions([decision(row | {"outcome_at": row["closes_at"]})]))

    def test_filters_stale_quotes_and_limits_the_next_rounds(self):
        first = candidate("A", "cycle-36", "1.9", "0.80", "0.81") | {"round_offset": 1}
        second = candidate("B", "cycle-37", "1.8", "0.80", "0.81") | {"round_offset": 2}
        third = candidate("C", "cycle-38", "2", "0.85", "0.85") | {"round_offset": 3}
        stale = first | {"event_id": "D", "captured_at": "2026-12-02T12:00:00+01:00"}
        rows, = load_decisions([decision(first, second, third, stale)],
                               max_quote_age_seconds=60, next_rounds=2)
        self.assertEqual([row["event_id"] for row in rows], ["A", "B"])
        with self.assertRaisesRegex(ValueError, "round_offset and round_id disagree"):
            list(load_decisions([decision(first, second | {"round_offset": 1})], next_rounds=2))

    def test_rejects_a_ticket_with_excess_capture_skew(self):
        first = candidate("A", "round1", "1.9", "0.80", "0.81")
        second = candidate("B", "round2", "1.8", "0.80", "0.81") | {
            "captured_at": "2026-12-03T12:00:31+01:00"}
        rows, = load_decisions([decision(first, second)])
        args = (rows, "candidate_probability", 2, Decimal(3), Decimal("0.75"), True)
        self.assertIsNone(select_ticket(*args, max_quote_skew_seconds=30))
        self.assertIsNotNone(select_ticket(*args, max_quote_skew_seconds=31))

    def test_full_ticket_floor_applies_before_rounding_and_in_replay(self):
        a = candidate("A", "round1", "1.8", "0.80", "0.80")
        b = candidate("B", "round2", "1.8", "0.75", "0.75")
        rows, = load_decisions([decision(a, b)])
        args = (rows, "candidate_probability", 2, Decimal(3), Decimal("0.75"), True)
        self.assertIsNotNone(select_ticket(*args, minimum_ticket_probability=Decimal("0.60")))
        self.assertIsNone(select_ticket(*args, minimum_ticket_probability=Decimal("0.60001")))
        result = evaluate([rows], Decimal(3), 2, Decimal("0.75"),
                          minimum_ticket_probability=Decimal("0.60001"))
        self.assertEqual(result["minimum_ticket_probability"], "0.60001")
        self.assertTrue(all(p["candidate_probability"]["selected"] == 0 for p in result["ticket_policies"]))
