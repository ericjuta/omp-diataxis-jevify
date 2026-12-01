# Classifier measurement harness

This directory measures how the Diátaxis quadrants actually behave on a fixed set of documents. It
answers three questions, because the fixture holds documents written to answer three different ones:

1. Which quadrant does this document occupy? (`plain` vs `rubric`)
2. For a page that reads as one quadrant, does it leak another? (`antipattern`, and
   `antipattern-chained`)
3. What should each section become when a mixed page is divided? (`split`)

Better is not defined by confidence. It is defined by agreement with a label each document was
written to show.

Nothing here grants authority. A row is a finding about a document, never permission to edit one.

## What is in the directory

| File | Purpose |
|---|---|
| `fixture.py` | Builds the 28-document set and returns three answer maps. |
| `run.py` | Runs five arms over the fixture and writes JSONL rows. |
| `grade.py` | Compares rows with the answer map each arm's question asks; no judge, no network. |

## The fixture

`fixture.build(root)` writes 28 small Markdown files under `root/docs/` and writes nothing else.
The content is fixed: no clock, no randomness, no environment. Two builds produce identical bytes.

| Group | Count | What it is for |
|---|---|---|
| Pure quadrants | 18 | Four or five documents per quadrant, each written to sit in exactly one. |
| Hard cases | (inside the pure set) | A tutorial whose only block is a flag table, a how-to that is one command, a how-to that is a checklist, a reference that is a definition table, an explanation with no procedures, an explanation in question-and-answer form. |
| Near-miss blends | 4 | A tutorial with a long architecture digression, a how-to that teaches basics first, a reference with narrative history, an explanation with numbered steps. Each is honest content that leans to one quadrant and leaks another. |
| Genuinely mixed | 4 | Two full quadrant sections each: tutorial + reference, explanation + how-to, explanation + how-to, reference + explanation. |
| Controls | 2 | A link-only index and an empty file. |

Three answer maps, because one vocabulary cannot express all three questions:

- `fixture.INTENDED_LABELS`: the Compass key for every document. A page that leans to one quadrant
  and leaks another is keyed to its dominant quadrant here, because the Compass has no way to say
  "mostly a tutorial".
- `fixture.INTENDED_ANTIPATTERNS`: for the four near-miss blends, the named anti-pattern the leak
  shows; for the four genuinely mixed pages, `mixed_mode`; every other document, `compliant`.
- `fixture.INTENDED_SPLITS`: the destination quadrant of each **content** section of the four mixed
  pages. The title section of each page is deliberately unkeyed: it holds a heading and one framing
  sentence, so grading it would measure the key rather than the arm.

A test asserts every split key names a section id `dj.doc_units` really builds.

One compromise is visible in the Compass map. An empty file has no quadrant, and the method's
deterministic rule settles it as `insufficient`; the six-key vocabulary has no such key, so the
empty control carries `index_or_meta` as a non-quadrant control. `grade.py` does not score it as an
index hit. It reports the empty file separately and says whether the arm answered `insufficient`.

## The arms

| Arm | Question | Rubric |
|---|---|---|
| `plain` | which quadrant | none: one choice question, six labels, no descriptions, no signals |
| `rubric` | which quadrant | `dj.compass_rubric()` through the documented audit path |
| `antipattern` | which anti-pattern | `dj.antipattern_rubric()` with no quadrant declared |
| `antipattern-chained` | which anti-pattern | `dj.antipattern_rubric(expected_quadrant=…)` with the true quadrant supplied |
| `split` | where each section goes | `dj.split_plan_rubric()` over section units of the four mixed pages |

`rubric` follows [Audit a docs folder](../docs/how-to/audit-a-docs-folder.md): `doc_units` at
document granularity, `deterministic_facts` settles what a rule decides, `jv.freeze` records the
question hash, `jv.states` renders each unit, `jv.run` judges the rest.

`antipattern-chained` is **oracle-chained**: it is handed each document's true quadrant from the
answer key, so it measures purity detection alone and is not a run anyone could make on a real docs
folder. The comparison with the unchained arm is the point of having it.

## Run the arms

Every arm needs a host judge, which means an Oh My Pi eval kernel, the same environment the audit
how-to assumes. Importing `run.py` needs no judge, so `--help` works anywhere.

```bash
python3 evals/run.py --help
python3 evals/run.py --arm both --out /tmp/diataxis.jsonl
python3 evals/run.py --arm antipattern --out /tmp/diataxis.jsonl
```

