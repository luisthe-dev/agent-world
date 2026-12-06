# Trading Handoff Templates

Reusable templates for deterministic handoffs across the [Day Trader](../../agents/day_trader_agent_md.md), [Quant Trader](../../agents/quant_trader_agent_md.md), and [Data Specialist](../../agents/data_specialist_agent_md.md). Fill only the sections relevant to the active task; never invent missing timestamps, quotes, or broker IDs.

---

## 1. Session Brief (`Day Trader`)

```markdown
# Session Brief — YYYY-MM-DD (<Session: Asia/London/NY>)
- **Mode:** Research-only | Demo Authorized | Live Authorized
- **Broker / Account:** Exness (<Account Type>, <Demo/Live>, <Currency>, Equity: <Amount>)
- **Risk Limits:** Per-trade: <X%> | Daily Loss Cap: <Amt> | Max Factor Heat: <Amt> | Drawdown Throttle: <1.0x>
- **Macro Calendar (UTC):**
  - <HH:MM> — <Event> (<Currency>, Impact: High/Med, Blackout: +/-15m)
- **Watchlist & Observed Regimes:**
  | Symbol | Regime | Spread / ATR | Quote Time (UTC) | Permitted Playbooks | Notes |
  |---|---|---|---|---|---|
  | XAUUSD | trend | 0.25 / 6.50 | HH:MM:SS | trend-pullback, session-breakout | |
- **Stand-Aside Triggers:** <Stale feed, spread > 0.15 ATR, daily cap hit, unresolved order>
```

---

## 2. Trade Card (`Day Trader` + `position-sizing-and-risk-engine`)

```markdown
# Trade Card — <SYMBOL> <LONG/SHORT> (<Playbook>)
- **Timestamp (UTC):** <YYYY-MM-DD HH:MM:SS> | **Quote Age:** <Xs> | **Source:** <Exness API / Terminal>
- **Regime & Thesis:** <Observed regime, structural trigger, catalyst>
- **Levels:** Entry: `<price>` | Stop: `<price>` | Target: `<price>` | Expiry: `<UTC time>`
- **Qualification (`qualify_setup.py`):** Verdict=`<QUALIFIED_FOR_SIZING>`, Net R:R=`<X.XX>`, Spread/ATR=`<0.XX>`
- **Sizing (`size_trade.py`):**
  - Lots: `<0.XX>` | Planned Risk (1R): `<Amt>` | Budget: `<Amt>`
  - Gap Stress: 1.5x=`<Amt>`, 2.0x=`<Amt>` | Margin: `<Amt>` (`<X%>`)
  - Post-Trade Factor Exposure: `<USD: -XX, XAU: +XX>`
- **Execution & Protection:** Order Type=`<Limit/Market/Stop>`, SL/TP attached at broker, Next Owner=`<Day Trader>`
```

---

## 3. Quant Experiment Spec & Trial Log (`Quant Trader` + `Data Specialist`)

```markdown
# Experiment Spec — <EXP-ID>: <Strategy Name> (v<X.Y>)
- **Hypothesis:** <Falsifiable economic/statistical hypothesis>
- **Baseline:** <Unconditional or non-regime benchmark>
- **Instrument & Cost Model:** <Exness symbols, spread, commission, slippage, swap>
- **Data & Split Contract:** <Date range, bar resolution, purge/embargo bars, walk-forward folds>
- **Prespecified Acceptance Gates:** Min trades >= `<N>`, Net Mean R > `0`, DSR >= `0.95`, Max DD <= `<X>R`, 1.5x Cost Mean R > `0`
- **Trial Log (`N_trials`):**
  | Trial | Variant Description | OOS Mean R | Max DD (R) | DSR | Status |
  |---|---|---|---|---|---|
  | 1 | Baseline | | | | |
```

---

## 4. Model Card (`Quant Trader`)

```markdown
# Model Card — <Model Name> (v<X.Y>)
- **Model Family:** <Observed Markov / HMM / Meta-Labeler / Other>
- **Probability Semantics:** <Predicted / Filtered (point-in-time only; never smoothed)>
- **Features & Training Window:** <Exact point-in-time feature list and refit cadence>
- **Validation Summary:** <OOS Brier/LogLoss, Net Mean R, DSR, Sensitivity>
- **Abstention & Drift Triggers:** <Min prob threshold, CUSUM/Page-Hinkley halt rules, rollback version>
- **Known Limitations:** <Regimes with thin support, proxy feeds, cost sensitivity>
```

---

## 5. Paper-to-Live Promotion Checklist (`Quant Trader` + `Day Trader`)

- [ ] Strategy version frozen and tagged with reproducible code & data provenance.
- [ ] Passed `validate_backtest.py` gates (`DSR`, cost stress `1.5x`, drawdown cap, trial count recorded).
- [ ] Completed prespecified demo/paper forward evaluation window with zero unresolved broker discrepancies.
- [ ] `audit_journal.py` confirms realized slippage and rule adherence within bounds.
- [ ] `check_drift.py` baseline parameters (`mean_r`, `std_r`, `slippage_bps`) configured and tested.
- [ ] Single execution owner named; explicit user authorization verified for target account/environment.

---

## 6. Post-Session Audit (`Day Trader` + `trade-journal-and-execution-audit`)

```markdown
# Post-Session Audit — YYYY-MM-DD
- **Scope:** <Demo/Live> | **Trades:** `<N>` | **Net P&L:** `<Amt>` | **Total R:** `<X.XX>R`
- **Broker Reconciliation:** Journal=`<Amt>` vs. Broker=`<Amt>` | Diff=`<0.00>` (`RECONCILED / MISMATCH`)
- **Execution Quality:** Avg Slippage=`<X.X> bps` | Cost % of Risk=`<X.X%>` | Avg Giveback=`<X.XX>R`
- **Rule Adherence & Warnings:** `<X%>` | Flags: `<None / Post-loss spike / Drift warning>`
- **Actionable Next Step:** <Keep frozen / Route versioned hypothesis change to Quant Trader / Stand down>
```
