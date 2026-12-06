# agents-skills

Bundled cross-project skills for Codex, Claude Code, and Antigravity. This directory is maintained as part of the instruction library; installed copies are generated from it. For selective installation with overwrite protection, use the [library setup CLI](../README.md). The original skill license is retained in `LICENSE`.

## Install or refresh

From the repository root, preview and install the skills selected in your local preferences:

```sh
python3 scripts/setup_environment.py skills --target codex --dry-run
python3 scripts/setup_environment.py skills --target codex
python3 scripts/setup_environment.py skills --target claude --skill performance-aware-coding
```

Use repeatable `--skill` flags for an explicit selection or `--all` for the complete bundle. Existing installations require `--replace` to refresh. See the [installation guide](../README.md#install-skills) for supported targets and destination overrides. Hosts control automatic and explicit discovery.

## Export a transcript

Export a local Codex session and its subagent sessions for evaluation (Python 3.11+):

```sh
python3 scripts/extract_transcript.py SESSION_ID --output ~/Desktop/transcript.txt
```

The script accepts a session ID or JSONL path and searches active and archived logs under `CODEX_HOME` (default `~/.codex`). It exports public messages and tool activity, excluding private reasoning and system/developer instructions. Use `--until` to stop at a timestamp, `--include-nested-tools` for additional command/connector records, or `--no-subagents` for one session. Existing output files are never overwritten.

Exports can contain sensitive user/tool text. `--redact-file` accepts one literal value per line to replace with `[REDACTED]`; it is not an automatic secret detector. Run `--help` for all options. This utility stays in the repository and is not installed with skills.

## Bundled skills

These skills are maintained in this repository and available through the setup CLI.

| Skill | Useful for |
| --- | --- |
| [review-and-refine](skills/review-and-refine/SKILL.md) | Coordinating independent reviews and optional iterative fixes through an approved plan, with model choice, scope control, and goal-mode support. |
| [untangle-codebase](skills/untangle-codebase/SKILL.md) | Diagnosing structural coupling and unnecessary indirection, then refactoring within an agreed scope while preserving behavior. |
| [performance-aware-coding](skills/performance-aware-coding/SKILL.md) | Spotting likely runtime costs during implementation or review, then validating meaningful optimizations with evidence. |
| [brand-domain-research](skills/brand-domain-research/SKILL.md) | Brainstorming brand and product names, suggesting matching domains, and checking registration records with RDAP when requested. |
| [exness-research](skills/exness-research/SKILL.md) | Exness Terminal/Trade CFD research, account-aware sizing, Python data integration, and broker-specific trade journals using official sources. |
| [economic-calendar-fetcher](skills/economic-calendar-fetcher/SKILL.md) | Verified macro-event schedules, timezone/revision handling and bounded event preparation; locally adapted instruction-only skill. |
| [market-news-analyst](skills/market-news-analyst/SKILL.md) | Source-verified catalyst tracking, headline deduplication and timestamped market-reaction research; locally adapted instruction-only skill. |
| [market-environment-analysis](skills/market-environment-analysis/SKILL.md) | Watchlist regime/session/cost context and cross-asset evidence; locally adapted instruction-only skill. |
| [position-sizing-and-risk-engine](skills/position-sizing-and-risk-engine/SKILL.md) | Exact-Decimal Exness CFD lot sizing, margin/stop-out checks, currency-factor correlation heat, fractional Kelly caps, and drawdown throttling (`scripts/size_trade.py`). |
| [backtesting-and-walkforward](skills/backtesting-and-walkforward/SKILL.md) | Point-in-time backtest qualification, purged/embargoed walk-forward splits, Deflated Sharpe Ratio (DSR), and cost-stress checks (`scripts/validate_backtest.py`). |
| [trade-journal-and-execution-audit](skills/trade-journal-and-execution-audit/SKILL.md) | Trade journal slippage, MAE/MFE efficiency, setup/regime/session attribution, tilt detection, and broker-statement reconciliation (`scripts/audit_journal.py`). |
| [live-monitoring-and-drift-guard](skills/live-monitoring-and-drift-guard/SKILL.md) | CUSUM/Page-Hinkley expectancy drift, slippage expansion, consecutive-loss/drawdown circuit breakers, and unknown-order recovery (`scripts/check_drift.py`). |
| [broker-data-quality-and-session-replay](skills/broker-data-quality-and-session-replay/SKILL.md) | Replay a bounded capture through the existing setup and sizing rules and report data-quality stand-asides. |
| [shadow-session-review](skills/shadow-session-review/SKILL.md) | Capture original decisions before outcomes and compare every recorded decision with the offline replay. |
| [forecast-journal-and-calibration](skills/forecast-journal-and-calibration/SKILL.md) | Validate versioned forecasts and outcomes, compare matched probability scores, and report calibration and exclusions. |
| [sportsbook-odds-and-settlement](skills/sportsbook-odds-and-settlement/SKILL.md) | Verify synchronized open quotes, normalize odds, and model hypothetical settlement returns. |
| [event-contract-resolution-and-pricing](skills/event-contract-resolution-and-pricing/SKILL.md) | Compare rule snapshots, track settlement history, and price paper buys from displayed asks and evidenced fees. |
| [experiment-registry-and-baseline-comparison](skills/experiment-registry-and-baseline-comparison/SKILL.md) | Preserve all trials and compare incremental net R on the same held-out folds and frozen cost model. |
| [intraday-setup-playbooks](skills/intraday-setup-playbooks/SKILL.md) | Regime-compatible intraday setup qualification, spread-to-ATR friction checks, macro blackout gating, and R:R validation (`scripts/qualify_setup.py`). |
| [source-grounded-explainer](skills/source-grounded-explainer/SKILL.md) | Source summaries/synthesis, project walkthroughs, adaptive teaching/practice, and source-mapped video briefs with conditional learning/source guides. |
| [video-production](skills/video-production/SKILL.md) | End-to-end videos with conditional story/direction and audio/edit/delivery guides, localization, job management, render QA, and revisions. |
| [founder-board](skills/founder-board/SKILL.md) | Three framework lenses for a business-model stress test. |
| [founder-competitors](skills/founder-competitors/SKILL.md) | Source-linked competitors, substitutes, positioning and customer complaints. |
| [founder-consumer](skills/founder-consumer/SKILL.md) | Simulated buyer personas and panel bookkeeping; not real demand evidence. |
| [founder-pricing](skills/founder-pricing/SKILL.md) | Exploratory price-sensitivity analysis and pricing experiments. |
| [founder-offer](skills/founder-offer/SKILL.md) | Deliverable offer design and objection handling. |
| [founder-cfo](skills/founder-cfo/SKILL.md) | Projected unit economics, break-even, cash needs and scenarios. |
| [founder-marketing](skills/founder-marketing/SKILL.md) | Founder positioning, channels and launch campaigns. |
| [founder-brand](skills/founder-brand/SKILL.md) | Brand promise/voice, naming and visual briefs. |
| [founder-ops](skills/founder-ops/SKILL.md) | Operating routines, suppliers, staffing and dependencies. |
| [founder-launch](skills/founder-launch/SKILL.md) | Real-world validation experiments and launch run sheets. |
| [founder-plan](skills/founder-plan/SKILL.md) | Supported business-plan compilation; requires sibling founder-cfo. |
| [chief-of-staff](skills/chief-of-staff/SKILL.md) | Explicit long-running goal/subagent coordination with scoped wiki and capability boundaries. |
| [anatomy](skills/anatomy/SKILL.md) | Crafted interactive isometric technical figures with example geometry, SVG/WebGL helpers and browser checks. |
| [teach](skills/teach/SKILL.md) | Explicit ongoing learning workspace, mission, reusable lessons and learning records. |
| [marketing-psychology](skills/marketing-psychology/SKILL.md) | Ethical, testable buyer-behavior and persuasion hypotheses. |
| [last30days](skills/last30days/SKILL.md) | Recent-topic research engine with conditional providers, runtime checks, source coverage and citations. |

## Add a skill

Add `skills/<name>/SKILL.md` with `name` (matching the folder; lowercase letters, digits, and hyphens) and `description` front matter. Keep instructions tool-neutral so they work in Codex, Claude Code, and Antigravity. Include `agents/openai.yaml` (Codex-only) or supporting files only when needed. Keep changes evidence-based and review them before installing.

## External recommendations

These skills are maintained outside this repository and are not copied or installed here. Check each upstream source for current installation and license details.

| Skill | Useful for | Upstream source |
| --- | --- | --- |
| `browse-x` | Reading public X posts, threads, profiles, and search results as Markdown or JSON. | [pc-style/x-md](https://github.com/pc-style/x-md/tree/main/skills/browse-x) |
| `security-best-practices` | Applying language- and framework-specific secure coding guidance. | [openai/skills](https://github.com/openai/skills/tree/main/skills/.curated/security-best-practices) |
| `security-threat-model` | Mapping a repository's trust boundaries, assets, attacker paths, and mitigations. | [openai/skills](https://github.com/openai/skills/tree/main/skills/.curated/security-threat-model) |
| `prune-tests` | Finding brittle or tautological tests and removing them when cleanup is authorized. | [riffingonsoftware/agent-skills](https://github.com/riffingonsoftware/agent-skills/tree/trunk/skills/prune-tests) |
| `security-audit` | Running a structured, source-grounded security audit. | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill/tree/main/skills/security-audit) |
| `skill-shelf` | A registry of reusable agent skills (web pentesting, appsec, mobile hacking, secure code review, reporting, and more) served as plain Markdown over GitHub Pages. | [DghostNinja/Skill-Shelf](https://github.com/DghostNinja/Skill-Shelf) |

## License

This repository is licensed under the MIT License. See [LICENSE](LICENSE).
