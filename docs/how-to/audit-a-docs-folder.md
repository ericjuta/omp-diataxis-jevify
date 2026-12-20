# Audit a docs folder

This guide runs a full Diátaxis audit over a documentation set and produces findings you can act
on. It assumes you have used the helper at least once; the
[tutorial](../tutorial/first-audit.md) covers the mechanics.

Choose one tab of work: classification (which quadrant) or anti-patterns (is the document clean
inside its quadrant). Do not run both rubrics in one sweep — the question hashes differ and the
rows will not combine.

## Decide the scope

Pick the files before you look at any finding:

```python
units = dj.doc_units(".", globs=["docs/**/*.md", "README.md"], granularity="document")
```

Use `granularity="section"` when documents are long or you expect mixed modes. Section units carry
1-based line spans, so a flagged key names an exact range to read.

## Settle the deterministic cases

```python
Q = dj.compass_rubric()
judge_units, settled_rows, report = dj.deterministic_facts(units, Q=Q)
```

Empty files and pure link indexes leave the queue here without a model call. Read `report["missing"]`
if it is non-empty: it names units a question cannot be answered on.

## Freeze and pilot

```python
dj.jv.freeze(Q, "/tmp/diataxis-compass-q.json")
policy = dj.default_policy(Q)
sample = dj.jv.sample(judge_units, n=min(10, len(judge_units)))
```

Judge the sample, then let the harness decide whether a full sweep is worth paying for:

```python
pilot_states = dj.jv.states(sample, dj.render_doc_state)
pilot_rows = await dj.jv.run(pilot_states, Q, intent="Diataxis pilot")
print(dj.jv.pilot_check(pilot_rows, Q))
```

The dict's `verdict` is one of:

- `proceed` — the rubric fits the pilot. Run the rest.
- `use_direct` — flag, band or catch-all rate is above 40%. Read the documents yourself or switch
  granularity instead of paying for a sweep.
- `too_small` — fewer than ten answered units; a pilot cannot decide.

## Sweep the remaining units

Submit only the states you have not already judged, and build a manifest for that subset:

```python
states = dj.jv.states(judge_units, dj.render_doc_state, report=report)
todo, reused = dj.jv.remaining(states, pilot_rows, Q)
# A run checks its manifest against the states it is handed, so the subset needs its own manifest.
todo_units = {uid: judge_units[uid] for uid in todo}
todo_manifest = dj.jv.extraction(todo_units, todo, outcomes=report, root=".")
new_rows = await dj.jv.run(todo, Q, intent="Diataxis sweep", extraction=todo_manifest)
rows = list(reused) + list(new_rows) + settled_rows
```

Combining the pilot rows with the sweep is a splice of two runs under the same frozen hash. Say so
in the report; do not present it as one run. The combined list has no receipt of its own, so a review
inbox binds to the run that produced the rows it names — `new_rows` with `todo_manifest` — not to the
combined list.

## Verify invariants, then read

```python
print(dj.jv.flag(new_rows, report=report))
print(dj.compass_consistency(rows))
print(dj.audit_summary(rows))
```

`compass_consistency` escalates axis-vs-quadrant contradictions, low confidence, errors,
`mixed_mode`, `insufficient` and unknown provenance. `audit_summary` keeps those keys in
`unresolved_keys` and reports `missing_quadrants` and `imbalances` over pure rows only. Neither is
a compliance statement until you have read the flagged spans.

Both checks accept `min_confidence`. Treat it as an escalation knob for uncertainty, not a quality
score: raising it sends more rows to a human. Each row is a finding to confirm against the source,
and the confidence it carries is the judge's own probability for its label.

## Record decisions

```python
flagged = [r["id"] for r in dj.jv.flag(new_rows, report=report) if "error" not in r]
dj.open_review_inbox(
    "/tmp/diataxis-inbox", todo_manifest, new_rows,
    Q=Q, policy=policy, question="quadrant", root=".", keys=flagged,
)
```

Adjudicate only after reading the excerpt shown by `dj.jv.review_questions`, and expect
`grants_authority: False` on the status. An audit finishes with recorded findings; edits are a
separate, explicitly granted task.

## When the audit is the wrong tool

- Fewer than ten short documents: read them directly against
  `dj.load_reference("quadrants")` and `dj.load_reference("anti-patterns")`.
- A rule already decides the question (extension, heading presence, link-only body): write the
  check instead and let `deterministic_facts` settle it.
- The set is one obviously mixed file: go straight to
  [Split a mixed-mode document](split-a-mixed-mode-document.md).
