# Check docs for drift

Documentation drifts when a claim stops matching the code it describes. This guide pairs each
claim with a source span, judges alignment against that span at one snapshot, and checks quadrant
fit at the same time.

## 1. Pick claims a reader could act on

Good claims name a command, flag, default, path or invariant. Vague prose ("it is fast", "works
well") cannot be contradicted and wastes a judgment.

```python
Q = dj.doc_drift_rubric()
dj.jv.freeze(Q, "/tmp/diataxis-drift-q.json")
```

## 2. Pair each claim with its evidence

For each claim, record the documentation span and the code or contract span that decides it:

```python
pairs = [
    {
        "claim": "The plugin needs package.json to carry an \"omp\" field.",
        "doc": {"file": "docs/reference/package-layout.md", "line": 12, "end_line": 16},
        "code": {"file": "package.json", "line": 1, "end_line": 40},
        "text": "CLAIM: ...\nDOC: ...\nCODE: ...",
    },
]
```

Run the deterministic checks first: executable examples, `--help` output, schema tests. Only the
claims those cannot settle belong in a judgment.

## 3. Judge alignment and quadrant fit

```python
states = {pair["claim"][:40]: pair["text"] for pair in pairs}
rows = await dj.jv.run(states, Q, intent="Doc drift for package layout")
```

| `alignment` | Meaning |
|---|---|
| `supported` | the cited code directly supports the claim |
| `contradicted` | the cited code directly contradicts it |
| `stale` | the evidence shows older or removed behaviour |
| `insufficient` | the cited evidence cannot decide it |

`quadrant_fit` reports `pure`, `leaks_other_quadrant` or `insufficient`. A contradiction and a
leak are separate findings; fix them in separate edits.

## 4. Escalate and confirm

Escalate every `contradicted`, `stale`, `insufficient` and `leaks_other_quadrant` row. Read both
cited files before changing either — the code may be wrong, not the document, and that is a
different fix owned by someone else.

## 5. Keep one snapshot

Record the commit the check ran against in the review note. A drift result without a snapshot
cannot be reproduced: the code you cited may already have moved.

Re-run after the doc edit against the same commit, then against the new one if the code changed
too. Do not compare rows from two different snapshots as if they were one measurement.
