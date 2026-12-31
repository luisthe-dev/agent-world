# Developer-to-QA Handoff

- **Revision under test** — commit or build ID and changed surfaces
- **Developer sign-off** — all implementing owners, decision, date
- **Acceptance criteria** — IDs or links to the active plan and affected flows
- **Reproduction** — setup and commands, environment, test data, and any sandbox dependency
- **Developer evidence** — command, result, and reproducible output or CI link for lint, static analysis, and tests. Include affected integration, secret-redaction, and pruning evidence where applicable.
- **Risks and blockers** — known gaps, limitations, and prerequisites. Refer to credentials by configured variable or fixture name.

## Independent QA decision

| Revision | Criterion or control | Independent check and evidence | Result or blocker |
| --- | --- | --- | --- |

- **QA decision** — reviewer, date, pass / fail / blocked
- **Retest** — defect references, corrected revision, renewed developer sign-off, and affected checks
- **Durable evidence** — PR, CI, or release record to keep after the change plan is deleted

Record **pass** when all required checks pass on the delivered revision, **fail** when a required check fails on that revision, and **blocked** when required evidence is missing or a check is still pending. Fail and blocked both keep the release gate closed.
