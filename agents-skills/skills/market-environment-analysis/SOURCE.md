# Source and local adaptation

Reviewed on 2026-11-21. Adapted as an instruction-only skill from [TraderMonty market-environment-analysis](https://github.com/tradermonty/claude-trading-skills/blob/901985468f4dd4a9c45f460345b7df1991302b24/skills/market-environment-analysis/SKILL.md), revision `901985468f4dd4a9c45f460345b7df1991302b24`, under the [included MIT license](LICENSE).

The review inspected the three entrypoints, selected source/analysis references and the relevant helper credential/network/dependency boundaries. It was not an exhaustive audit of the upstream repository. Upstream helper programs, dependency manifests and execution examples are not bundled or activated here; this maintained entrypoint is a local adaptation, not an unchanged upstream installation.

Adaptations: narrow the task to the user's actual watchlist/horizon; make source/receipt timing, missing data, revisions and provenance explicit; preserve broker prices and research/execution boundaries; keep credentials out of chat/CLI arguments; avoid unsupported universal thresholds, free-tier claims and live-data/latency promises. A future provider integration needs its own current documentation, entitlement, network and behavioral checks.

Instruction validation and project routing checks do not establish external API connectivity, measured news latency or profitable trading performance. Future upstream updates require a fresh diff/review; this adaptation does not update automatically.
