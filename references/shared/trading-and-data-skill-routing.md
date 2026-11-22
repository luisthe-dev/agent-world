# Trading and Data Skill Routing

Read the matching entry only when its task is active. This selection was reviewed on 2026-11-20 for forex, metals, stocks, and crypto, with Exness Terminal/Exness Trade as the primary broker platform. Other venues remain possible when the user requests them.

## Selected local skills

For authorized direct Exness account/market-data reads, prefer an available verified Python CLI or MCP adapter once its credential and authenticated-connectivity prerequisites are met. A separately configured local adapter may be documented in `integrations/exness/README.md`; broker runtime code and credentials are not bundled with this portable library. If absent, report the missing adapter and use authorized supplied data where useful. The broker connection is not established merely by loading the skill. Apply the [account access and execution contract](../trading/account-access-and-execution.md) across interfaces: relevant reads may proceed; direct prompts and applicable approvals authorize scoped place/update/cancel/close actions through implemented adapters.

For entries named below, resolve `~/.agents/skills/<name>/SKILL.md` directly. These source files were found locally; this is instruction-based loading, not a claim that every skill is registered in every runtime. If a path or supporting resource is missing, report it and continue independent work using the role contract and official sources. Do not scan the whole skill library.

| Task trigger | Skill | Owner | Required adaptation |
|---|---|---|---|
| Exness Terminal/Trade research, account-aware sizing, Python broker-data work | [exness-research](../../agents-skills/skills/exness-research/SKILL.md) | Both | Use native Exness account eligibility and current API capability checks; keep research and execution authorization distinct. |
| Technology-industry news or technology-stock catalyst research | `daily-news-report` with [tech-only sector scope](../trading/sector-news-routing.md) | Day Trader; Data Specialist owns source selection | Retain as on-demand tech-only reference. Choose technology/named-company sources before collection; apply market-news-analyst for verified trading relevance. |
| Upcoming macro calendars, release timing, revisions and event preparation | [economic-calendar-fetcher](../../agents-skills/skills/economic-calendar-fetcher/SKILL.md) | Day Trader with Data Specialist normalization | Locally adapted, pinned instruction-only skill. Verify issuer timezones, event versions and provider coverage; no live release adapter or scheduled job is installed. |
| News/catalyst verification, duplicate headlines and market reaction | [market-news-analyst](../../agents-skills/skills/market-news-analyst/SKILL.md) | Day Trader; Data Specialist owns provenance and time joins | Track first publication/receipt and material updates, distinguish attribution from evidence and sentiment from calibrated trading probabilities. |
| Session/watchlist context, trend/range/spike and cross-asset evidence | [market-environment-analysis](../../agents-skills/skills/market-environment-analysis/SKILL.md) | Day Trader; Data Specialist validates inputs | Keep collection relevant, synchronized and asset-specific. Web research and regime labels do not establish executable quote freshness or an entry edge. |
| Trading hypothesis, quantitative market analysis, risk-adjusted comparisons | `quant-analyst` | Day Trader with Data Specialist implementation | Use falsifiable rules and instrument-specific assumptions; its referenced implementation playbook is absent in the reviewed local copy. |
| Historical simulation, execution modeling, walk-forward evaluation | `backtesting-frameworks` | Data Specialist | Use point-in-time inputs, costs, chronological splits, and realistic fills. Its example engine needs explicit verification for short positions, reversals, partial fills, and the selected contract. |
| Position sizing, expectancy, portfolio stress, concentration | `risk-manager` | Day Trader | Define 1R as planned initial risk, not a guaranteed maximum loss. Model gaps and stop-out separately. Kelly sizing requires estimation-uncertainty treatment and accepted caps; the local implementation playbook is absent. |
| Python modules, typing, tooling, error handling | `python-pro` | Data Specialist | Follow the actual runtime/lockfiles, current official APIs, and meaningful tests. Evaluate its dated ecosystem claims and generic coverage targets against shared project policy. |
| Data contracts, schema validation, quality pipelines | `data-quality-frameworks` | Data Specialist | Use only the validation dependencies justified by the project. Reconcile bars/ticks, symbols, joins, timezones, and broker statements. |
| Econometrics, time-series diagnostics, regression and uncertainty | `statsmodels` | Data Specialist | Read only the needed section; check installed API behavior, time dependence, assumptions, and holdout evaluation. Examples are not evidence of trading predictability. |
| Large tabular/tick processing and lazy transforms | `polars` | Data Specialist | Select based on measured workload/memory needs; validate output equivalence and actual API behavior rather than using a fixed dataset-size rule. |
| Repeated work, growing data, I/O, or performance investigation | [performance-aware-coding](../../agents-skills/skills/performance-aware-coding/SKILL.md) | Data Specialist | Use the centrally routed cost check; substantiate material speed claims with comparable measurements. |

This is a task map, not a startup reading list. Shared policy and the agent's accepted scope govern skill use. Loading a skill does not authorize broker access, package installation, execution, or publication.

## Conditional provider and upstream candidates