`run.py` builds the fixture into a temporary directory, writes the three answer maps to
`<out>.cases.json`, then appends one JSON line per unit per arm. With no host judge bound it writes
the case file and exits with code 2, saying what is missing; it does not fabricate rows.

| Flag | Meaning |
|---|---|
| `--arm plain\|rubric\|antipattern\|antipattern-chained\|split\|both` | Which arm to run. `both` is the default and runs all five. |
| `--out PATH` | JSONL output path; `.jsonl` is appended when missing. Default `results.jsonl`. |
| `--root PATH` | Fixture root. When omitted the fixture goes to a temporary directory. |

If you are in a kernel that loaded the helper with `%load`, bind the judge once before running:

```python
import diataxis_jevify as dj
dj.bind_host(judge_batch, completion=completion, wait=wait)
```

## Grade the rows

```bash
python3 evals/grade.py /tmp/diataxis.jsonl /tmp/diataxis.jsonl.cases.json
```

Each arm is scored against the map its question asks:

| Column | Meaning |
|---|---|
| `score` | correct answers over the documents that question covers. A document with no row is a miss. |
| `acc` | `score` as a fraction. It describes this fixture, not the classifier in general. |
| quadrant arms | `blends as mixed_mode` counts the four near-miss blends labelled `mixed_mode`; `index` counts the link index; `empty` says whether the empty file was answered `insufficient`. |
| `antipattern` arms | `false flags` counts compliant pages labelled with a named anti-pattern, which is the number that decides whether a sweep is usable; `wrong kind` counts a real blend given a different named anti-pattern. |
| `split` arms | `mis-routed` counts sections sent to the wrong destination. |

Below the table each arm prints intended to predicted, plus each false flag and mis-routed section
by path.

## Measured results

One run, 2026-12-01, from an Oh My Pi eval kernel with `judge_batch` bound via `dj.bind_host(...)`.
Python 3.14.6. Total batch cost of all five arms: about $0.014.

```text
documents: 28   rows: 122

arm                   question        score    acc  notes
antipattern           antipattern      22/27   0.81  4 false flags, 1 wrong anti-pattern
antipattern-chained   antipattern      23/27   0.85  1 false flags, 2 wrong anti-pattern
plain                 quadrant         21/26   0.81  index 1/1; empty not settled
rubric                quadrant         23/26   0.88  index 1/1; empty settled
split                 split             8/8    1.00  0 sections mis-routed
```

What this shows:

- **The split question is the one this tool answers well.** 8 of 8 content sections routed to the
  right destination across four mixed pages, every quadrant represented. Routing a section is a
  concrete question about a span, and that is the shape a model is reliable at.
- **The Compass question barely separates the arms.** 23/26 against 21/26. The rubric arm's advantage
  is the plain arm calling one tutorial a how-to and one explanation a how-to.
- **The chained anti-pattern arm is usable, and the unchained one is not.** Chained: 1 false flag out
  of 18 compliant pages. Unchained: 4 false flags, all four of them tutorials called
  `how_to_that_teaches`, because without a declared quadrant the rubric first guesses the document is
  a how-to and then punishes it for teaching. That is the argument for chaining, measured.
- **Neither anti-pattern arm is reliable on genuinely mixed pages.** Chained got 2 of 4, calling one
  `explanation_with_procedures` and one `reference_with_narrative`. Those are not wild: each page
  really does contain those leaks. But it means the anti-pattern rubric should not be trusted alone
  to decide a page needs splitting; the section-level split rubric is the right instrument.

Caveats that matter:

- 28 synthetic documents cannot estimate accuracy for a real docs folder, and the answer maps are
  this repository's judgment about text it wrote itself.
- The `plain` arm is deliberately weak: a floor, not a fair opponent.
- One shared `clef` model served most rows; a different judge would move these numbers.
- A model confidence number appears in the rows; it is not used here and is not an accuracy claim.

Re-run before citing; the fixture and the judge both change.

## Limits worth stating

- The fixture is written by the same repository that ships the tool, so it encodes this project's
  reading of Diátaxis.
- `antipattern-chained` is oracle-chained by construction and must not be reported as an unassisted
  result.
- The `split` arm covers 8 sections, which is enough to catch a routing failure and nowhere near
  enough to estimate routing accuracy.
