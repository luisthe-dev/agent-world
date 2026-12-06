# Forecast Validation and Paper Evaluation

## Forecast record

Record forecasts before their outcomes are observable under the target definition, including when official settlement comes later. Preserve the original record and append dated updates linked to their predecessors. Use the [Forecast Journal and Calibration skill](../../agents-skills/skills/forecast-journal-and-calibration/SKILL.md) for the record schema and scoring helper.

| Field | Record |
| --- | --- |
| Identity and horizon | Forecast and target IDs, prospective or historical replay, event and selection or contract ID, venue and versioned rules, issue time, information cutoff, observation deadline and timezone |
| Evidence | Source and publication time, time first available to the forecast, data gaps, and revision policy |
| Probabilities | Defined outcomes, point estimate, credible scenarios or justified uncertainty interval, baseline, method version and relevant assumptions |
| Price snapshot | Exact line or contract, odds or bid and ask, provider time, retrieval time, available size where observable, costs, and freshness criterion |
| Decision | Forecast only, paper entry, or pass, with the reason, price validity, hypothetical size, and evidence that would trigger an update |
| Evaluation | First time the target was observable, official settlement evidence and time, applicable payout, score, and simulated P&L if a fill was recorded |

## Comparable prices and settlement math

- **Sportsbooks.** Decimal odds `d` imply raw break-even `1/d` conditional on a win/loss outcome when other outcomes return the full stake. For a complete set of mutually exclusive win selections from the same operator, line and timestamp, proportional normalization divides each reciprocal by their sum. Record the method. When a shared push is possible, interpret the normalized distribution conditional on a decisive result. For one unit staked, with full-price wins, losses and full-return pushes, expected net return is `p(win) × (d − 1) − p(loss)`. For example, with odds of 2.10, a 47% win probability and an 8% push probability, the loss probability is 45% and expected return before fees is 0.067 units. For quarter lines or dead heats, enumerate partial payouts and use the actual net return in each state. Price parlays from joint probabilities and operator terms.
- **Event contracts.** For a buy held to resolution, sum settlement-state probabilities times their per-contract cash payouts, then subtract the executable-side modeled acquisition price and expected costs. A $1/$0 contract with a 60% YES forecast, a $0.55 buy price and $0.02 total modeled fees has $0.03 expected net per contract before any other costs. A conditional fee or partial refund belongs in the state where it occurs. Use depth-weighted prices for multi-level simulated fills. Keep venue precision and apply the venue's documented rounding before reporting settled amounts.
- **Compare like with like.** Distinguish forecast probability, market-implied benchmark, break-even probability and expected return. Reassess estimated value under reasonable changes in probability, price and costs. When terms, data or execution assumptions prevent a defensible comparison, preserve the forecast and document the pass.

Use the [sportsbook snapshot helper](../../agents-skills/skills/sportsbook-odds-and-settlement/SKILL.md) for complete-market odds and fractional settlement math and the [event-contract helper](../../agents-skills/skills/event-contract-resolution-and-pricing/SKILL.md) for rule versions, lifecycle and paper pricing.

## Sportsbook ticket research decision

Deliver this evidence with every proposed ticket, revision, or no-ticket decision. Timestamp the fixture assessment before price-based selection. Preserve the original match assessment and append updates as evidence changes.

| Part | Minimum evidence |
| --- | --- |
| Match research | Exact fixture, kickoff and timezone, source links and availability times, comparable sample, key evidence, plausible match scenarios, and unresolved inputs |
| Candidate check | Market and settlement conditions, evidence for and against, strongest diagnostic or counterexample, and any corroboration or source conflicts |
| Probability test | Baseline, estimation method and inputs, uncertainty or sensitivity, market-implied reference where available, break-even and expected net return under actual settlement rules |
| Selection decision | Qualified or pass for each candidate considered for the ticket, with the reason, displayed odds and observation time, provider quote time when available, and confidence in evidence separate from estimated chance |
| Ticket decision | Qualified combination or reason for passing, combined price, estimated joint probability or the reason it cannot be defended, dependence and price-change assumptions, break-even, alternatives compared, and any overlaps with other tracked slips |

Use a bounded dependence or sensitivity check when multiplication under independence drives the conclusion. A bigger payout or additional legs cannot supply missing evidence. When only market prices can support an estimate, label it a market baseline and record the missing independent support for a value claim.

## Paper simulation boundaries

Keep stakes hypothetical and use paper units for simulation budgets. Pause wager or contract-entry simulation when the user describes chasing losses, using essential funds, or difficulty stopping. Offer factual analysis or support appropriate to what they disclose.

## Chronological evaluation

1. Define the forecast target, eligibility filters, decision time, baseline, scoring method and cost model before examining evaluation outcomes. Keep the full set of attempted models and eligible forecasts, including passes.
2. Use point-in-time features and chronological held-out or walk-forward evaluation. Keep forecasts for the same event together across splits and preserve repeated snapshots without weighting one event many times by accident. Use closing odds only as an after-the-fact benchmark if forecasting earlier. Keep revised facts out of earlier feature snapshots.
3. Score resolved binary forecasts with mean squared probability error (Brier score) or log loss. For categorical forecasts, score the full distribution and declare the scoring convention. Define how ambiguous, void, missing, or disputed outcomes are handled and report their counts. Show calibration with sample counts and uncertainty, with slices by horizon or market only where the sample supports them.
4. Simulate entries from time-stamped offers and defensible fill assumptions. Account for quote expiry, available size, costs, and realized settlement. Report paper returns, drawdown, assumed fills, and sample size on a separate basis from forecast scoring. If simulated results are grouped by related fixtures, contracts, or dates, use uncertainty estimates that reflect that dependence.
