---
name: intraday-setup-playbooks
description: Qualify falsifiable intraday trading setups (session breakout, liquidity sweep, trend pullback, volatility expansion, news fade) against observed market-environment regimes, spread-to-ATR cost ratios, quote freshness, and macro event blackouts for Exness CFDs.
---

# Intraday Setup Playbooks

Use this skill to translate verified `market-environment-analysis` context and `economic-calendar-fetcher` windows into falsifiable, regime-qualified trade cards—or an explicit **STAND ASIDE** verdict.

## Playbook-to-Regime Compatibility Matrix

| Playbook | Compatible Regimes | Incompatible / Auto-Skip Regimes | Core Trigger & Invalidation |
| :--- | :--- | :--- | :--- |
| `session-breakout` | `trend`, `transition` | `spike`, `unknown` | Break & close beyond frozen Asia/London range with spread/ATR within cap; invalidate on reclaim inside range. |
| `trend-pullback` | `trend` | `range`, `spike`, `unknown` | Pullback into verified higher-timeframe structure/value zone; invalidate beyond swing pivot. |
| `liquidity-sweep` | `range`, `transition` | `spike`, `unknown` | Sweep of prior session high/low followed by confirmed close back inside range; invalidate beyond sweep extreme. |
| `volatility-expansion` | `trend`, `transition` | `range`, `unknown` | Compression breakout after contracted ATR; invalidate on failed expansion inside compression box. |
| `news-fade` | `spike` | `range`, `trend`, `unknown` | Only **after** post-release spread normalizes and initial spike stalls with verified secondary confirmation; never fade before blackout clears. |

## Universal Pre-Flight Gates (All Playbooks)

1. **Regime alignment:** The observed regime from `market-environment-analysis` must match the playbook's compatible set.
2. **Quote freshness:** Observation age must be `<= max_quote_age_sec` for the chosen horizon (default `60s` for intraday execution readiness).
3. **Spread-to-ATR friction check:** Current broker spread must be `<= 0.15 * ATR` (configurable); wide Exness spreads around rollover or macro releases disqualify tight intraday setups.
4. **Macro event blackout:** No new non-`news-fade` entries within `--blackout-min` minutes (default `15`) of a high-impact scheduled release affecting the instrument's base/quote currency.
5. **Minimum Reward-to-Risk:** Planned net R:R (after spread) must meet the playbook floor (default `>= 1.5`).

## Deterministic Helper Script

Run `scripts/qualify_setup.py` (Python standard library only) to gate a candidate setup before sizing with `position-sizing-and-risk-engine`:

```bash
python3 agents-skills/skills/intraday-setup-playbooks/scripts/qualify_setup.py \
  --symbol XAUUSD \
  --playbook trend-pullback \
  --direction long \
  --regime trend \
  --entry 2650.00 \
  --stop 2642.00 \
  --target 2666.00 \
  --spread 0.25 \
  --atr 6.50 \
  --quote-age-sec 12 \
  --minutes-to-high-impact 45 \
  --json
```

## Integration with Quant & Risk

- If a Quant Trader meta-labeling or Markov regime model is active for the instrument, pass `--model-prob` and `--min-model-prob` to enforce the model's abstention threshold.
- Passing `qualify_setup.py` qualifies the **setup structure** only; run `position-sizing-and-risk-engine` next for exact lot size, margin, and factor-heat approval.
