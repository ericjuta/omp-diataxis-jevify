# Method before judgment

Why this plugin settles what a rule can decide, judges the rest under a frozen rubric, and refuses
to turn any of it into permission to edit.

## A score is not a proof

A language model asked "is this a tutorial?" will answer, and the answer will sound authoritative. It
may also be wrong, may change between runs, and may disagree with itself about which axis it just
picked. The Compass has two axes and four quadrants; those are related by a fixed table, so an
answer that names `tutorial` while reporting `cognition` on the first axis is internally
contradictory no matter how confident it sounds.

The plugin treats that as a deterministically checkable fact. `dj.compass_consistency` re-derives
the required quadrant from the two axes and escalates any row that names a different one, along with
rows that are low-confidence, errored, `mixed_mode` or of unknown provenance. A finding that survives
that check has earned more trust than a bare label, and even then it is a claim to verify, not a
conclusion to act on.

## What a confidence number is not

The confidence on a row is the judge's own probability for the label it just picked, not a calibrated
accuracy figure. `evals/` holds a 28-document labelled fixture and scores five arms against it, and
that is the only place this repository compares a label with an intended one; the numbers estimate
nothing about a real docs folder, and no threshold turns a probability into a quality claim. What
holds without a run are the deterministic properties: source hashes, line spans, coverage of the set,
and the frozen state digests that bind a row to its input.

So report findings with the evidence that supports them, the span a reader can open and the signal
they can check. Never present a confidence number as if it were accuracy, and never sort documents
by it as though the order meant quality.

## Freezing makes comparisons mean something

If the rubric wording changes between a pilot and a sweep, the rows are answers to different
questions. `jv.freeze` writes the wording and returns a hash; every row carries it; `jv.remaining`
reuses a row only when the hash and the state digest both match. Without that, a "re-run" quietly
mixes two measurements and reports the average as if it were one.

The same logic governs thresholds. `dj.default_policy` sets the escalation bounds before any score
is seen. Tuning them afterwards, once you know which rows you wanted flagged, produces an audit that
measures your preferences rather than the documents.

## Rules first, judges second

Many Diátaxis questions have structural answers. An empty file has no quadrant. A file that is a
list of links is an index. A heading that announces "Architecture" next to one that announces "How
to deploy" is a mixed mode. `deterministic_facts` settles those without a model call, and
`diataxis_signals` exposes the same evidence so a human can see why a unit left the queue.

This ordering matters for cost and for honesty. Paying a judge to reproduce a rule wastes money; it
also invites disagreement with a rule that was never in question. What is left for the judge is
genuinely interpretive: is this paragraph teaching or directing, and for a learner or for someone at
work?

There is a third option the method prefers over judging when the judge is unreliable. If a pilot
returns too many uncertain or flagged answers, `pilot_check` says `use_direct`: read the documents,
or write the script that decides them. That is not a failure of the rubric; it is the rubric telling
you it does not fit this material at this granularity.

## Receipts bind answers to sources

Each run returns rows carrying a receipt: how many units, how many errored, which model served the
answers, what the batch cost, and the question hash. Each state carries a digest, and each unit
carries a SHA-256 of its source file and its exact line span. Together those let a reader ask
whether the finding they are looking at came from the text in front of them, under the rubric they
think was used, without re-running anything.

When a real host cannot supply a judge at all, `jv.adopt` binds answers produced elsewhere to the
same states and the same manifest. The provenance fields then say the served model is unknown — which
is true — instead of inventing a run that did not happen.

## Confirmation is not authorisation

The review inbox is where a model finding becomes a recorded decision. An agent that has read the
full source span can mark the finding `confirmed`, `overturned` or `unresolved`, citing the exact
range. This is valuable: it separates "the rubric flagged this" from "a person looked and agreed".

It is deliberately not authority. Every summary and status reports `grants_authority: False`. A
confirmed mixed-mode document is a fact about the document; splitting it is an edit, with its own
risks, its own diff and its own need for an explicit instruction. Conflating the two is how an audit
tool becomes an unsupervised rewriter, and how a classifier's mistake becomes a deleted paragraph.

## Refusal is a success

Sometimes the honest answer is that a document cannot be given one quadrant without inventing or
destroying content — a changelog, a licence notice, a table of file sizes. `insufficient` and
`split_further` are real outcomes, and leaving such a document alone with a written reason is a
better result than a manufactured split. Treating refusal as failure is what produces documentation
that satisfies a rubric and serves no reader.

## What this means in practice

- Run the deterministic checks; read what they settle rather than judging it again.
- Freeze the rubric and the policy before seeing any score.
- Pilot, and believe the pilot when it says the judge is not the right tool.
- Read every flagged span before reporting a conclusion.
- Keep the receipt with the claim.
- Treat every confirmation as a finding, never as permission.
