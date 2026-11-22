# Sector-first news and skill routing

## Selection rule

Resolve the active assets and their sector before fetching. Load the matching niche sources/skills plus a small justified macro context set. The hourly watcher keeps its existing hourly cadence and conditional, deduplicated updates. Broad Business/World feeds are available on demand for a specific relevant event; they are not the default collection path.

| Sector | Skill route | Preferred source scope | Runtime status |
|---|---|---|---|
| Technology / tech stocks | Local `daily-news-report` at `~/.agents/skills/daily-news-report/SKILL.md`, then market-news-analyst for financial interpretation | BBC Technology; named companies' investor relations, exchange notices and SEC filings; relevant specialist semiconductor/software/platform reporting | BBC Technology RSS verified. General daily-news skill retained as on-demand tech-only reference; it has no independent scheduled job. |
| Crypto | market-news-analyst and market-environment-analysis | CoinDesk crypto feed; relevant project/exchange status notices and regulator announcements | CoinDesk canonical RSS verified; primary notices are checked as relevant. |
| Macro / FX | economic-calendar-fetcher and market-news-analyst | Relevant central bank, BLS/BEA and issuer release calendars; Investing.com calendar as secondary discovery | Fed monetary-policy RSS verified; other calendars through source-verified web research. |
| Gold / metals | market-news-analyst and exness-research | World Gold Council research, relevant official monetary releases and product-specific exchange/broker notices | WGC research page reviewed. A connected metals-specific breaking-news feed is not yet verified. |
| Oil / energy | market-news-analyst and economic-calendar-fetcher | EIA energy releases/reports; relevant OPEC announcements and supply/transport sources | EIA feed retrieval returned HTTP 200, but malformed publication metadata failed collector validation. Use official EIA report/press pages; automated energy RSS is currently unavailable. |
| Other equities / indices | market-news-analyst and market-environment-analysis | Named company investor relations, exchange/regulator notices, earnings and index-provider announcements | Source-specific web research; no universal equities feed is claimed. |

## Tech-only use of daily-news-report

Retain the existing local skill without editing its global installation. Invoke it only for a technology-sector request or an active technology-stock/index watch. Set its source selection and topic scope before collection. For financial monitoring, connect each item to the named company, subsector or relevant tech-index exposure. General productivity, unrelated research papers and arbitrary item-count quotas are not this task's objective. Output can contain zero new relevant stories.

Its original tech-digest presets do not establish financial relevance, source freshness or licensed real-time news access. Keep a tech-industry digest distinct from a trade catalyst. Read its entrypoint only when this route is active and use the current task's source scope and authorization. If its local path is unavailable, report that limitation and continue independent source research; do not silently install a substitute.

## Hourly asset routing

BTC/ETH route to crypto; XAUUSD/XAGUSD route to metals; USOIL routes to energy; USDJPY/EURUSD route to macro; USTEC routes to tech and equities; US500 routes to equities. Relevant USD-denominated assets may also need the narrowly scoped macro lane. Use actual broker symbols and verified product relevance, not a broad keyword match. Prefer current demo exposures, otherwise session-policy selections, for at most two detailed asset tracks.

The RSS helper requires explicit `--sectors`; an empty selection does not fetch everything. Examples: `--sectors crypto macro` or `--sectors tech macro`. Metals/equities lanes without a configured RSS adapter return an explicit provider/web requirement. Read relevant issuer/WGC pages for those lanes rather than silently falling back to all-source news.

Official source references: [BBC Technology RSS](https://feeds.bbci.co.uk/news/technology/rss.xml), [CoinDesk RSS](https://www.coindesk.com/arc/outboundfeeds/rss), [Federal Reserve feeds](https://www.federalreserve.gov/feeds/feeds.htm), [EIA reports and feeds](https://www.eia.gov/tools/rssfeeds/), [World Gold Council research](https://www.gold.org/goldhub/research/library). These are news/context inputs; Exness remains the source for executable broker quotes/fills.

## Cross-sector dependency check

For each target, consult the task’s sector dependency map before selecting sources. A separately configured local runtime may supply `integrations/exness/sector_dependencies.json`. If no map is available, build a bounded task-specific map from verified sources and disclose the coverage gap rather than assuming a preconfigured portfolio. Primary context lanes are first-hop additions; conditional lanes require a named material event and a plausible transmission mechanism. Do not recursively load every sector because each has connections to another. Dependency observations are context, not additional traded assets; retain at most two detailed target-asset tracks.

Gold/metals research includes nominal and real yields, the dollar, inflation/policy releases and investment-flow evidence. Tech checks rate/funding changes and specific supply-chain/earnings drivers; crypto checks liquidity/policy plus relevant exchange/regulatory stress; energy checks inventory/supply/demand and justified currency or geopolitical channels. These are candidate mechanisms to investigate, not fixed directional correlations or forecasts.

For the bond/gold example, distinguish the price of a specified fixed-rate bond from its yield, with tenor, currency and credit risk. Comparable fixed-rate bond prices and yields generally move inversely; a generic bond-index move is not a real-yield observation. Gold's opportunity-cost channel concerns interest rates/real yields and currency conditions, while other drivers may reinforce or override it. The [SEC explanation](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-86) covers fixed-rate bond price/rate relationships; [WGC's driver model](https://www.gold.org/goldhub/tools/gold-return-attribution-model) explicitly allows gold/driver relationships to shift. Its weekly/monthly attribution is not proof of a 5-minute forecast.

Every driver brief must name the target and event/instrument; state the proposed channel and horizon; include source/observation/receipt timing, units and tenor; compare the actual target reaction; and label supporting, conflicting, stale or missing evidence. Do not translate a relationship into an entry without the target strategy's own confirmation, cost and risk checks.

[FRED nominal 10-year yields](https://fred.stlouisfed.org/series/DGS10) and [inflation-indexed 10-year yields](https://fred.stlouisfed.org/series/DFII10) are daily context series. Their retrieval time does not make them current intraday quotes. A same-minute yield/gold-reaction claim needs a separately verified contemporaneous market feed. Missing intraday data must be reported, not filled with a daily observation.

When one event influences several targets, acquire/verify it once, preserve one event identity and list the affected assets. Do not count the same release, syndicated story and derived yields as independent confirmations. Cross-sector coverage is part of the existing hourly research check; it enables no new trading strategy or real-time driver feed.