- Local `alpha-vantage`: useful for supplementary historical/macro research after checking actual entitlement and freshness in the [official documentation](https://www.alphavantage.co/documentation/). The reviewed entrypoint contains inconsistent commodity labeling and request pacing guidance; use official definitions, bounded requests, timeouts, and safe retries. External quotes are research inputs, not Exness execution prices.
- [K-Dense statistical-analysis](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/statistical-analysis/SKILL.md): candidate for hypothesis tests, effect sizes, uncertainty, and test selection. The named local path was absent. Review bundled scripts/references and isolate compatible dependencies before adoption; account for time dependence in trading returns.
- [CCXT's Python skill](https://github.com/ccxt/ccxt/blob/master/.claude/skills/ccxt-python/SKILL.md): candidate for independent crypto-exchange research or a separately requested exchange integration. It does not provide Exness connectivity. Review its relevant sections, actual exchange support, credentials, and runtime behavior before use.
- [Alpaca backtesting](https://github.com/alpacahq/alpaca-skills/blob/main/skills/trading-api/backtest/SKILL.md) and [paper trading](https://github.com/alpacahq/alpaca-skills/blob/main/skills/trading-api/paper-trading/SKILL.md): optional workflows for supported Alpaca products when that venue is requested. Their CLI, account, data-feed, fee, and paper-account requirements are venue-specific.

Upstream candidates are references, not installed integrations. Review the exact source revision, license, linked resources, scripts, dependencies, and side effects before installing. The review of these candidates inspected entrypoints and selected sections, not every executable artifact.

## Research qualification gates

These gates strengthen the two roles' collaboration. Set strategy-specific acceptance criteria before evaluating results; record a failed gate as a finding rather than tuning until it passes.

| Gate | Evidence needed |
|---|---|
| Question and experiment | Versioned hypothesis, signal/availability timing, universe, cost/fill model, comparison baseline, risk limits, acceptance criteria, and record of attempted variants. |
| Data and implementation | Provenance, broker/proxy distinction, point-in-time membership, timestamp boundaries, symbol/contract metadata, data-quality report, reconciled calculations, and relevant simulator failure-case checks. |
| Validation and selection | Chronological holdout or walk-forward results, dependence-aware uncertainty, parameter/cost sensitivity, drawdown/tail scenarios, and evaluation of selection bias after trying multiple variants. Where applicable, justify a deflated-Sharpe or other multiple-testing method and document its assumptions. |
| Forward evaluation | Frozen strategy version, separate demo/paper journal, observed costs/fills, exposure reconciliation, exception handling, and enough relevant observations for the prespecified question. Keep paper assumptions distinct from live execution. |
| Live readiness | Applicable user authorization, actual broker/account capabilities, current instrument/risk limits, safe order-state reconciliation, monitoring/stop controls, and documented unresolved prerequisites. |

For selecting among backtests, consult the original [Deflated Sharpe Ratio paper](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf) and [Probability of Backtest Overfitting paper](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) when those methods fit the research design. A high historical Sharpe or win rate alone cannot establish an edge.

Treat “top 1%” as an ambition requiring a defined comparable population and independently verifiable live results over an adequate period, with costs, leverage, risk, and selection effects accounted for. Skill selection and documentation checks establish neither a percentile ranking nor profitability.

## Review evidence and limitations

Local entrypoints inspected: `backtesting-frameworks`, `quant-analyst`, `risk-manager`, `python-pro`, `data-quality-frameworks`, `statsmodels`, `polars`, and `alpha-vantage`; the backtesting playbook received a targeted inspection. Larger skills were inspected selectively. The existing performance skill was read, and the new Exness skill was written from official sources.

Missing named resources: `quant-analyst/resources/implementation-playbook.md` and `risk-manager/resources/implementation-playbook.md`. Missing local candidate entrypoints included `statistical-analysis/SKILL.md` and `ccxt/SKILL.md`. The absence of one local path is not proof of absence in every installation.

No external package, skill bundle, broker connection, data subscription, or order was exercised by this discovery work. Runtime integration, backtest correctness, strategy performance, and actual account eligibility remain unverified until exercised in their authorized environments.

## News and market tracking integration

The three directly linked news/context skills are maintained local adaptations from TraderMonty's trading-skills repository at pinned revision `901985468f4dd4a9c45f460345b7df1991302b24`, with provenance and MIT notices in each skill folder. They are loaded through central task routing rather than global copies. Only instructions are added; upstream Python helpers, package dependencies, provider credentials and background jobs are not activated.

Use economic-calendar-fetcher to propose verified event windows, market-news-analyst for the release/catalyst brief, market-environment-analysis for synchronized asset context, and exness-research for broker-specific data/execution evidence. The Data Specialist owns normalized timestamps, deduplication, coverage/freshness and data joins; the Day Trader owns the conditional setup interpretation. Keep source trust separate from trading expectancy.

The local daily-news-report skill is retained as a tech-only reference under [sector-first source routing](../trading/sector-news-routing.md). Select technology/tech-stock sources before fetching; its generic digest presets and item quotas do not govern the trading task. Existing alpha-vantage remains an optional provider reference after current entitlement/schema verification. Neither is evidence of a configured low-latency news source.
