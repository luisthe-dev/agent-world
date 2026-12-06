---
name: position-sizing-and-risk-engine
description: Compute exact decimal CFD position sizes, margin requirements, currency-factor correlation heat, volatility-targeted or uncertainty-capped Kelly sizing, and drawdown throttles for Exness FX, metals, crypto, and index CFDs. Use before producing any actionable trade card or sizing change.
---

# Position Sizing and Risk Engine

Use this skill whenever calculating trade quantity, checking margin/stop-out capacity, auditing correlated exposure, or applying drawdown throttling. Never rely on mental arithmetic for lot sizing, currency conversion, or aggregate heat.

## Binding Risk Contract

1. **Exact decimal math:** Compute prices, contract multipliers, pip values, FX conversions, commissions, spread, slippage, and lot quantities with `Decimal`. Always round lot sizes **down** to the instrument's valid volume step (e.g., `0.01` lots on Exness Standard/Raw/Zero).
2. **1R is planned risk, not maximum loss:** Include stop distance, round-trip commission, estimated spread, and slippage inside `L(q) <= B`. Separately stress gap risk (e.g., `1.5x` and `2.0x` stop distance) and stop-out margin.
3. **Currency-factor correlation caps:** FX and metals CFDs share hidden base/quote drivers. Going long `EURUSD`, long `GBPUSD`, and long `XAUUSD` simultaneously concentrates short-USD risk. Track net directional risk per underlying factor (`USD`, `EUR`, `GBP`, `JPY`, `XAU`, `BTC`, `US_EQUITY`) and enforce a cap (default `<= 2x` single-trade risk per factor unless explicitly overridden by the user's policy).
4. **Exness CFD specifics:**
   - Verify contract size from the live Exness instrument catalogue (standard FX is `100,000` base units; `XAUUSD` is typically `100` oz; crypto and index CFDs vary by symbol suffix).
   - Account for Exness dynamic leverage tiers around high-impact news and weekend close, where margin requirements can jump sharply.
   - Check swap/overnight financing when a position may cross rollover (especially triple-swap Wednesdays).
5. **Drawdown throttling:** Reduce per-trade risk budget deterministically as realized + unrealized session or rolling drawdown deepens, and halt new entries when the daily or max drawdown cap is reached.

## Sizing Modes

| Mode | When to use | Guardrail |
| :--- | :--- | :--- |
| **Fixed-fractional R** | Default intraday discretionary or systematic setups | Risk `r%` of current equity (after subtracting open risk and daily loss used). |
| **Volatility-targeted** | Multi-asset or regime-switching strategies (Quant Trader) | Scale stop distance and/or notional to realized ATR or EWMA volatility; still hard-cap by monetary `B`. |
| **Uncertainty-capped Fractional Kelly** | Only when a strategy has qualified out-of-sample win rate and payoff ratio | Use at most `0.25x` Kelly (never full Kelly), discount edge for estimation error, and hard-cap by the user's per-trade risk limit. |

## Deterministic Helper Script

Run `scripts/size_trade.py` from this skill folder (Python standard library only, exact `Decimal` arithmetic):

```bash
python3 agents-skills/skills/position-sizing-and-risk-engine/scripts/size_trade.py \
  --symbol XAUUSD \
  --direction long \
  --equity 10000 \
  --risk-pct 0.5 \
  --entry 2650.00 \
  --stop 2642.00 \
  --contract-size 100 \
  --lot-step 0.01 \
  --min-lot 0.01 \
  --max-lot 100 \
  --leverage 200 \
  --spread-price 0.25 \
  --slippage-price 0.20 \
  --commission-per-lot 7.00 \
  --quote-to-acct 1.0 \
  --existing-risk 25 \
  --daily-loss-used 0 \
  --daily-loss-cap 200 \
  --factor-risk USD:-25 \
  --factor-cap 100
```

### Optional flags
- `--drawdown-pct`: Current rolling drawdown percentage (applies tiered throttling: `>= 3%` -> `0.75x`, `>= 5%` -> `0.50x`, `>= 8%` -> `0.25x`, `>= 10%` -> `0.0x` halt, or override with `--throttle`).
- `--win-rate` and `--payoff-ratio` with `--kelly-fraction 0.25`: Computes uncertainty-capped Kelly risk % and takes `min(risk_pct, kelly_capped_pct)`.
- `--json`: Emit machine-readable JSON for trade cards and automated checks.

## Verification & Stand-Aside Conditions

Stand aside (`lots = 0` or `status = REJECTED`) if:
- Computed size falls below `min_lot` after costs and conservative rounding.
- Remaining daily loss budget, aggregate exposure cap, or currency-factor cap is exceeded.
- Required margin exceeds permitted free-margin utilization (default `<= 30%` of equity for intraday resilience against dynamic leverage shifts).
- Stop distance is smaller than `2x` current spread + expected slippage (cost-dominated trade).
