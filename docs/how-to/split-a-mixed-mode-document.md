# Split a mixed-mode document

A document that carries more than one Diátaxis quadrant cannot be fixed by editing sentences. It
has to be divided. This guide produces a confirmed section-by-section split plan and moves prose
only after the plan is agreed.

This is an edit task, so it needs an explicit instruction to change files. An audit finding does
not authorise it.

## 1. Confirm the document is mixed

Section granularity is what makes a split possible; document granularity only tells you the file
is mixed.

```python
units = dj.doc_units(".", paths=["docs/guide.md"], granularity="section")
for key, unit in units.items():
    sig = unit["signals"]
    print(key, sig["headings"][:1], "steps=", sig["ordered_steps"], "tables=", sig["table_count"])
```

Check `diataxis_signals(...)["mixed_heading_collision"]` on the whole document as well: it fires
when headings announce two or more quadrants (for example "Architecture" and "How to deploy").

## 2. Route every section

```python
Q = dj.split_plan_rubric()
dj.jv.freeze(Q, "/tmp/diataxis-split-q.json")
states = dj.jv.states(units, dj.render_doc_state)
manifest = dj.jv.extraction(units, states, root=".")
rows = await dj.jv.run(states, Q, intent="Section routing for guide.md", extraction=manifest)
```

Each row gives `target_quadrant` and `extract_to_new_doc`:

| `target_quadrant` | Destination |
|---|---|
| `tutorial` | a lesson that walks a beginner through the task |
| `how_to` | directions for a competent reader with a goal |
| `reference` | austere description of the machinery |
| `explanation` | discussion of why and how the pieces relate |
| `keep_as_index` | stays as a short router with links out |
| `split_further` | the section itself mixes quadrants; split at paragraph level |
| `insufficient` | too little context on its own; read the neighbouring sections |

Treat any `insufficient` or `split_further` row as unfinished. Read the source range in
`unit["line"]..unit["end_line"]` before assigning it by hand.

## 3. Present the plan before moving anything

Write the plan down as a table: source section, target document, and what cross-links are needed
in both directions. A plan that leaves a section with no destination is not a plan.

Get agreement on that table. Only then move prose — into new single-quadrant files, each with its
own heading, with the original reduced to a `keep_as_index` router.

## 4. Prove the split

Re-inventory the same paths and re-run the same frozen rubric hash:

```python
after = dj.doc_units(".", paths=["docs/guide.md", "docs/deploy.md"], granularity="section")
```

The router should now route as `keep_as_index` and each new file should match one quadrant.
`dj.audit_summary(rows)` over the new set should show the quadrant you were missing no longer in
`missing_quadrants`.

## Refusal is a valid outcome

If a section cannot be given one quadrant without inventing content — a changelog entry, a licence
notice, a table of file sizes — leave it where it is and say why. Refusing to split is a successful
result; a manufactured split is not.
