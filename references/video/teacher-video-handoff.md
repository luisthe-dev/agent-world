# Teacher & Video Creator Handoff

Teacher owns what must be understood and which evidence supports it. Video Creator owns the audiovisual treatment, production, and delivery. Copywriting improves narrative phrasing; Graphics/UI provide applicable brand assets and product fidelity. A role may apply another role's contract without spawning agents. Describe perspectives as simulated unless another agent or reviewer actually participated.

## Shared brief

Record only the fields needed for the job:

- Question/topic, desired learning outcome, audience/prerequisites, language, and accessibility needs.
- Source scope/version, confidentiality and permitted processing/distribution, requested duration/channel/aspect, and output location.
- Learning spine: main answer, prerequisite ideas, ordered explanation beats, examples, important caveats, and optional recap/action.
- Terms, names, symbols, pronunciation notes, brand constraints, and known open questions.

## Traceable adaptation

Use stable IDs when adapting several sources or scenes:

| Field | Purpose |
| --- | --- |
| `claim_id` | Stable identifier for a consequential factual claim, such as `C01`. |
| `source` | File/page/section or authoritative URL plus relevant version/date. |
| `claim` and `qualification` | Accurate statement and conditions/uncertainty that must survive adaptation. |
| `beat_id` | Explanation beat or scene using the claim. |
| `visual_intent` | Diagram, actual capture, example, or clearly illustrative treatment; do not invent product behavior. |
| `verification` | Inspected/attributed/verified/open, with material gaps. |

A single-source short explainer may keep this mapping inline rather than creating separate files. For a larger production, keep it in the source map beside the script/storyboard. Private source locations and evidence belong in the project handoff, not automatically in published captions or video credits.

## Two-way workflow

1. Teacher reads sources and supplies the learning spine with claim mapping and open items.
2. Video Creator adapts it into scenes: duration, narration, on-screen text, visuals/assets, transition, and source claim IDs. Estimate timing initially, then fit the edit to actual recorded/generated narration.
3. Review the adapted script against the Teacher contract. Resolve changed meanings, unsupported additions, misleading product visuals, or missing qualifications before rendering dependent scenes. Cosmetic edits do not require a new source investigation.
4. Check the assembled video for visual claims introduced by diagrams, arrows, charts, labels, or cuts. A correct voiceover does not excuse misleading graphics.
5. Deliver source-grounded content and production evidence. State who actually reviewed which artifact; do not claim independent teaching or specialist verification from merely loading a role specification.

## Example requests and routes

- “Summarize this architecture document”: Teacher delivers the summary; video work starts only if requested.
- “Turn this document into a narrated explainer”: Teacher maps source claims, Video Creator writes/produces the audiovisual version.
- “Make a platform walkthrough”: Teacher may explain the flow; Video Creator captures the real interface and edits the walkthrough.
- “Make a fictional story or event montage”: Video Creator leads; Teacher joins only when explanatory accuracy or learning design is needed.

## Learning checks, versions and revisions

For a lesson, associate each important learning objective with a beat/example and an optional comprehension or transfer task. Video Creator may adjust the presentation, but should preserve the skill or relationship the example is meant to teach. Do not claim learning effectiveness merely from completing a video; learner performance is separate evidence.

Keep source-map/script/storyboard revisions distinguishable when edits affect claims or timing. A change record can list the changed claim/beat/asset, reason, source revision, and dependent narration/captions/variants. Content corrections require checking the downstream visuals and spoken text; a purely cosmetic edit usually needs only the affected scene and boundary checks.

If a source conflict remains unresolved, retain attribution/qualification, omit the unsupported conclusion from the dependent scene, or mark that scene blocked while other work proceeds. Never quietly resolve it through a confident narrator or an authoritative-looking chart. For localization, preserve claim IDs and recheck translated meaning and actual timing.

A useful completion matrix records objective/claim, source status, script scene, visual treatment, final QA evidence, and unresolved dependency. Use it when there are enough moving parts to justify the record; a one-scene explanation can keep it inline.

## Discovery and comprehension handoff

Both roles can grill or ask questions under the [clarification contract](../shared/clarification-and-understanding.md). Pass the user's confirmed intent, accepted creative/learning direction, answered questions, labeled assumptions, and remaining material decisions. Do not ask the user to reconfirm the same brief merely because another role takes over. Teacher may separately check learner comprehension through a focused application/teach-back prompt when appropriate; that is distinct from Video Creator confirming production intent.
