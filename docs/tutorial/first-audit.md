# Your first Diátaxis audit

In this tutorial we will audit a small documentation folder, read the findings, and confirm one
in the source. You do not need to know Diátaxis beforehand, and you will not change any file.
Expect it to take about ten minutes.

We will use an Oh My Pi session with the plugin installed. If you have not installed it yet,
stop here and follow [Install in Oh My Pi](../how-to/install-in-omp.md), then come back.

## What you will end up with

A quadrant finding for each document, a count of what is missing from the set, and one flagged
document recorded in a review inbox with your own decision on it.

## 1. Make a folder to audit

Open a terminal and create a folder with two short documents:

```sh
mkdir -p /tmp/diataxis-practice && cd /tmp/diataxis-practice
cat > api.md <<'EOF'
# Widget API

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string | Stable identifier |
| `size` | integer | Pixels |
EOF
cat > deploy.md <<'EOF'
# How to deploy

1. Build the image.
2. Push it to the registry.
3. Restart the service.
EOF
```

You will see two Markdown files, one a table of fields and one a numbered procedure.

## 2. Start the helper

In an Oh My Pi session in that folder, run this in an eval cell:

```python
%load skill://omp-diataxis-jevify/diataxis_jevify.py
```

You will see no output. The helper `dj` and the harness `dj.jv` are now loaded.

If you loaded jevify separately first (two `%load` cells), also run `dj.bind_host(judge_batch)`
so the harness can reach the session's batch judge. The single `%load` above already does it.

## 3. Inventory the folder

```python
units = dj.doc_units(".", granularity="document")
judge_units, settled, report = dj.deterministic_facts(units, Q=dj.compass_rubric())
```

You'll notice a line like `facts: 2 units · 0 settled by rule · 2 to judge`. Both documents need
a judge; nothing was decided by a rule.

## 4. Freeze the rubric and judge

```python
Q = dj.compass_rubric()
dj.jv.freeze(Q, "/tmp/diataxis-practice/compass-q.json")
states = dj.jv.states(judge_units, dj.render_doc_state)
manifest = dj.jv.extraction(judge_units, states, root=".")
rows = await dj.jv.run(
    states, Q,
    intent="First audit practice",
    extraction=manifest,
)
for row in rows:
    print(row["id"], row["axis_content"], row["axis_context"], row["quadrant"])
```

You'll see `api.md` classified as cognition/application/reference: it describes machinery.
`deploy.md` comes back action/application/how_to: it directs work.

## 5. Check the set, not just the files

```python
print(dj.compass_consistency(rows))
print(dj.audit_summary(rows))
```

The consistency list should be empty for these two. The summary shows `tutorial` and
`explanation` as `missing_quadrants` — the set has no lesson and no reasoning page, which is a
property of the folder, not a fault in either file.

Every row is a finding to confirm against the source, not a graded answer. The confidence value is
the judge's own probability for its label; `min_confidence` only sets how much uncertainty is
escalated for a human to read, so raising it flags more rows rather than making labels more correct.

## 6. Confirm one finding in the source

Add a third file that deliberately mixes modes:

```sh
cat > guide.md <<'EOF'
# The complete guide

## What the widget is

The widget emerged from a need to describe sizes without units.

## Deploy it

1. Build.
2. Push.
EOF
```

Re-run step 3 and step 4 with `globs=["*.md"]` on `doc_units`. `guide.md` is flagged `mixed_mode`
by the summary, and appears in `dj.compass_consistency(rows)`.

Now read the flagged span yourself — open the file — and record the decision:

```python
dj.open_review_inbox(
    "/tmp/diataxis-practice/inbox", manifest, rows,
    Q=Q, policy=dj.default_policy(Q), question="quadrant",
    root=".", keys=["guide.md"],
)
asked = dj.jv.review_questions("/tmp/diataxis-practice/inbox", Q=Q, root=".", limit=5)
```

You will see one open item. It is a finding, not permission: `grants_authority` stays false on
every review record, so the next step — actually splitting the file — is a separate decision made
with an explicit instruction.

## What you did

You inventoried a folder, settled nothing by guesswork, judged under a frozen rubric, read the
findings, checked the set for balance, and confirmed one against the source. That is the
whole audit shape; the rest of the reference expands each step.

Next: [Audit a docs folder](../how-to/audit-a-docs-folder.md) for a real repository, or
[Split a mixed-mode document](../how-to/split-a-mixed-mode-document.md) to act on what you found.
