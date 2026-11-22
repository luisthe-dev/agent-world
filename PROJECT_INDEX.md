# AI World Agents Project Index

## Start here

- [Routing and universal invariants](AGENTS.md)
- [Task-based skill references](AGENTS.md#task-based-skill-references) — performance, independent reviews, structural cleanup, and naming/domain research from the local clone.
- [Shared engineering and agent policy](references/shared/engineering-and-agent-policy.md)
- [Master agent specification standard](references/shared/master-agent-spec-template.md)
- [Trading and data skill selection, Exness workflow, and research gates](references/shared/trading-and-data-skill-routing.md)
- [Sector-first sources and tech-only daily-news scope](references/trading/sector-news-routing.md)
- [News, macro-calendar and market-context skill routing](references/shared/trading-and-data-skill-routing.md#news-and-market-tracking-integration)

## Master specifications

| Area | Specification | Primary references |
|---|---|---|
| Venture ideation and executive council | [executive_council_agent_md.md](executive_council_agent_md.md) | [handoff templates](references/shared/executive-council-handoff-templates.md), [multi-persona workflows](references/shared/multi-persona-suites-and-workflows.md) |
| Product and project management | [product_project_manager_agent_md.md](product_project_manager_agent_md.md) | [operating modes and privacy](references/shared/operating-modes-and-privacy.md), [admin settings and tickets](references/shared/admin-settings-and-tickets.md) |
| Backend architecture | [backend_engineer_agent_md.md](backend_engineer_agent_md.md) | [concurrency and optimization](references/backend/concurrency-idempotency-and-optimization.md), [auth and API security](references/backend/stateless-auth-api-docs-and-security.md) |
| Laravel | [laravel_agent_md.md](laravel_agent_md.md) | [architecture and ledger](references/laravel/architecture-ledger-and-repos.md), [operations and QA](references/laravel/ops-queues-and-qa.md) |
| NestJS | [nestjs_agent_md.md](nestjs_agent_md.md) | [architecture and Prisma](references/nestjs/architecture-ledger-and-prisma.md), [operations and QA](references/nestjs/ops-queues-and-qa.md) |
| Frontend engineering | [frontend_engineer_agent_md.md](frontend_engineer_agent_md.md) | [architecture and tokens](references/frontend/architecture-components-and-tokens.md), [security and forms](references/frontend/xss-cookies-forms-and-live-data.md) |
| Next.js | [nextjs_agent_md.md](nextjs_agent_md.md) | [forms and UX](references/nextjs/design-forms-and-ux.md), [dashboards and QA](references/nextjs/dashboards-seo-and-qa.md) |
| Flutter | [flutter_agent_md.md](flutter_agent_md.md) | [architecture and offline](references/flutter/architecture-state-and-offline.md), [motion and QA](references/flutter/ui-motion-and-qa.md) |
| React Native | [react_native_agent_md.md](react_native_agent_md.md) | [architecture and Expo](references/react-native/architecture-state-and-expo.md), [motion and QA](references/react-native/ui-motion-and-qa.md) |
| UI/UX design | [ui_ux_designer_agent_md.md](ui_ux_designer_agent_md.md) | [tokens and visual direction](references/ui-ux/architecture-tokens-and-feel.md), [edge cases](references/ui-ux/edge-cases-and-adversarial-testing.md) |
| Graphics and brand | [graphics_designer_agent_md.md](graphics_designer_agent_md.md) | [brand direction](references/graphics/brand-social-and-art-direction.md), [asset craft](references/graphics/anti-ai-craft-and-asset-specs.md) |
| Content | [content_creator_agent_md.md](content_creator_agent_md.md) | [editorial and social](references/content/content-plans-social-and-ctas.md), [product demo video](references/content/hyperframes-product-demo-videos.md) |
| Copywriting and positioning | [copywriting_positioning_agent_md.md](copywriting_positioning_agent_md.md) | [multi-persona workflows](references/shared/multi-persona-suites-and-workflows.md) |
| Growth | [marketing_growth_agent_md.md](marketing_growth_agent_md.md) | [operating modes and privacy](references/shared/operating-modes-and-privacy.md) |
| Sales and business development | [sales_business_dev_agent_md.md](sales_business_dev_agent_md.md) | [MEDDPICC qualification](references/sales/meddpicc-qualification.md), [operating modes and privacy](references/shared/operating-modes-and-privacy.md) |
| Legal and regulatory | [legal_regulatory_agent_md.md](legal_regulatory_agent_md.md) | [operating modes and privacy](references/shared/operating-modes-and-privacy.md), [admin settings and tickets](references/shared/admin-settings-and-tickets.md) |
| Cybersecurity | [cybersecurity_pentest_agent_md.md](cybersecurity_pentest_agent_md.md) | [threat modeling](references/cybersecurity/threat-modeling-and-owasp.md), [remediation](references/cybersecurity/pentest-playbooks-and-remediation.md) |
| QA | [qa_test_engineer_agent_md.md](qa_test_engineer_agent_md.md) | [E2E and test pyramid](references/qa/e2e-playwright-and-pyramid.md), [load testing](references/qa/load-k6-and-performance-qa.md) |
| Executive coaching | [life_business_coach_agent_md.md](life_business_coach_agent_md.md) | [private profile and goals](references/coaching/profile-and-goals.md) |
| Day trading, authorized execution, and trading risk | [day_trader_agent_md.md](day_trader_agent_md.md) | [intraday research and risk](references/trading/intraday-research-and-risk.md), [account access and execution](references/trading/account-access-and-execution.md) |
| Data analysis and Python engineering | [data_specialist_agent_md.md](data_specialist_agent_md.md) | [Python analysis and pipelines](references/data/python-analysis-and-pipelines.md), [account access and execution](references/trading/account-access-and-execution.md) |
| Agent creation and review | [agent_creator_reviewer_agent_md.md](agent_creator_reviewer_agent_md.md) | [shared policy](references/shared/engineering-and-agent-policy.md) |

## Maintenance

- Keep routing links in `AGENTS.md` and this index pointed at existing files.
- Use relative links for files within this project.
- Resolve framework/package releases from current official sources when implementing or upgrading; record exact versions in project manifests and lockfiles, not reusable specs.
- Run `python3 scripts/audit_docs.py` after documentation changes.
