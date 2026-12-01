# Classifier measurement harness

This directory measures how the Diátaxis quadrant classifier actually behaves on a fixed set of
documents. It answers one question: does the rubric arm, with its Compass wording and deterministic
pre-checks, label documents better than one bare choice question with no rubric at all? Better is
not defined by confidence. It is defined by agreement with a label each document was written to
show.

Nothing here grants authority. A row is a finding about a document, never permission to edit one.

## What is in the directory

| File | Purpose |
|---|---|
| `fixture.py` | Builds the 24-document set and returns the answer key for each document. |
| `run.py` | Runs the `plain` and `rubric` arms over the fixture and writes JSONL rows. |
| `grade.py` | Compares rows with the answer keys; no judge, no network. |

## The fixture

`fixture.build(root)` writes 24 small Markdown files under `root/docs/` and writes nothing else.
The content is fixed: no clock, no randomness, no environment. Two builds produce identical bytes.

| Group | Count | What it is for |
|---|---|---|
| Pure quadrants | 18 | Four or five documents per quadrant, each written to sit in exactly one. |
| Hard cases | (inside the pure set) | A tutorial whose only block is a flag table, a how-to that is one command, a how-to that is a checklist, a reference that is a definition table, an explanation with no procedures, an explanation in question-and-answer form. |
| Near-miss blends | 4 | A tutorial with a long architecture digression, a how-to that teaches basics first, a reference with narrative history, an explanation with numbered steps. Each is honest content that spans two quadrants. |
| Controls | 2 | A link-only index and an empty file. |

`fixture.INTENDED_LABELS` is the designed label of every document, keyed by relative path, and
`fixture.answer_keys(root)` returns the same mapping after checking the tree is unmodified. The
six keys are `tutorial`, `how_to`, `reference`, `explanation`, `mixed_mode` and `index_or_meta`.

One compromise is visible in the answer key. An empty file has no quadrant, and the method's
deterministic rule settles it as `insufficient`; the six-key vocabulary has no such key, so the
empty control carries `index_or_meta` as a non-quadrant control. `grade.py` does not score it as an
index hit. It reports the empty file separately and says whether the arm answered `insufficient`.

## The two arms

Both arms see the same 24 documents and answer a single choice question with the six labels.

`plain` sends each document as its own state, with one choice question: classify this document into
one Diátaxis quadrant, with the six labels and no per-label descriptions. No rubric wording, no
Compass axes, no deterministic pre-checks, no rendered signal line. This is the baseline: what a
judge does when asked the question and nothing else.

`rubric` follows [Audit a docs folder](../docs/how-to/audit-a-docs-folder.md):

1. `dj.doc_units(root, globs=["docs/**/*.md"], granularity="document")` builds span-bound units.
2. `dj.compass_rubric()` builds the two-axis Compass rubric plus the quadrant question.
3. `dj.deterministic_facts(units, Q=Q)` settles the empty file as `insufficient` and the link index
   as `index_or_meta` without a model call.
4. `dj.jv.freeze(Q, ...)` records the question hash before any score is seen, so every row carries
   the wording it answered.
5. `dj.jv.states(judge_units, dj.render_doc_state)` renders each remaining unit with its file,
   heading, deterministic signals and the text marked as untrusted data.
6. `dj.jv.run(states, Q, intent="Diataxis sweep")` judges the rest in one sweep.

Rows from `rubric` therefore include the two rule-settled rows, marked `settled_by: rule`.

## Run both arms

Both arms need a host judge, which means an Oh My Pi eval kernel, the same environment the audit
how-to assumes. Importing `run.py` needs no judge, so `--help` works anywhere.

```bash
python3 evals/run.py --help
python3 evals/run.py --arm both --out /tmp/diataxis.jsonl
```

`run.py` builds the fixture into a temporary directory, writes the answer keys to
`/tmp/diataxis.jsonl.cases.json`, then appends one JSON line per document per arm to
`/tmp/diataxis.jsonl`. It also writes `/tmp/diataxis.jsonl.questions.json` (the frozen rubric hash
for the `rubric` arm) and `/tmp/diataxis.jsonl.receipt.json` (the run receipt).

Flags:

