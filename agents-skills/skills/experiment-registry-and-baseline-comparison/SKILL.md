---
name: experiment-registry-and-baseline-comparison
description: Register a trading hypothesis, baseline, costs, and held-out folds before evaluation. Preserve every strategy trial and compare its incremental net R on the same held-out folds.
---

# Experiment Registry and Baseline Comparison

The Quant Trader owns the experimental contract. The Data Specialist owns frozen data, split, and cost evidence. Compare a regime or Markov filter with a simple prespecified baseline, such as the same setup with the filter disabled. Match the symbol universe, risk budget, available information, cost model, and held-out dates. Include zero-trade folds for both variants.

## Before running any evaluation

Use a private SQLite file. Create an experiment JSON file with this structure. Fold boundaries are dates with an inclusive start and exclusive end.

```json
{
  "id": "trend-filter-001",
  "hypothesis": "The frozen regime filter improves net R over the same setup without the filter.",
  "baseline": "Unfiltered trend pullback",
  "dataset_version": "capture-v1",
  "cost_model": "bid-ask-commission-slippage-v1",
  "split_plan_version": "walk-forward-v1",
  "min_incremental_net_r": "0.50",
  "folds": [{"id": "held-out-1", "start": "2026-10-01", "end": "2026-10-08"}]
}
```

```bash
REGISTRY=agents-skills/skills/experiment-registry-and-baseline-comparison/scripts/experiment_registry.py
python3 "$REGISTRY" --db experiments.sqlite register experiment.json
python3 "$REGISTRY" --db experiments.sqlite start trend-filter-001 baseline "Unfiltered trend pullback"
python3 "$REGISTRY" --db experiments.sqlite start trend-filter-001 markov-v1 "Observed-state Markov filter"
```

## Record every outcome

Use `finish EXPERIMENT_ID TRIAL_ID OUTCOME.json` once per trial. A failed outcome uses `{"status":"failed","reason":"<specific failure>"}`. A completed outcome contains `status` set to `completed`, a reproducible `evidence_ref`, the same `dataset_version`, `cost_model` and `split_plan_version`, and a `folds` list in registered order. Each fold contains its `id`, signed `net_r`, explicit nonnegative `cost_r`, and integer `n_trades`. Explicit zeroes are required for a zero-trade fold.

Use `report EXPERIMENT_ID` for the retained trials and matched incremental net R. The comparison checks the prespecified improvement hurdle and includes in-progress and failed attempts in the raw trial count. Use the [walk-forward validator](../backtesting-and-walkforward/SKILL.md) and experiment evidence to assess cost sensitivity, selection bias, appropriate trial dependence assumptions, and uncertainty before forward evaluation. The registry records declared inputs and outcomes. Reproduce their lineage, leakage checks, and fold results from the evidence reference before relying on the comparison.
