---
name: sportsbook-odds-and-settlement
description: Audit sportsbook snapshots, convert odds, remove margin from complete markets, and calculate paper returns under operator settlement terms.
---

# Sportsbook Odds and Settlement

Use for sportsbook price comparisons and paper valuation. Verify the active house rules and canonical fixture, participant, selection, line, period, and settlement IDs. Treat regulation and overtime markets separately, even when teams and quoted odds coincide.

1. Obtain a provider capture showing every expected selection concurrently open at one sportsbook. Record provider timestamps separately from retrieval timestamps. Declare maximum quote age and synchronization skew for the sport, feed, and pregame or in-play phase. For in-play analysis, align the verified event state to the quote. An incomplete snapshot can support a standalone break-even calculation from a verified price. A complete snapshot is required for overround or proportional margin removal.
2. Model the listed selection's terminal outcomes. For a quarter line, split the stake across its component lines and combine their settlements into win, loss and returned fractions. Apply operator-specific rules for dead heats, participation, cancellations, correlated outcomes and payouts. Use narrative analysis when the actual payout cannot be represented by the inputs.
3. Record odds, quote age, break-even, conditional no-vig estimate, and hypothetical return with scenario probabilities and costs. Run sensitivity against plausible price and probability changes. Pass on paper evaluation when provenance, synchronization, settlement, or evidence for an edge is inadequate.

## Snapshot helper

Run `python3 scripts/evaluate_sportsbook.py snapshot.json`. This validates a complete snapshot and optionally computes paper returns. Populate the following fields from verified evidence:

| Object | Required fields |
| --- | --- |
| Snapshot | `operator`, `event_id`, `market_id`, `period`, `line_key`, `rules_version`, provider `snapshot_id`, `as_of`, `phase` (`pregame` or `in_play`), `max_age_seconds`, `max_skew_seconds`, `expected_selections`, `quotes` |
| In-play snapshot | Also supply `event_state_id`, `event_state_at`, and `event_state_source` |
| Each quote | Repeat the seven snapshot identifiers from `operator` through `snapshot_id`. Supply `selection`, `status: "open"`, `provider_at`, `retrieved_at`, `format` (`american`, `decimal`, or `fractional`), `odds`, conditional `event_state_id`, and `valid_until` when provided |
| Optional `paper` | `selection` and `states`, each with `name`, `probability`, `win_fraction`, `loss_fraction`, and `cost_per_unit`. The remaining stake fraction is returned. |

Use timezone-qualified ISO timestamps and decimal strings for numeric precision. Fractional odds use strings such as `"11/10"`. Derive `expected_selections` and the common line key from market definitions, before looking at available quote rows. Proportional probabilities are conditional on a decisive outcome when a shared push exists, and reflect the normalization method. The helper validates normalized inputs. Preserve the original quote and rule evidence for review.
