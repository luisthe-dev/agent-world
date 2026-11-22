---
name: exness-research
description: Prepare Exness Terminal or Exness Trade CFD research, account-aware risk calculations, Python market-data workflows, and trade journals using official Exness API documentation. Use for Exness-specific analysis and data integration; broker mutations require user authorization and a verified execution adapter.
---

# Exness Research and Python Data Workflows

## Establish the account and product

Use the user's chosen Exness Terminal/Trade workflow. Verify account eligibility, entity/region, currency, demo/live status, available instruments, and permissions before relying on the API. Confirm symbol suffixes and whether the product is a CFD; distinguish its prices, costs, and exposure from ownership of an underlying stock, metal, or crypto asset.

Start with the [official API overview](https://www.exness-api.com/trading/get-started) and [Exness access requirements](https://get.exness.help/hc/en-us/articles/27866287512476-Exness-API). Check current limitations at use time. As checked on 2026-11-20, native API trading and market data exclude stocks and indices. Prepare Terminal-based plans and clearly sourced research inputs for those products. A position appearing in history does not prove API support for opening or pricing that instrument.

When access is unavailable, work from authorized exports or supplied records and identify what remains unverified. Do not infer current broker prices from an external stock exchange or crypto venue. For supported products, use the account's actual instrument catalogue and conditions.

## Python account access and authorized execution

Use the [official Python read-only example](https://www.exness-api.com/trading/guides/code-examples) for signing and discovery. Confirm API eligibility and prefer Trading read access for analytics. When the user explicitly authorizes Full Trading for a demo integration, bind the credential to the verified demo account and preserve the adapter's actual operation boundaries. Load secrets locally through the project's secret mechanism; never request private keys in chat or expose signed headers in logs.

Prefer an existing verified native API script/MCP adapter over repeated browser navigation for authorized reads. Check its actual tool catalogue, account scope, credential permissions, and authenticated test evidence. Connection pooling and host caching reduce repeated setup work; measure comparable requests before claiming a latency improvement. An alternate transport does not bypass a rejected action or change required execution handoffs.

Resolve the account Access Point through the official Gateway discovery procedure before account-scoped REST or streaming work. Follow current request-signing documentation exactly. Inspect existing Python dependencies and isolate additions; keep Exness-specific code behind an adapter. A third-party SDK is a separately reviewed dependency, not an official requirement.

Read the [runtime semantics](https://www.exness-api.com/trading/guides/runtime-semantics) for the relevant operation:

- Current exposure comes from snapshots; history supplies historical orders/deals.
- An acknowledgement is not a fill. Reconcile final events or operation status; an unknown mutation is not safely repeatable under a new identity.
- Reconnect by resubscribing and rebuilding state from a snapshot; streams provide no durable replay.
- Parse broker decimal strings exactly; convert to internal integer subunits only with explicit currency precision and rounding rules. Preserve the broker's decimal wire format in its adapter.
- Follow documented cursor and candle-range semantics. Retrieve configured rate limits and track local request counts; configuration is not remaining quota.

## Broker-aware research and sizing

Read the current [formulas and calculations](https://www.exness-api.com/trading/guides/formulas-calculations) and relevant account instrument conditions. Establish lot size, contract size, volume step/minimum/maximum, price precision, P&L conversion, margin/HMR, allowed order conditions, spread, commission, swaps, trading hours, and maintenance breaks. Mark unavailable values rather than substituting universal pip values or leverage assumptions.

Size from accepted monetary risk, instrument-specific stop-loss P&L, costs, and existing exposure. Round volume down to a valid increment and validate capital, margin, session-loss, and portfolio constraints. Treat leverage and margin as constraints; neither establishes an acceptable risk budget. Stops remain subject to gaps and execution conditions.

For forex, model base/quote/account currencies and rollover. For metals, establish the exact metal/currency contract. For stock CFDs, model the broker's sessions and corporate-action adjustments. For crypto CFDs, use broker-specific hours, breaks, and carrying costs; external spot or perpetual data is a labeled research proxy, not the broker's executable market.

## Evidence and output

Deliver a timestamped account/product assumption record, data-quality and freshness notes, a conditional trade card or reproducible Python research artifact, and calculations that include costs. Separate hypothetical, historical, demo, and live evidence. Account for common currency exposure and correlated scenarios across forex, metals, stocks, and crypto.

Keep research, paper/demo evaluation, and broker execution distinct. This skill authorizes no order submission, modification, cancellation, leverage change, transfer, or withdrawal. A direct user prompt or applicable prior approval authorizes its scoped execution actions; do not ask again for the same authorization. Relevant account reads may proceed for the user’s task. Use a verified adapter and current account state, reconcile uncertain outcomes, and distinguish supervised demo experiments from autonomous strategy readiness. The host project’s account-access/execution reference defines its continuing scope; this skill alone creates none.

Verify data lineage, time boundaries, bid/ask assumptions, lot sizing, fees, and reconciliation before reporting findings. If connectivity, permissions, or execution checks were not exercised, report that limitation. Official documentation is the current interface authority; a completed research artifact alone does not certify live readiness or a performance ranking.
