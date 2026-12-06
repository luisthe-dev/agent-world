---
name: trade-journal-and-execution-audit
description: Audit Exness and multi-asset trade journals for realized slippage, R-multiple expectancy, MAE/MFE efficiency, setup/regime/session attribution, rule adherence, tilt detection, and broker-statement reconciliation. Use at session close or weekly review.
---

# Trade Journal and Execution Audit

Use this skill after session close, at the end of a paper/demo forward evaluation window, or during weekly performance reviews. Separate **process quality** (rule adherence, execution cost control) from **short-term outcome variance**.

## Required Journal Schema (JSONL or CSV)

Each closed trade record should include:
- `trade_id`, `symbol`, `direction` (`long`/`short`), `session` (`asia`/`london`/`new_york`/`overlap`), `setup`, `regime`
- `entry_time`, `exit_time` (ISO-8601 UTC)
- `planned_entry`, `filled_entry`, `planned_stop`, `filled_exit`
- `risk_amount` (account currency), `net_pnl`, `cost` (commission + swap + spread estimate)
- `mae_r` (Maximum Adverse Excursion in R, optional), `mfe_r` (Maximum Favorable Excursion in R, optional)
- `rule_adherent` (`true`/`false`), `notes`

The adherence rate uses assessed records as its denominator and reports the assessed and unknown counts. Missing and unrecognized values are unknown. With no assessed records, the rate is null.

## What This Audit Checks

1. **Execution quality:** Computes signed entry slippage (`(filled_entry - planned_entry)` for longs; inverted for shorts) in price units and bps, plus cost-as-%-of-risk. Flags systematic slippage drag.
2. **MAE / MFE efficiency:** Measures average MFE/MAE edge ratio and profit giveback (`MFE_R - realized_R`) to detect stops set too tight or take-profits left unharvested.
3. **Attribution:** Slices expectancy (`mean_r`), win rate, and count by `setup`, `regime`, `symbol`, and `session` so underperforming slices are isolated instead of masked by portfolio totals.
4. **Behavioral / tilt flags:** Detects risk-sizing spikes immediately following losses (`risk_amount > 1.25x` median after a losing trade), low rule-adherence rate (`< 90%`), and rapid revenge-reentry clusters.
5. **Broker reconciliation:** Optional `--broker-net-pnl` flag checks whether journaled `sum(net_pnl)` reconciles to the Exness account statement within a strict tolerance (`0.05` account currency).

## Deterministic Helper Script

Run `scripts/audit_journal.py` (Python standard library only):

```bash
python3 agents-skills/skills/trade-journal-and-execution-audit/scripts/audit_journal.py \
  --input journal.jsonl \
  --broker-net-pnl 412.50 \
  --json
```

## Review Output Rules

- Never blend hypothetical, backtested, paper/demo, and live trades in the same audit file.
- Record any reconciliation mismatch as an unresolved discrepancy before drawing strategy conclusions.
- Turn findings into versioned hypothesis changes (routed to the Quant Trader when modifying systematic rules), never ad-hoc mid-session rule edits.
