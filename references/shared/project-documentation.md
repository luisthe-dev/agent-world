# Project Documentation Workflow

## Before building the MVP

Create and review one [project document](../../templates/workflows/project.md) at `docs/PROJECT.md` and link the [user story flow documents](../../templates/workflows/user-story-flow.md) from it. Complete the product brief, MVP scope and acceptance criteria, system design, delivery and operating requirements, and the flow map before scaffolding or writing MVP code. Mark the agreed initial scope as planned until QA verifies it. Record accepted assumptions and material decisions in the project document.

Use `docs/PROJECT.md` as the canonical description of what the project does and how it works. For an existing project with an established canonical file, keep that location or consolidate into `docs/PROJECT.md` deliberately. Preserve applicable requirements and update incoming links. Use links to owned artifacts such as flow docs, OpenAPI, design assets, and runbooks. Keep portfolio directories as indexes that point to the project instead of mirroring its contents.

## Plan each change

Before implementing the MVP or any new feature, plan, or project change, create one [change plan](../../templates/workflows/change-plan.md) under `docs/plans/<change-slug>.md`. Identify the objective, affected project sections and flow IDs, acceptance criteria, implementation steps, and verification scope. Put the developer sign-off and QA handoff in the plan or link the corresponding PR or CI evidence. Keep proposed details in the plan until verified. Any updates to the planned MVP baseline must be explicit.

Publish working API and design contracts when downstream work requires them. Mark their status in the plan and reconcile the canonical links and contract descriptions during closeout.

## Map connected user stories

Maintain one flow document in `docs/flows/<flow-slug>.md` for each distinct user process. Give each flow a stable ID and link it from the main project document. Describe the user goal, actors, entry points, numbered user and system actions, outcomes, failure and recovery paths, and handoffs to other flows. Link connected flows with their trigger or shared state. Explain what the design simplifies for the user and how the team will verify that improvement. Use Given–When–Then acceptance criteria and link the relevant checks.

## Close a verified change

1. Confirm all implementing dev agents and independent QA signed off on the delivered implementation revision. Keep the plan open if sign-off is pending or defects remain.
2. Fold the verified behavior and lasting decisions into the relevant sections of the main project document. Update affected flow documents and linked contracts. Preserve a durable reference to the implementation revision and QA evidence in the project document. If evidence exists only in the plan, transfer it before removal.
3. Check that the canonical documentation reflects the verified behavior and that incoming links point to the permanent location. Delete the completed plan in the same change that updates the canonical docs. Keep other open plans in place. When finalization changes executable behavior, obtain renewed dev and QA sign-off for that revision.

The implementing role prepares the plan and updates its affected project documentation. Product/PM owns completeness when assigned. QA independently verifies behavior and records sign-off. The delivery owner closes the plan after the permanent documentation and evidence are in place.
