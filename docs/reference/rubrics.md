# Rubrics

Each rubric is a fixed set of questions with fixed labels. The wording is what `jv.freeze` hashes,
so a rubric is never edited mid-sweep. `dj.default_policy(Q)` supplies the escalation bounds used in
the guides.

## Compass (`dj.compass_rubric()`)

Three choice questions.

| Question | Labels |
|---|---|
| `axis_content` | `action`, `cognition`, `mixed`, `insufficient` |
| `axis_context` | `acquisition`, `application`, `mixed`, `insufficient` |
| `quadrant` | `tutorial`, `how_to`, `reference`, `explanation`, `mixed_mode`, `index_or_meta`, `insufficient` |

`dj.compass_consistency` enforces the table below. A row whose axes imply one quadrant and whose
`quadrant` names another is escalated as `compass_contradiction`.

| `axis_content` | `axis_context` | Required `quadrant` |
|---|---|---|
| `action` | `acquisition` | `tutorial` |
| `action` | `application` | `how_to` |
| `cognition` | `application` | `reference` |
| `cognition` | `acquisition` | `explanation` |

## Anti-patterns (`dj.antipattern_rubric(expected_quadrant=None)`)

| Question | Type | Labels / levels |
|---|---|---|
| `violation` | choice | `compliant`, `tutorial_with_explanation`, `how_to_that_teaches`, `reference_with_narrative`, `explanation_with_procedures`, `mixed_mode`, `wrong_quadrant`, `insufficient` |
| `blur_zone` | bool | yes / no |
| `severity` | score | `minor_leak`, `section_split_needed`, `full_rewrite_or_split` |

Pass `expected_quadrant` when the document's role is already agreed; the question then asks whether
the document satisfies that role rather than asking what role it has.

## Split plan (`dj.split_plan_rubric()`)

| Question | Type | Labels |
|---|---|---|
| `target_quadrant` | choice | `tutorial`, `how_to`, `reference`, `explanation`, `keep_as_index`, `split_further`, `insufficient` |
| `extract_to_new_doc` | bool | yes / no |

Used on `granularity="section"` units. `keep_as_index` is the router case; `split_further` means the
section itself still mixes quadrants.

## Doc drift (`dj.doc_drift_rubric()`)

| Question | Type | Labels |
|---|---|---|
| `alignment` | choice | `supported`, `contradicted`, `stale`, `insufficient` |
| `quadrant_fit` | choice | `pure`, `leaks_other_quadrant`, `insufficient` |

Each state must contain the claim, the documentation span and the code or contract span it is being
checked against, at one snapshot.

## Generation gate (`dj.generate_gate_rubric()`)

| Question | Type | Labels |
|---|---|---|
| `request_quadrant` | choice | `tutorial`, `how_to`, `reference`, `explanation`, `mixed_request_refuse_or_split`, `ambiguous_ask_user` |

Run this on the request, before writing any prose. `mixed_request_refuse_or_split` is the signal to
propose separate documents instead of blending; `ambiguous_ask_user` means state the Compass
classification and confirm the target before generating.

## Deterministic settlement

`dj.deterministic_facts` fills answers without a judge only in these cases:

- empty text — every choice question gets `insufficient` and every bool gets `0.0`, when the rubric
  has those labels. A score question has no such filler, so a rubric that carries one
  (`antipattern_rubric`) sends an empty unit to the judge anyway and names it in `report["missing"]`;
- a link-only index for the Compass rubric — `cognition` / `application` / `index_or_meta`;
- a link-only index for the split-plan rubric — `keep_as_index` and `extract_to_new_doc = 0.0`.

Any other unit reaches the judge. A rule that raises is recorded in `report["settle_errors"]` and the
unit stays in the queue.

## Review options

`jv.review_questions` presents each open item with three fixed decisions and no recommended one:
`confirmed` if the excerpt supports the claim, `overturned` if it contradicts the claim, `unresolved`
if it cannot decide it. A decision binds a fingerprint, a view number and the cited source range.
