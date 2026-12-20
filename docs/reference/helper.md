# Helper API

`diataxis_jevify.py` provides the `dj` namespace; `dj.jv` is the vendored jevify harness.

Load it in Oh My Pi:

```python
%load skill://omp-diataxis-jevify/diataxis_jevify.py
```

Or import it directly:

```python
import sys
sys.path.insert(0, "skills/omp-diataxis-jevify")
import diataxis_jevify as dj
```

## Host binding

| Symbol | Purpose |
|---|---|
| `dj.bind_host(judge_batch, *, completion=None, wait=None)` | Copy the session's batch judge (and optionally `completion`/`wait`) into the loaded `jevify` module. `%load` cannot do this itself: the harness is a module and cannot see the session namespace, so call it once after loading. Returns `{name: bound}` for each of the three. |

## Constants

| Name | Value |
|---|---|
| `dj.QUADRANTS` | `("tutorial", "how_to", "reference", "explanation")` |
| `dj.COMPASS_TABLE` | `(axis_content, axis_context) → quadrant` mapping |
| `dj.ANTI_PATTERNS` | the six violation labels, including `mixed_mode` and `wrong_quadrant` |
| `dj.DEFAULT_SKIP_DIRS` | directories never scanned, including `.git`, `node_modules`, `vendor` |

## Inventory and signals

| Symbol | Returns |
|---|---|
| `dj.scan_docs(root, globs=None, *, skip_dirs=DEFAULT_SKIP_DIRS)` | sorted POSIX relative Markdown paths |
| `dj.markdown_sections(text)` | `list[dict]`, one fence-aware section each: `{key, level, heading, line, end_line, text}` |
| `dj.diataxis_signals(text, *, path=None)` | deterministic counters, listed below |
| `dj.doc_units(root, paths=None, *, granularity="document"\|"section", globs=None)` | unit id → `{file, line, end_line, heading, sha256, text, signals}` |
| `dj.deterministic_facts(units, *, Q=None)` | `(judge_units, settled_rows, report)` via `jv.facts` |
| `dj.render_doc_state(unit)` | the state text `jv.states` submits, with an untrusted-data frame |
| `dj.load_reference(name)` | text of the vendored `quadrants`, `compass` or `anti-patterns` reference |

`diataxis_signals` keys: `empty`, `line_count`, `word_count`, `heading_count`, `headings`,
`code_blocks`, `shell_blocks`, `ordered_steps`, `table_count`, `imperative_lines`,
`tutorial_cues`, `howto_headings`, `reference_headings`, `explanation_cues`,
`first_person_opinions`, `explicit_quadrant_headings`, `mixed_heading_collision`,
`looks_like_index`, `edge_case`.

`edge_case` is set for the known-risky filenames `readme.md`, `faq.md`, `getting-started.md`,
`getting_started.md`, `quickstart.md` and `troubleshooting.md`.

## Rubrics

Each returns a question mapping suitable for `jv.freeze`, `jv.policy` and `jv.run`. See
[Rubrics](rubrics.md) for every question and label.

| Symbol | Questions |
|---|---|
| `dj.compass_rubric()` | `axis_content`, `axis_context`, `quadrant` |
| `dj.antipattern_rubric(expected_quadrant=None)` | `violation`, `blur_zone`, `severity` |
| `dj.split_plan_rubric()` | `target_quadrant`, `extract_to_new_doc` |
| `dj.doc_drift_rubric()` | `alignment`, `quadrant_fit` |
| `dj.generate_gate_rubric()` | `request_quadrant` |
| `dj.default_policy(Q, *, top=0.7, margin=0.2, band=(0.3, 0.7), spread=0.25)` | a `jv.policy` over every question |

## Post-judge checks

| Symbol | Purpose |
|---|---|
| `dj.compass_consistency(rows, *, min_confidence=0.7)` | list of `{id, reasons, quadrant, expected_quadrant}` for contradictions, errors, low confidence, `mixed`/`insufficient`, `mixed_mode`, unknown provenance |
| `dj.audit_summary(rows, *, min_confidence=0.7)` | `total_rows`, `quadrants`, `other`, `missing_quadrants`, `imbalances`, `violations`, `compass_contradictions`, `unresolved_keys`, `grants_authority` |
| `dj.open_review_inbox(review_dir, manifest, rows, *, Q, policy, question, root=None, keys=None, claim_fn=None)` | create or reopen a durable `jv.review_queue` bound to the frozen spans |
| `dj.export_adjudications(review_dir, out_path, *, Q, root=None)` | write one sorted JSON ledger of a review's recorded decisions |
| `dj.adjudications_status(path, *, Q, root=None)` | read that ledger and report which entries are still current |

