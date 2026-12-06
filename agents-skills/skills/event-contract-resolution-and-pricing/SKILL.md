---
name: event-contract-resolution-and-pricing
description: Audit versioned prediction-market rules, reconcile lifecycle and payout states, and model paper buys from verified pricing depth and fees.
---

# Event Contract Resolution and Pricing

Use for prediction-market contract research. Verify the exact predicate, source, reporting period, threshold inclusivity, timezone, and release or revision selected by the rules. Track market close, underlying observation cutoff, expected resolution, and official final settlement independently.

1. Keep exact rule snapshots with source, capture time and version. Compare the frozen rules with the current rules. If terms differ materially or conflict, pause paper pricing, retain both versions, and reconcile which applies. The helper flags any snapshot version or text change. Review presentation-only changes explicitly and preserve the original evidence.
2. Enumerate exhaustive terminal payouts in the contract currency, including fractional payouts or invalid outcomes when the rules permit them. Keep pending and disputed statuses as lifecycle records. Append sourced final results and corrections with links to the prior record.
3. Price a hypothetical buy from the observed ask side in price order. Treat derived asks as evidence only when the venue documents the transformation. A bid, last trade, or midpoint remains indicative for immediate buys. Require timestamped depth sufficient for the full quantity and calculate the venue's rounded fee for the exact modeled fills. The ask already includes the entry spread. Include applicable state-dependent fees and refunds through the supplied fees and payout states, and disclose time to settlement.

## Rules and paper pricing helper

Run `python3 scripts/evaluate_contract.py contract.json`. Decimal fields accept strings and timestamps require an explicit timezone. Normalize provider-specific formats before passing them to the helper.

| Object | Required fields |
| --- | --- |
| Contract | `contract_id`, `outcome_side`, `currency`, `as_of`, `market_close_at`, `observation_cutoff`, `expected_resolution_at`, `frozen_rules`, `current_rules`, and `terminal_payouts` (state to cash payout per contract) |
| Each rules snapshot | `version`, `source`, `captured_at`, and exact `text` |
| Optional `settlement_history` | Append `id`, `supersedes` where applicable, `status` (`pending`, `disputed`, or `final`), `recorded_at`, `source`, and `outcome` for final entries |
| Optional `paper` | `quantity`, `probabilities` for every terminal state, and `rounded_fees` with `source`, `for_fills` (ordered `price` and `quantity` rows), and `total_by_state` for the entire fill size |
| `book` when pricing | `contract_id`, `outcome_side`, `rules_version`, `status: "open"`, `provider_at`, `retrieved_at`, `max_age_seconds`, distinct ascending `asks` with `price` and `quantity` |

The helper hashes the supplied rule texts, checks the inputs, and reports modeled fills and cash returns. Derive settlement states and rounded venue fees from the authoritative terms and cite the source. Treat insufficient depth, unknown fees, and rule changes as reasons to pass on paper pricing.
