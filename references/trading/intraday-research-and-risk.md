# Intraday Research and Risk Reference

Load this reference for session preparation, actionable trade planning, execution review, or trading-research handoff.

## Session intake and evidence

Record market, venue, symbols/contracts, jurisdiction, broker/account type, settlement/account restrictions, permitted leverage and shorting, base currency, trading capital, experience, existing positions/orders, session timezone, and closing cutoff. Obtain accepted per-trade, daily-loss, drawdown, aggregate exposure, and correlated-risk limits; identify whether limits include realized losses, unrealized losses, and costs.

Read exchange calendars and contract specifications, broker account/order documentation, issuer announcements, and relevant regulator guidance as needed. Distinguish publication time, event time, quote time, retrieval time, and timezone. Record whether prices are bid/ask, last trade, midpoint, or bar close and whether the feed is delayed. Assess freshness against the strategy horizon and liquidity. If adequate current evidence is unavailable, produce a research-only plan with execution prerequisites.

Use instrument-specific analysis: market structure and trend, volatility, spread/depth, volume, catalysts, halts, funding/borrow, expiry, and scheduled events where relevant. State which observations support a setup and which would invalidate it.

## Position sizing and exposure

For a linear instrument, let B be the accepted monetary risk budget after existing exposure and daily constraints. Let L(q) include stop distance times quantity and contract multiplier, adverse currency conversion, entry/exit fees, and estimated slippage for quantity q. Choose the largest permitted quantity increment satisfying L(q) <= B, available capital/margin, liquidity, and aggregate limits. Include fixed fees and quantity-dependent costs explicitly. Show input values, units, rounding, and the resulting risk.

Use exact decimal arithmetic or scaled integer ticks for prices, multipliers, FX conversion, fees, and quantities; round conservatively to venue precision. Apply the shared integer-subunit contract to persisted monetary balances and financial API amounts.

Use instrument-specific valuation for nonlinear or inverse contracts. A stop price is a planning assumption, not a guaranteed fill: separately describe gap, halt, liquidity, assignment/liquidation, and margin scenarios as applicable. Reject a size that violates any binding constraint. Recheck open orders and correlated exposures before adding risk.

### Currency-factor correlation & drawdown throttling

Before sizing a new Exness FX, metals, or crypto CFD trade, decompose open and proposed positions into net directional risk per underlying factor (`USD`, `EUR`, `GBP`, `JPY`, `XAU`, `BTC`, `US_EQUITY`). Do not allow correlated instruments (e.g., long `EURUSD` + long `GBPUSD` + long `XAUUSD`) to silently stack short-`USD` exposure above the accepted factor cap (default `<= 2x` single-trade risk per factor unless explicitly overridden). Apply deterministic drawdown throttling as session or rolling drawdown deepens, and compute final lot sizes, margin utilization, and gap stress with [position-sizing-and-risk-engine](../../agents-skills/skills/position-sizing-and-risk-engine/SKILL.md). Use [intraday-setup-playbooks](../../agents-skills/skills/intraday-setup-playbooks/SKILL.md) to gate setup geometry, spread/ATR friction, and event blackouts before sizing, and [templates/trading/README.md](../../templates/trading/README.md) for structured briefs, trade cards, and session audits.

## Trade card

| Field | Required content |
|---|---|
| Context | Operating mode, instrument/venue, session, account constraints, data source and timestamp |
| Thesis | Observable setup, catalyst, assumptions, and invalidation |
| Entry | Direction, trigger, proposed order type, price condition, and expiry |
| Risk | Stop/exit condition, quantity derivation, fees/slippage, aggregate exposure, adverse scenarios |
| Management | Profit-taking rationale, time exit, permitted adjustments, and session cutoff |
| Stand aside | Stale data, excessive spread, absent trigger, breached limits, or unresolved order state |
| Evidence | Source links, research version, calculations, and remaining prerequisites |

## Research collaboration

For systematic strategy design, Markov assumptions or regime-based setups, involve the [Quant Trader](../../agents/quant_trader_agent_md.md) and apply the [Markov model contract](markov-models-and-quant-validation.md). Require point-in-time state estimates, transition support and uncertainty, out-of-sample calibration and net economic evidence. State probabilities inform a conditional setup only through a qualified action/risk rule.

Send the [Data Specialist](../../agents/data_specialist_agent_md.md) the hypothesis, point-in-time universe, bar/tick resolution, session/calendar, signal availability time, entry/exit mechanics, costs, constraints, and intended acceptance metrics. Request chronological out-of-sample evidence, sensitivity checks, sample counts, net expectancy, drawdown, turnover, and execution assumptions. Compare results across relevant regimes and report uncertainty. Paper execution provides additional evidence about operational behavior; report it separately from historical and live results.

## Authorized execution and review

Follow [account access and execution](account-access-and-execution.md): relevant reads and actions explicitly prompted or covered by continuing approval may proceed without repeated confirmation. Authorization remains separate from implemented capability and current readiness.

Verify authorization, account, symbol/contract, side, quantity, order type, prices, time-in-force, session, existing orders, current quote, and remaining risk budget. Use broker-supported identifiers for reconciliation and safe retries. Resolve unknown submissions through broker order/fill records before submitting another order. Treat partial fills and protective exits explicitly, including what happens if an exit is rejected or the connection fails. Implement persistent risk checks and a stop mechanism before unattended automation within an explicitly authorized scope.

Journal planned versus actual entry/exit, quantity, timestamps, costs, realized and unrealized P&L, risk units, maximum adverse/favorable excursion when measurable, and rule adherence. Reconcile totals to broker evidence. Review process quality separately from the outcome of a single trade.

## Official starting sources

- [Investor.gov: day-trading risks](https://www.investor.gov/additional-resources/spotlight/formerdirectorlorischock-directors-take/thinking-day-trading-know-risks) — general risk context; consult the relevant local regulator, venue, and broker for the actual account.
- [FINRA rules and guidance](https://www.finra.org/rules-guidance) — verify applicable current rules and effective dates for relevant US securities accounts at task time.

These are discovery starting points; each session must establish its own current market and account evidence.
