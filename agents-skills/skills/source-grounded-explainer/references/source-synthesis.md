# Long Sources, Multi-Document Synthesis & Project Walkthroughs

Load when the source set is long, multimodal, conflicting, versioned, or spread across a project. Small single-source answers do not require a separate ledger.

## Coverage before compression

Inventory the provided files/URLs and relevant versions, extract their structure, then read the sections connected to the user's question. Track what was fully read, sampled, inaccessible, or outside the inspected scope. Do not report complete coverage after searching a few terms or viewing a table of contents.

For a large source, work in bounded sections and preserve an intermediate map of claims, definitions, decisions, examples, caveats, and source pointers. Combine section summaries only after checking cross-references, repeated terminology, appendices, and exceptions. Keep the map compact enough to revisit; do not recursively summarize summaries until evidence disappears.

For scanned PDFs, diagrams, tables, audio, or video, use the available format-specific extraction/inspection tools. Check representative extracted content against the original when layout/OCR or transcription could alter meaning. Mark uncertain symbols, names, column associations, and timestamps rather than guessing. A caption or chart title alone does not establish the plotted values.

## Select a synthesis format

| Purpose | Useful result |
| --- | --- |
| Executive/decision brief | Main finding, evidence, decision needed, options/trade-offs, unresolved dependencies. |
| Faithful digest | Source purpose, central claims, reasoning/evidence, caveats, and important omitted coverage. |
| Cross-document synthesis | Common themes, agreements, disagreements, version differences, and implications with per-source attribution. |
| Comparison | Consistent dimensions and definitions; explicit unknown/not-comparable cells where evidence differs. |
| Process or system explanation | Actors, inputs, steps/state transitions, outputs, failure/recovery paths, and a representative example. |
| Action/meeting summary | Separate recorded decisions, proposed ideas, open questions, named owners, and stated deadlines; do not invent commitments. |

Preserve qualifiers during compression: “may” does not become “will,” a subgroup is not the entire population, an estimate is not a result, and sequence/correlation does not establish causation. Keep denominators, units, baseline/target distinctions, time periods, and who made a claim.

## Conflicting evidence

Normalize terms, units, populations, and dates before declaring disagreement. Identify whether a newer document supersedes an earlier one, describes a different scope, or simply conflicts. Respect the user's specified governing source. If the conflict remains material, show both statements and their pointers, explain the decision it affects, and leave the conclusion conditional. Do not average incompatible figures or silently pick the convenient claim.

Keep source claims, independent verification, and your synthesis judgment distinct. Use primary evidence when task-time facts require verification, and state when only secondhand evidence is available. Missing evidence is not evidence of absence.

## Repository/project walkthrough

1. Establish the question, relevant revision, project manifests, architecture docs, and likely entry points. Use targeted searches, not an indiscriminate dump of every file.
2. Trace a representative request/event or user journey across inputs, auth/permissions, state/business logic, persistence/external boundaries, and observable outputs.
3. Inspect relevant tests, configuration, failure handling, and connected callers to check that the explanation matches actual behavior. Differentiate implemented, configured, tested, deployed, and planned states.
4. Present purpose and user-visible behavior first; then architecture, data/control flow, important design trade-offs, and known limits at the audience's depth.
5. Explain setup or operational steps only when requested. Do not execute destructive actions, run deployment, mutate accounts, or repair code merely to describe the system.

## Change summaries and reusable knowledge

When comparing revisions, state the compared versions and changed behavior, not just file counts. Identify which explanation sections or video claims depend on changed sources. Keep a glossary for overloaded terms and preserve source locations so later edits can be checked without rediscovering everything.

A useful handoff can include source ID, version/location, claim or decision, qualification, coverage status, and downstream lesson/scene. Use lightweight inline citations for simple work; create a durable source map only when its reuse justifies the artifact.
