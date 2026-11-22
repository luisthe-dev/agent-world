---
name: market-environment-analysis
description: Build timestamped market context for a selected watchlist by assessing trend, range, volatility, sessions, costs and cross-asset evidence. Use for regime tracking and session research, not standalone entry signals or real-time quote execution.
---

# Watchlist Market Context and Regime Tracking

Establish the active products, venue/broker, timezone and holding horizon. Keep collection relevant to the watchlist and a justified context set. Record product type: an index, spot asset, futures contract and broker CFD have different prices, sessions and costs.

## Observe the regime

Use completed context and confirmation bars appropriate to the user's strategy. Record source, event/availability time, timeframe and whether a bar is complete. Define/freeze range boundaries and pivots from information available at that time; a swing needing later candles becomes usable only after confirmation.

Classify the observed state as range, directional trend/breakout, exceptional spike, transition or unknown. State the measurements and uncertainty behind that label. Keep the label's observation window explicit. A regime label is not proof of positive strategy expectancy.

Compare current spread and volatility with the same asset's relevant session baseline. Use broker-specific contract, margin and market status for execution context. A change in volatility can route research to a spike strategy while stale quotes, unusable costs or uncertain account state still block execution.

## Cross-asset context

Select only justified inputs such as currency strength, relevant yields, equities or commodity context. Synchronize observation windows and distinguish fresh, delayed, closed-market and unavailable data. A stale context input must not acquire freshness from retrieval time.

Describe risk-on/risk-off as a source-supported, horizon-specific interpretation, with conflicting evidence where present. Do not apply stock-option volatility thresholds universally to FX, metals or crypto. Avoid fixed unemployment/inflation thresholds and mechanical macro-to-price mappings; interpret units, baselines, surprises and current policy context.

Use traded volume only when its source and contract support that meaning. Broker tick count is quote activity, not centralized traded volume, order-book depth or a basis for true exchange VWAP. External quotes/depth remain labeled proxies.

## Driver dependency check

When a project supplies a sector dependency map, select the target's direct drivers before acquisition. Expand to another sector only for a named material event and a stated transmission channel. Keep context instruments separate from the traded watchlist and avoid recursive all-sector collection.

Record the driver instrument/event, target, mechanism, horizon, source and observation/availability times. For rate-sensitive assets distinguish bond price, nominal yield and real yield, with tenor and currency. Daily economic/yield series are context rather than intraday quotes. Compare observed target reaction and conflicting drivers; report missing contemporaneous data explicitly. Correlation and source authority are not causal proof or an entry probability.

Deduplicate one event across affected targets; a headline, its syndications and several measurements of its reaction are not independent confirmations.

## Strategy handoff

Return an as-of context card: product/session, price-data provenance/freshness, regime evidence, support/resistance or relevant pivots, spread/volatility, relevant catalysts, conflicting/missing data and conditional strategy families. Keep research classification separate from an executable entry trigger.

One setup owns an asset at a time. Preserve the user's volume/exit policy and account-wide asset/position caps. A regime change does not silently reverse a position or widen its stop. For actual order handling, use the separately authorized broker adapter and reconciliation workflow.

Verify exchange calendars and optional calendar-library behavior before relying on them; session helpers are not installed by this skill. This skill neither connects a live market feed nor activates a strategy. See [provenance and adaptation notes](SOURCE.md).
