---
name: backtesting-and-walkforward
description: Design and qualify point-in-time trading backtests with purged/embargoed walk-forward splits, realistic Exness CFD spread/swap/slippage modeling, short/reversal invariants, Deflated Sharpe Ratio (DSR), and cost-sensitivity stress testing. Use for systematic strategy evaluation before paper or demo promotion.
---

# Backtesting and Walk-Forward Qualification

Use this skill for systematic strategy backtesting, walk-forward validation, and selection-bias auditing. A raw in-sample Sharpe ratio or win rate is never sufficient evidence of a trading edge.

## Non-Negotiable Simulation Invariants

1. **Point-in-time causality:** Features, regime labels, scaling parameters, and state boundaries must be fitted strictly on training windows prior to the decision bar. Execute fills no earlier than the next bar open (or bid/ask quote) after signal availability.
2. **Purged and embargoed splits:** Whenever labels span multiple bars (e.g., triple-barrier or multi-bar holding horizons), purge training observations whose label horizon overlaps the test start, and add an embargo gap after each test fold before resuming training.
3. **Broker-realistic CFD costs (Exness focus):**
   - Model **bid/ask spread** explicitly (longs enter on ask, exit on bid; shorts enter on bid, exit on ask).
   - Add **commission** (Raw Spread / Zero accounts) and **slippage** (higher around London/NY opens and macro releases).
   - Include **overnight swap** and triple-swap Wednesdays for any position held past daily rollover.
4. **Execution edge cases:** Explicitly verify simulator behavior on:
   - Short positions (inverted P&L and margin sign).
   - Same-bar stop-loss and take-profit hits (assume worst-case stop-first unless tick data proves order).
   - Reversals (close existing leg + open opposite leg with two separate cost legs, not netted free).
   - Partial fills / weekend gaps (fills occur at the gap open, not the resting stop price).
5. **Trial log and selection-bias accounting:** Record every parameter set, feature variant, and filter tested (`N_trials`). Evaluate the best candidate with the **Deflated Sharpe Ratio (DSR)** (Bailey & Lopez de Prado, 2014) and cost-multiplier stress tests (`1.0x`, `1.5x`, `2.0x` friction).

## Deterministic Helper Script

Run `scripts/validate_backtest.py` (Python standard library only) on a CSV, JSON or JSONL trade log. Each row needs `r_multiple` and explicit nonnegative `cost_r`, or `net_pnl`, explicit `cost`, and positive `risk_amount`. When provided, `gross_pnl` must reconcile with net P&L plus cost magnitude. Record a numeric zero when evidence supports a zero cost.

```bash
python3 agents-skills/skills/backtesting-and-walkforward/scripts/validate_backtest.py \
  --input trades.jsonl \
  --trials 20 \
  --periods-per-year 252 \
  --min-trades 30 \
  --min-dsr 0.95 \
  --max-dd-r 10 \
  --json
```

### Generate Purged & Embargoed Walk-Forward Splits

```bash
python3 agents-skills/skills/backtesting-and-walkforward/scripts/validate_backtest.py \
  --split-plan \
  --total-bars 10000 \
  --train-bars 3000 \
  --test-bars 1000 \
  --purge-bars 50 \
  --embargo-bars 50 \
  --anchored
```

## Qualification Verdict

- **`QUALIFIED_FOR_FORWARD_EVAL`**: Passes minimum trade count, net expectancy > 0, `DSR >= min_dsr`, max drawdown within cap, and remains net-positive at `1.5x` transaction costs.
- **`REJECTED`**: Fails any prespecified gate. Log the failure in the experiment trial log; do not tune the final holdout into a training set.