| Flag | Meaning |
|---|---|
| `--arm plain`, `--arm rubric`, `--arm both` | Which arm to run. Default `both`. |
| `--out PATH` | JSONL output path; `.jsonl` is appended when missing. Default `results.jsonl` in the current directory. |
| `--root PATH` | Fixture root. When omitted the fixture goes to a temporary directory. |

With no host judge bound, `run.py` writes the case file and exits with code 2, saying what is
missing; it does not fabricate rows.

If you are in a kernel that loaded the helper with `%load`, bind the judge once before running:

```python
import diataxis_jevify as dj
dj.bind_host(judge_batch, completion=completion, wait=wait)
```

## Grade the rows

```bash
python3 evals/grade.py /tmp/diataxis.jsonl /tmp/diataxis.jsonl.cases.json
```

`grade.py` reads two local files and prints a table with this shape:

```text
arm            pure    acc    mixed   index  insuff   other  missing  empty
plain          <hits>/18  <acc>  <hits>/4  <hits>/1  <count>  <count>  <count>  settled|not settled
rubric         <hits>/18  <acc>  <hits>/4  <hits>/1  <count>  <count>  <count>  settled|not settled
```

The angle brackets are placeholders, not figures. See [Measured results](#measured-results).

Column meanings:

| Column | Meaning |
|---|---|
| `pure` | Correct answers over the pure-quadrant documents, always 18 for this fixture. A document with no row counts as a miss. |
| `acc` | `pure` as a fraction. It describes this fixture, not the classifier in general. |
| `mixed` | How many of the 4 near-miss blends were labelled `mixed_mode`. |
| `index` | How many of the 1 link-only index documents were labelled `index_or_meta`. |
| `insuff` | Answers of `insufficient` outside the empty control. Each is also counted as a miss in `pure`, `mixed` or `index`. |
| `other` | Answers outside the six keys. Each is also counted as a miss. |
| `missing` | Documents with no row at all. Each counts as a miss. |
| `empty` | The empty control. `settled` means the arm answered `insufficient`; `not settled` means it did not. Excluded from every other column. |

Below the table, each arm prints a confusion table: intended label to predicted label, with counts.
An answer outside the six keys appears there as-is and counts as a miss.

`grade(rows_path, cases_path)` returns the same numbers as a dict, for use from a kernel or a test.

## Measured results

One run, 2026-12-01, from an Oh My Pi eval kernel with `judge_batch` bound via `dj.bind_host(...)`.
Python 3.14.6, served model `cloudflare-workers-ai/clef` for every row. Cost: plain $0.0022,
rubric $0.0056. The fixture was built once into a scratch directory and both arms ran over it:

```text
documents: 24   rows: 48

arm            pure    acc    mixed   index  insuff   other  missing  empty
plain         17/18   0.94      1/4     1/1       0       0        0  not settled
rubric        18/18   1.00      0/4     1/1       0       0        0  settled
```

What this does and does not show:

- On this fixture all 18 pure documents were labelled correctly by the rubric arm, and 17 of 18 by
  the plain arm. The plain arm's single miss was the tutorial walkthrough, labelled `how_to`: the
  text is a sequence of numbered steps with shell blocks, and without a rubric the difference
  between a lesson and a task procedure is exactly what a bare question does not have.
- The empty control is the only difference the deterministic layer makes on this fixture. It is a
  rule, not a judgment, and it is worth one document.
- **The rubric arm labelled all four near-miss blends by their dominant quadrant**: `tutorial`,
  `how_to`, `reference` and `explanation`, never `mixed_mode`. So did the plain arm, for three of
  them. Since the answer key calls those four `mixed_mode` purely because they were written to
  blend, the honest reading is that both arms said "this reads as a tutorial with a digression",
  which is a defensible answer, and the key is one opinion about four synthetic documents.
- 24 synthetic documents cannot estimate accuracy for a real docs folder, and the answer key is
  this repository's judgment. Treat the table as a wiring proof and a floor, not a quality claim.

Re-run it before citing it; the fixture and the judge both change.

## Limits worth stating

- 24 documents are enough to expose a gap between arms and nowhere near enough to estimate
  accuracy for a real docs folder.
- The answer key is this repository's judgment about synthetic text, not a ground truth.
- The `plain` arm is deliberately weak. It is a floor, not a fair opponent.
- A model confidence number appears in the rows; it is not used here and is not an accuracy claim.
