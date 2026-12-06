# Quantitative Features, Labeling, and Meta-Labeling

Load this reference for systematic feature engineering, supervised or statistical trading models, meta-labeling filters on discretionary/playbook setups, and multi-horizon signal blending. The [Quant Trader](../../agents/quant_trader_agent_md.md) owns model specification and qualification; the [Data Specialist](../../agents/data_specialist_agent_md.md) owns point-in-time feature pipelines; the [Day Trader](../../agents/day_trader_agent_md.md) owns primary setup hypotheses and execution risk.

## 1. Point-in-time feature discipline

- **Volatility normalization:** Express returns, distances from session highs/lows, and spread/range features in units of trailing realized volatility (e.g., EWMA volatility or ATR computed strictly through `t-1`) so features stay comparable across regimes and Exness CFD instruments.
- **Stationarity vs. memory:** Raw prices are non-stationary; simple first differences erase level memory. When level memory is hypothesized to matter, evaluate log-return ratios, z-scored spreads, or fractional differentiation fitted strictly on training windows and test whether it beats a simpler return baseline out of sample.
- **Exness CFD microstructure caveat:** Broker tick volume measures quote-update activity, not centralized exchange volume or order-book depth. Label any external futures/spot volume or order-flow feed as a proxy and synchronize timestamps before joining.

## 2. Triple-barrier labeling

Fixed-horizon return labels ignore path-dependent stops and targets. For intraday and swing strategies, prefer **triple-barrier labeling**:
- **Upper barrier (`+pt * vol_t`):** Profit-taking target in trailing volatility units.
- **Lower barrier (`-sl * vol_t`):** Stop-loss invalidation in trailing volatility units.
- **Vertical barrier (`t + h`):** Time expiry (or session cutoff before rollover/weekend close).

Label each observation by the **first barrier touched** (assuming worst-case stop-first if upper and lower barriers are both crossed inside the same bar). Record exact label span `[t_entry, t_exit]` so overlapping observations are purged and embargoed during walk-forward validation.

## 3. Meta-labeling (Day Trader + Quant Trader bridge)

Meta-labeling separates **side/direction** (primary model or Day Trader playbook) from **bet sizing / trade filtering** (secondary quant model):
1. The primary rule (e.g., an `intraday-setup-playbooks` trigger) proposes side (`+1` or `-1`) and entry/stop/target geometry.
2. The secondary meta-model estimates `p_win = Pr(net_outcome > 0 | features_t, regime_t, spread_t)` using only point-in-time features available at trigger time.
3. Map calibrated `p_win` to an action:
   - Below abstention threshold (`p_win < p_min`): **veto / stand aside**.
   - Above threshold: scale size smoothly within the user's accepted risk cap (e.g., `0.5x` to `1.0x` base risk), never exceeding `position-sizing-and-risk-engine` limits.

Evaluate meta-models with **proper scoring rules** (Brier score, log loss), calibration reliability curves, and **net economic lift** over taking all unfiltered primary setups after Exness spread, commission, and slippage.

## 4. Multi-horizon signal blending

When combining signals across timeframes (e.g., H4 regime filter + M15 entry trigger + macro blackout):
- Align every higher-timeframe feature to its **bar close / availability timestamp**, never its bar open timestamp.
- Combine signals with prespecified, low-degree-of-freedom weights (or regularized out-of-sample stacking) rather than ad-hoc nested thresholds.
- Report marginal contribution of each signal layer so complexity that fails to improve net out-of-sample expectancy or drawdown is pruned.

## 5. Qualification checklist

Before promoting any feature set or meta-model to paper/demo forward evaluation, verify:
- All scalers, volatility estimators, and thresholds are fitted inside each training fold.
- Purged and embargoed walk-forward splits respect the maximum triple-barrier holding period.
- Trial count (`N_trials`) is logged and evaluated with [backtesting-and-walkforward](../../agents-skills/skills/backtesting-and-walkforward/SKILL.md).
- Probability calibration and feature drift thresholds are handed off to [live-monitoring-and-drift-guard](../../agents-skills/skills/live-monitoring-and-drift-guard/SKILL.md).