Both `audit_summary` and every review status report `grants_authority: False`.

### Adjudication ledgers

`export_adjudications` turns the decisions sitting in a review inbox into one durable JSON document
so they outlive the queue. Each entry records the review item, its unit, the current decision
(`confirmed`, `overturned` or `unresolved`), the fingerprint the decision was made against, every
source range the decision cited, and the rubric qhash. The review block mirrors what
`jv.review_status` reports: `settled`, `complete`, `stale`, `drift` and the policy and manifest
digests. The function raises `ValueError` when the review drifted from the current rubric or policy,
and when no item has a decision yet; it never writes a file in either case.

`adjudications_status` re-reads a ledger and re-hashes each cited source range. An entry expires
when the rubric changed (`stale_rubric`), when it was already stale at export (`stale_source`,
`stale_evidence` or the reported drift reason), or when a source it cited was edited or removed
since export (`stale_source`). Expiry is therefore driven by the source text the decision quoted:
change the document and the decision that relied on it stops counting. The result reports
`current`, `expired`, `undecided`, matching `counts`, and `settled`, which is true only when nothing
expired and the review was settled.

Neither call grants edit authority. A ledger records what a reviewer decided about a document span;
it says nothing about permission to edit that span, and `grants_authority` is always `False` in both
the ledger and the status. `adjudications_status` refuses a ledger that claims otherwise or whose
entries do not match the review identity it was written under.

## Harness calls used in the guides

| Call | Purpose |
|---|---|
| `dj.jv.freeze(Q, path)` | write the rubric, return its question hash |
| `dj.jv.qhash(Q)` | the same hash without writing |
| `dj.jv.policy(Q, bounds)` | a policy from explicit bounds; `dj.default_policy` builds the usual one |
| `dj.jv.states(units, render, *, cap=None, report=None)` | render units into submitted states, recording truncation |
| `dj.jv.extraction(units, states, *, root=".", outcomes=None)` | bind units, states and outcomes to source hashes |
| `dj.jv.run(states, Q, *, intent, concurrency=32, retries=1, timeout=1800, extraction=None)` | judge and return receipt-bound rows |
| `dj.jv.adopt(source, states, Q, *, extraction=None)` | bind externally produced answers to the same states |
| `dj.jv.remaining(states, prior_rows, Q)` | split into `(todo, reused)` so pilot rows are not paid for twice |
| `dj.jv.sample(states, n=60, *, seed=None)` | a reproducible pilot subset |
| `dj.jv.pilot_check(rows, Q, *, max_flag_rate=0.4, max_band_rate=0.4)` | returns a dict whose `verdict` is `proceed`, `use_direct` or `too_small` |
| `dj.jv.flag(rows, rule=None, *, report=None)` | rows needing a source read: errors, incomplete coverage, truncation, unknown provenance |
| `dj.jv.review_questions(path, *, Q, root=None, limit=5)` | `{bindings, open, questions, stale}` bundle of open items with binding fingerprints |
| `dj.jv.adjudicate(path, decisions, *, Q, reviewer, root=None)` | append confirmed, overturned or unresolved decisions |
| `dj.jv.review_status(path, *, Q, root=None)` | settlement, drift and `grants_authority` |

## Return shapes

`doc_units` returns a dict keyed by unit id: a document id is the relative path; a section id is
`<path>::L<line>-<slug>`. Each value carries `file`, `line`, `end_line`, `heading`, `sha256`, `text`
and `signals`.

`markdown_sections` returns a list of section dicts, not one mapping, so iterate it:

```python
[{"key": "L1-helper-api", "level": 1, "heading": "Helper API",
  "line": 1, "end_line": 5, "text": "# Helper API\n..."}, ...]
```

`deterministic_facts` returns `(judge_units, settled_rows, report)` where `report` has
`check_errors`, `settle_errors`, `missing` and `counts` (`units`, `judged`, `settled`,
`check_errors`, `settle_errors`, `missing`).

`jv.run` returns a list subclass carrying `.receipt`: `units`, `ok`, `errors`, `cost`,
`cost_kind`, `billing`, `served_models`, `host_counts`, `qhash` and `elapsed`.

A row carries the question columns from its rubric plus `id`, `model`, `qhash`, `batch_id`,
`judged_at`, `state_sha256`, `coverage_complete` and `provenance_unknown`; an errored row carries
`error` instead of answers.
