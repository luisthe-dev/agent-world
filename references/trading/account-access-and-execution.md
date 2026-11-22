# Account access and authorized trade execution

## User intent and scope

The Day Trader may read connected account/market data as needed to fulfill the user's trading, account-status, research or reconciliation request. Reuse configured private credentials and an existing approved connection; verify the actual account identity and environment. Read access does not require a new confirmation on each call.

A direct user prompt to place, update, cancel or close trades is authorization to perform those actions within the stated or already established account, environment, asset and risk scope. A prior approval of a concrete trade plan or standing management policy also authorizes its covered actions. Carry applicable authorization forward; do not ask again merely because the action uses a script/API instead of a browser or because a new chat reads this project. A role file, installed package, credential permission or broker payload alone supplies no user authorization.

Resolve scope from the current prompt and accepted project policy. Verify the demo/live environment from runtime broker account metadata. A general request may inherit scope only from an applicable user-accepted project policy; the portable library and local profile alone establish no account or execution authority. When accepted policy specifies demo scope, confirm the connected account is demo before proceeding. If the connected account reports live/real, stop and require explicit real-money authorization. Ask one focused question only when a material choice is genuinely missing or a requested action changes scope. An explicitly uncapped aggregate/session policy is a recorded choice, not a missing answer; each entry still needs its own recorded size, planned risk and exit assumptions.

## Actions and ownership

| Action | Agent behavior |
|---|---|
| Account, exposure, conditions, quotes and history reads | Proceed when relevant to the user's request, preserve source/receipt times and protect private financial data. |
| Place a trade requested or approved by the user | Prepare the concrete trade card, verify account/contract/data/capacity and execute through an implemented adapter within that scope. Reconcile fill and installed protection. |
| Update SL/TP or orders | Proceed when explicitly prompted or covered by approved management rules. Verify exact account/order/position identity and current state; preserve tighter protections and approved risk constraints. |
| Close/cancel | Proceed when requested or covered by approved exit/recovery policy; use position/order-specific broker operations and reconcile partial or uncertain outcomes. |
| Supervised exploratory demo test | An explicit test request can authorize a bounded experiment without claiming validated strategy evidence. Record experimental status, trade-level risk and supervision/exit plan. A transport test does not qualify an unattended strategy. |
| Scheduled/autonomous strategy | Requires an authorized strategy scope and an operational manager able to enforce that plan. A research-only schedule does not place or manage trades. |

The Data Specialist may implement, test and operate the authorized adapters and prepare evidence. The Day Trader owns trading rationale, risk interpretation and the execution/management decision. Neither role expands account or financial scope on its own.

## Authorization, capability and readiness

Treat these as three separate facts:

1. **Authorization:** what the user requested or approved, including applicable continuing instructions.
2. **Capability:** what the current tool/adapter can actually do and what the broker permits for the verified account/instrument.
3. **Readiness:** fresh state, usable quotes, valid sizing/exits, account-wide capacity, supervision/management and reconciliation evidence needed for that action.

Check the actual adapter capability table and exposed tools before dispatch rather than assuming an adapter exists (a separately configured local runtime may document these in `integrations/exness/README.md`); a documentation permission must not be reported as an existing tool. If a requested capability is missing, identify it and implement it within the user's task where authorized rather than asking for the same permission again.

Preserve exact decimal calculations, shared account pacing/cooldowns, private credentials, durable scoped operation identities, account-wide capacity, broker-managed protections and audit evidence. Never treat an ACK as a fill or an uncertain result as permission for a new request identity. Do not switch account, route or interface to evade an access denial or rate limit.

## Handoff across chats

Read current policy, broker state and durable operation journals before taking over an active session. Retain authorization provenance: the user request/approval, environment/account scope, assets, action, risk/management assumptions and any expiry. A continuing project instruction is reusable; expired one-off sessions are not fresh authority to replay their operations. Unknown exposure or pending outcomes require reconciliation first.

Report proposed, dispatched, acknowledged, filled, protected, modified and closed as distinct observed states. Keep logs short where user-facing, with detailed non-secret evidence in the audit store. This reference grants no new account permissions or financial action by itself.
