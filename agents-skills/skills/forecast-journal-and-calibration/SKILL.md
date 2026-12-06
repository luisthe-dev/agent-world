---
name: forecast-journal-and-calibration
description: Validate prospective and replay forecasts, preserve revisions, and compare probability calibration and scores with a matched baseline.
---

# Forecast Journal and Calibration

Use when issuing forecasts that will be tracked, reconciling their outcomes, or evaluating probability performance. Before evaluation, define the target and horizon, scoring population, frozen baseline, decision cutoffs and log-loss floor. Use separate targets for the underlying event and venue settlement when their definitions differ. Keep forecast accuracy and paper financial results in separate reports.

## Journal contract

Append one JSON object per line in a private journal. Preserve prior records and their original evidence. Each `target_id` identifies one defined event or settlement outcome and horizon. Use an external timestamped record if you need to prove when a forecast actually existed. This helper validates supplied timestamps and links.

- **Forecast:** `type: "forecast"`, unique `id`, `target_id`, `event_id`, `horizon`, `target_kind` (`event` or `settlement`), `mode` (`prospective` or `historical_replay`), `issued_at`, `information_cutoff`, `model_version`, `rules_version`, and `baseline_id`. Supply `forecast` and `baseline` as maps from the same outcome labels to probabilities summing to one. Supply `evidence` as a nonempty list of objects with `source` and first `available_at`. For prospective records use the issue time as cutoff. For replays use the historical decision time, and retain the actual later issue time. A revision adds `supersedes` pointing to the preceding record for the same target and mode.
- **Outcome:** `type: "outcome"`, unique `id`, `target_id`, `source`, `recorded_at`, and `status` (`pending`, `disputed`, `resolved`, or `void`). Supply `first_observable_at` when known and `outcome` for a resolved record. A void can be a scored outcome only if the forecast defined it as such and the outcome record resolves to that label. Link a correction with `supersedes` and preserve the earliest credible time the result was observable. When settlement is the target, use the earliest time the result was ascertainable under the rule, even when the venue posted the payout later.
- Use timezone-qualified ISO timestamps. Encode precision-sensitive probabilities as decimal strings. Record any simulated fill and its quote evidence in a separate paper journal keyed by forecast ID.

```sh
python3 scripts/score_journal.py forecasts.jsonl --as-of 2026-12-03T18:00:00Z
```

The report compares forecast and baseline on the same targets, using the first eligible forecast per target and mode. It breaks out prospective and historical replay, event and settlement, and baseline ID. The Brier score is the sum of squared error over outcomes (twice the usual positive-class-only binary score). The log-loss floor is declared in the output. Calibration bins have inclusive lower edges and exclusive upper edges, with 1 included in the last bin. Report bin counts and exclusions. Use distinct predeclared horizons when comparing updates, and retain event grouping when estimating uncertainty or constructing held-out folds.
