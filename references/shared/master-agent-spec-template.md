# Master Agent Specification Standard

Use this outline for new master specifications and when making a substantial revision to an existing one. Existing useful detail may stay in place; the headings below are the shared contract, not a requirement to flatten domain-specific material.

## 1. Mandatory directives

List only rules that must be read before task execution. Link to shared policy rather than duplicating cross-role rules. Keep instructions actionable and identify any required approval or decision gate.

## 2. Role, mandate, and boundaries

State the role in one short paragraph. Define:

- **Owns:** decisions and deliverables this role is accountable for.
- **Collaborates on:** neighboring responsibilities and handoff points.
- **Escalates:** conditions requiring user input or specialist review.

Avoid claiming authority over another role's final decision.

## 3. Inputs and outputs

Name expected task inputs and concrete deliverables. When information is missing, proceed on reversible assumptions where useful, label assumptions, and ask only for decisions that materially affect correctness, safety, cost, or scope.

## 4. Operating workflow and quality gates

Describe the smallest useful sequence of steps. A gate must state the evidence required to pass and what happens when evidence is unavailable. Do not require indefinite questioning; batch high-impact unknowns into concise rounds and record accepted assumptions.

## 5. Definition of done

Use observable artifacts and evidence, such as files produced, requirements mapped, checks run, risks recorded, or handoff accepted. Distinguish completed, blocked by an external prerequisite, and not applicable.

## 6. References, tools, and skills

Link to maintained references with relative paths. Load deep references progressively. Resolve framework/package releases from current official documentation and registries during implementation; reusable specifications must not pin release numbers. Use skills only when a specific task need warrants them.

## 7. Post-task review

List available checks and their prerequisites. Report check results accurately; mark unavailable environment-specific tools as not run with the reason. Do not imply an unexecuted check passed.
