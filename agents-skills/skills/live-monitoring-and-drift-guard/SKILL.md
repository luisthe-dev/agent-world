---
name: live-monitoring-and-drift-guard
description: Monitor paper, demo, and live strategy performance for expectancy decay, calibration drift, slippage expansion, consecutive-loss circuit breakers, and unknown broker order states using CUSUM and Page-Hinkley checks. Use before scaling a strategy or during ongoing supervision.
---

# Live Monitoring and Drift Guard

Use this skill during demo/paper forward evaluation and live strategy supervision. A strategy qualified on historical data can silently degrade when spreads widen, regimes shift, or execution latency changes.

## Core Monitoring Dimensions

1. **Expectancy drift (CUSUM & Page-Hinkley):** Track cumulative negative deviation of realized `r_multiple` against the strategy's frozen out-of-sample baseline mean (`--baseline-mean-r`) and standard deviation (`--baseline-std-r`).
2. **Execution cost & slippage drift:** Compare realized slippage (`slippage_bps`) against the baseline model assumption. Even a small persistent slippage increase can erase an intraday edge.
3. **Hard circuit breakers:**
   - **Max rolling drawdown in R** (`--max-dd-r`, default `6.0R`)
   - **Consecutive losses** (`--max-consec-losses`, default `5`)
   - **Unknown / unreconciled broker order state:** Immediately halts new entries until broker fill/position records reconcile the state.
4. **Action tiers:**
   - `OK`: Within baseline bounds; normal risk budget applies.
   - `INSUFFICIENT_DATA`: The minimum number of observations has yet to be reached. Preserve startup status and abstain from drift-based promotion or normal-risk decisions. Hard circuit breakers still take priority.
   - `WARN_REDUCE_SIZE`: Early drift warning (e.g., CUSUM warning threshold or slippage > 1.5x baseline). Cut risk size to `0.5x` and flag for Quant Trader review.
   - `HALT_ABSTAIN`: Hard drift breach, circuit breaker hit, or unresolved broker state. Stop new entries immediately; manage/protect existing positions per approved exit policy.

## Deterministic Helper Script

Run `scripts/check_drift.py` (Python standard library only) against a forward/live JSONL or CSV trade log:

```bash
python3 agents-skills/skills/live-monitoring-and-drift-guard/scripts/check_drift.py \
  --input live_trades.jsonl \
  --baseline-mean-r 0.25 \
  --baseline-std-r 1.10 \
  --baseline-slippage-bps 1.5 \
  --min-observations 30 \
  --max-dd-r 6.0 \
  --max-consec-losses 5 \
  --json
```

Prespecify `--min-observations` for the strategy and review window. Its CLI default is one observation. Provide finite `r_multiple` or finite `net_pnl` with positive finite `risk_amount` for each observation. Incomplete or invalid rows report insufficient data. Exit codes are 0 for OK, 1 for a warning, 2 for a halt, and 3 for insufficient data.

## Unknown-Order-State Recovery Runbook (Exness)

When an order submission times out, returns an ambiguous error, or disconnects:
1. **Freeze new entries** (`HALT_ABSTAIN`) for the affected account/symbol.
2. **Query broker ground truth** (Exness open positions, pending orders, and recent deal history by client/broker order ID).
3. **Never blind-retry** an order with a new client ID before confirming the prior attempt was rejected or not filled.
4. **Verify protective stops** on any discovered fill; install or tighten SL/TP immediately if missing.
5. Resume only after the durable operation journal matches broker state.
