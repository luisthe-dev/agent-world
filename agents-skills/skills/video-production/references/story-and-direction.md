# Story, Script, Art Direction & Shot Design

Load when developing a narrative, adapting an explanation to video, planning scenes, directing visuals, or generating shots. Reuse the user's premise and brand; do not require a marketing framework for every format.

## Treatment by purpose

| Format | Story approach | Evidence/visual rule |
| --- | --- | --- |
| Educational/document explainer | Orient the viewer, establish the question, build the mechanism through examples, resolve the question, recap when useful. | Source-linked claims and preserved conditions; diagrams explain rather than decorate. |
| Product/platform tutorial | State the user task, show prerequisites, demonstrate real steps/results, include important recovery or boundary states. | Actual build/capture or supplied footage; concept screens and simulated actions are labeled. |
| Product launch/promo | Audience problem, concrete mechanism/value, credible proof, relevant action. | Claims and testimonials need evidence; visual polish does not establish capability. |
| Documentary/factual narrative | Context, people/events/evidence, competing explanations where relevant, consequences. | Distinguish records, interviews, estimates, reconstructions, and illustration. |
| Fiction/character animation | Character intention, obstacle, action/change, and satisfying resolution appropriate to genre. | Track continuity and distinguish fictional depictions from real claims. |
| Event/montage/music-led piece | Emotional arc, meaningful selection/order, rhythm, and a clear opening/closing. | Preserve supplied identities/context; avoid invented event chronology or private details. |

Use duration, channel, and audience to determine the amount of story. A short clip may need one idea and one transition; a longer explanation may need chapters. Do not impose arbitrary hooks, seven scenes, dramatic conflict, a sales CTA, or a fixed runtime on every job.

## Script and storyboard

Write spoken language that sounds natural aloud. Separate narration/dialogue from on-screen text and production notes. Show one meaningful idea at a time; avoid forcing viewers to read a paragraph while hearing a different one. Define unfamiliar terms and keep source caveats in the narration, visuals, or an equally clear nearby qualification.

A scene record can contain:

| Field | Purpose |
| --- | --- |
| Scene/beat ID and purpose | What changes or becomes understood in this segment. |
| Claim/source IDs | Consequential factual support and caveats; empty is valid for purely fictional/nonfactual scenes. |
| Narration/dialogue | Exact spoken text, speaker, emotion/pronunciation notes. |
| On-screen copy | Exact labels/captions/CTA; distinguish editable display text from generated imagery. |
| Visual action and framing | What the viewer sees, camera/layout, focus, motion, and transition. |
| Asset IDs and continuity | Actual capture/footage/illustration, character/product identity, and prior/following scene dependencies. |
| Estimated then measured timing | Planned duration, actual audio/clip length, and edit adjustments. |
| Accessibility/format | Text equivalent, caption placement, safe-area/reframe notes. |

For an explainer, map scene purpose to a learning beat. For a tutorial, map it to an actual user step/result. For a creative piece, map it to a story or emotional beat. Read the script aloud or generate a bounded preview when timing is uncertain. Word count estimates are planning aids; edit against measured audio.

## Visual direction and continuity

Storyboard the visual changes against spoken cues: which subject is shown, what moves or is revealed, when a number/percentage appears, and how the next shot advances the explanation. Use several related views or meaningful changes within a scene. For ownership math, for example, show the business, reveal the total share count, highlight the owned shares, then show the matching percentage when it is explained. Preserve the arithmetic, units, and illustrative status of the example. Pans across a building/person/scene should reveal context or direct attention; slight whole-card zooms alone are insufficient for the video's visual progression.

Choose purposeful original 2D illustrations, diagrams, characters, or 3D scenes alongside footage where appropriate. Follow [VoiceStudio and original visuals](voicestudio-and-original-visuals.md) for generation and rendering routes. Distinguish 3D-style raster images from editable 3D scenes and animation. Web captures serve actual product/source needs; they are not the automatic visual treatment for every explanation.

Establish a compact visual brief when several scenes must match: brand palette/type, aspect/layout, diagram language, lighting/mood, subject proportions, camera treatment, motion style, and approved references. For a recurring character or product, retain identity/reference assets, wardrobe/material details, scale, environment, and scene-to-scene changes.

Inherit existing product layouts and brand tokens where applicable. Keep legible text, logos, charts, and UI deterministic through real assets or composited overlays; generated footage must be inspected for inaccurate labels, anatomy, geometry, temporal warping, and identity drift. A visually coherent reconstruction is still a reconstruction.

Use camera movement, zoom, highlights, arrows, and cuts to direct attention to the current idea. Avoid motion that obscures steps, unsupported causal arrows, misleading chart baselines, or decorative elements that compete with the explanation. Reframe for portrait/square/wide outputs around the subject and text; do not assume center-cropping preserves the lesson.

## Generated-shot contract

For a generation request, specify the subject, action, environment, framing, camera motion, style/lighting, continuity references, intended duration/aspect, and required/forbidden scene elements that materially affect the result. Inspect the selected provider's actual schema and reference-input support; do not invent parameters or model IDs.

Generate a representative frame/short shot first when it resolves a costly consistency risk. Select and review outputs before producing variants. Track which output was used, the prompt/reference revision, provider job ID, rights/processing scope, and actual status. Preserve accepted creative direction while correcting defects; a request to fix a caption is not authorization for a full visual redesign.
