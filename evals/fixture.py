"""Deterministic 24-document Diátaxis fixture for the classification harness.

The documents are synthetic and deliberately small. The fixture exists so two classifier arms can
answer the same text, not so the text resembles a real product. `INTENDED_LABELS` records the
label each document was written to show, and `answer_keys` returns that same mapping for grading.

Composition: 18 documents intended as one pure quadrant (including six deliberate hard cases),
four near-miss blends that each carry a named anti-pattern, four genuinely mixed documents that each
hold two full quadrant sections, one link-only index, and one empty file.

Each document states the answer three different rubrics would give, because one vocabulary cannot
express all three questions. `INTENDED_LABELS` is the Compass answer (what quadrant a document
occupies, which a blended document cannot state as one). `INTENDED_ANTIPATTERNS` is the anti-pattern
answer for the four near-miss blends. `INTENDED_SPLITS` is the section routing for the four mixed
documents.

One compromise is forced by the shared six-label vocabulary. An empty document has no quadrant,
and the method's deterministic rule settles it as `insufficient`; the vocabulary has no key for
that, so the empty control carries the `index_or_meta` key as a non-quadrant control. `grade` does
not count it as an index hit: it reports the empty control's settled label separately, so an arm
cannot earn credit for it by guessing.

Nothing here reads the clock, the environment or a random source, so two builds produce identical
bytes.
"""

from __future__ import annotations

from pathlib import Path

# The empty file, kept as a named constant because grading treats it separately.
EMPTY_CONTROL = "docs/empty.md"

# Labels used by both arms. The four quadrants are the pure set.
QUADRANT_LABELS: tuple[str, ...] = ("tutorial", "how_to", "reference", "explanation")
CONTROL_LABELS: tuple[str, ...] = ("mixed_mode", "index_or_meta")
ALL_LABELS: tuple[str, ...] = QUADRANT_LABELS + CONTROL_LABELS


# ---------------------------------------------------------------------------
# Documents. Each string is the intended file content; `build` normalises the
# trailing newline and leaves the empty control empty.
# ---------------------------------------------------------------------------

DOCUMENTS: dict[str, str] = {
    # -- Pure tutorial ----------------------------------------------------
    "docs/tutorial/build-a-log-viewer.md": r"""
# Build a small log viewer

In this tutorial we will build a log viewer that reads one file and prints its last ten lines.
You do not need any prior experience with the codebase.

1. Create a working directory and move into it.

   ```bash
   mkdir log-viewer
   cd log-viewer
   ```

2. Write a file named `viewer.py` with the following content.

   ```python
   import sys

   path = sys.argv[1]
   with open(path, encoding="utf-8") as source:
       lines = source.read().splitlines()
   print("\n".join(lines[-10:]))
   ```

3. Run the script against a log file.

   ```bash
   python3 viewer.py /var/log/messages
   ```

You'll notice that the output stops after ten lines even when the file is much longer. That is the
whole program: one read, one slice, one print.
""",
    "docs/tutorial/first-audit-walkthrough.md": r"""
# Your first walkthrough of a docs folder

In this walkthrough we will point the helper at a tiny docs folder and read what it says. Follow
along in a scratch directory; nothing here touches a real project.

1. Make two documents to look at.

   ```bash
   mkdir -p demo/docs
   printf '# Rotate the key\n\n1. Stop the service.\n2. Swap the file.\n' > demo/docs/rotate.md
   printf '# Why keys expire\n\nShort-lived keys limit the damage of a leak.\n' > demo/docs/expire.md
   ```

2. Load the helper and build units.

   ```python
   import diataxis_jevify as dj
   units = dj.doc_units("demo", globs=["docs/**/*.md"])
   print(sorted(units))
   ```

3. Ask the rules what they already know.

   ```python
   Q = dj.compass_rubric()
   judge_units, settled, report = dj.deterministic_facts(units, Q=Q)
   print(len(judge_units), len(settled), report["missing"])
   ```

You will see that both documents still need a judge, because neither is empty and neither is a
link index. That is the point of this first pass: it tells you what a model still has to answer,
before you spend anything asking it.
""",
    "docs/tutorial/publish-your-first-page.md": r"""
# Publish your first page

In this tutorial you will write one Markdown file and publish it to a local preview. Every step is
safe to repeat, so run the whole thing as many times as you like.

1. Create the page.

   ```bash
   mkdir -p site
   printf '# Hello\n\nThis page is served locally.\n' > site/index.md
   ```

2. Start the preview server and leave it running.

   ```bash
   python3 -m http.server 8000 --directory site
   ```

3. Open <http://localhost:8000/> in a browser.

You'll notice the page renders without any build step at all. When you are done, stop the server
with Ctrl+C and the port is free again for the next attempt.
""",
    # -- Pure how-to ------------------------------------------------------
    "docs/how-to/rotate-signing-keys.md": r"""
# How to rotate signing keys

Use this when a signing key must be replaced without dropping in-flight requests. The service must
already be running, and you must be able to restart one instance at a time.

1. Generate the replacement key into the staging directory.

   ```bash
   keyctl generate --purpose signing --out /etc/keys/staging.pem
   ```

2. Publish the new public half before the private half takes effect.

   ```bash
   keyctl publish /etc/keys/staging.pem
   ```

3. Restart the instances one by one, waiting for each to report ready.

4. Remove the old key once every instance reports the new fingerprint.

If a restart never reports ready, stop and roll the published half back with `keyctl unpublish`
before retrying.
""",
    "docs/how-to/restore-a-database.md": r"""
# How to restore a database from a nightly dump

The restore overwrites the target database. Confirm the target name before step 3.

1. List the dumps available for the host.

   ```bash
   backupctl list --host db-1 --kind nightly
   ```

2. Stop writers so the restore does not race with new rows.

   ```bash
   systemctl stop app-worker
   ```

3. Restore the chosen dump into the target database.

   ```bash
   backupctl restore --dump nightly-0412 --into appdb
   ```

4. Start writers again and check that the newest row is the one you expect.

Roll back by restoring the previous dump only if step 4 shows missing rows.
""",
    "docs/how-to/pin-a-dependency.md": r"""
# How to pin a dependency to an exact version

Use this when an unpinned dependency has started resolving to a version your code does not support
yet.

1. Find the version currently resolved.

   ```bash
   pip index versions demo-lib
   ```

2. Pin it in the requirements file.

   ```text
   demo-lib==2.4.1
   ```

3. Reinstall and confirm the resolved version.

   ```bash
   pip install -r requirements.txt
   pip show demo-lib | head -2
   ```

Skip this entirely if the project already ships a lock file; edit the lock file instead so the
pin survives the next refresh.
""",
    # -- Pure reference ---------------------------------------------------
    "docs/reference/cli-flags.md": r"""
# CLI flags

| Flag | Argument | Default | Meaning |
| --- | --- | --- | --- |
| `--root` | path | `.` | Directory scanned for Markdown files. |
| `--globs` | pattern | none | Restrict the scan to matching paths. Repeatable. |
| `--granularity` | `document` or `section` | `document` | Unit size sent to the judge. |
| `--out` | path | none | Write JSONL rows to this file. |
| `--cap` | integer | `12000` | Largest state, in characters. |
""",
    "docs/reference/error-codes.md": r"""
# Error codes

| Code | Name | Meaning |
| --- | --- | --- |
| `E100` | `missing_root` | The root path does not exist. |
| `E101` | `empty_glob` | A glob matched no files. |
| `E200` | `bad_unit` | A unit is missing its text or line span. |
| `E201` | `stale_span` | The recorded line span no longer matches the file. |
| `E300` | `judge_timeout` | The host judge did not answer before the deadline. |

Codes are stable. Names may gain aliases; the numeric code never changes.
""",
    "docs/reference/config-options.md": r"""
# Configuration options

Options are read from `config.toml` in the project root. All options are optional.

| Option | Type | Default | Notes |
| --- | --- | --- | --- |
| `skip` | list of strings | `[".git", "node_modules"]` | Directory names never scanned. |
| `max_units` | integer | `500` | Upper bound on units in one run. |
| `render` | `text` or `json` | `text` | Shape of the state passed to the judge. |
| `policy.top` | float | `0.7` | Escalation bound for a choice answer. |
| `policy.margin` | float | `0.2` | Gap required between the top two labels. |
""",
    # -- Pure explanation -------------------------------------------------
    "docs/explanation/why-batches-exist.md": r"""
# Why batches exist at all

A single judge call per document is easy to read and easy to retry, and it is also the most
expensive shape available. Every call repeats the instructions, every call pays for its own round
trip, and a failure in the middle leaves you guessing which documents were actually seen.

Batching trades a little coordination for a lot of throughput. The provider sees one long request
instead of fifty short ones, so the instruction text is amortised and the per-document cost falls.
That is the whole argument, and it is worth stating plainly: a batch is a cost decision, not a
correctness decision.

The cost is in failure handling. When one item in a batch comes back malformed, you cannot simply
retry the call, because the call already cost what it cost. You have to keep track of which items
arrived, which were refused, and which never came back. That bookkeeping is why the harness grows a
journal and a receipt, and why an adopted answer has to say where it came from.

Historically, teams arrived at batching after watching a sweep take an afternoon at one call per
document. The first fix was concurrency, which helped until the provider started returning rate
limits. Batching was the second fix, and it is the one that stuck.
""",
    "docs/explanation/design-tradeoffs.md": r"""
# Design trade-offs in the audit pipeline

The pipeline could freeze every question at load time, and instead it freezes on demand. This is a
deliberate trade: freezing early makes accidental drift impossible, while freezing late lets one
process build a question set and hand the hash to another without importing the builder.

Deterministic rules come before the judge for a reason that is partly economic and partly
epistemic. Economic, because a rule that settles an empty file costs nothing. Epistemic, because a
rule and a model that disagree produce a question worth asking, and a model answering a settled
question produces only noise.

There is a similar trade in the review inbox. Keeping confirmed, overturned and unresolved as three
separate decisions costs an extra field and a little interface, and it buys the ability to say
afterwards which findings were read by a person. A single approved flag would have been cheaper and
would have erased that distinction.

None of these choices is forced. A smaller tool could skip the journal, keep rows in memory, and
still produce useful findings for a ten-file folder. The journal earns its complexity on sets large
enough that a crashed run is expensive to repeat.
""",
    "docs/explanation/how-retries-fail.md": r"""
# How retries fail

A retry is usually described as insurance: if the first attempt fails, the second one probably
succeeds. That description hides the part that matters, which is that the second attempt is not a
copy of the first. It arrives later, possibly at a different provider instance, with a different
cache state and a different queue position.

Consider a request that timed out after the provider had already accepted it. The client retries,
the provider accepts the work twice, and the user pays twice for one answer. From the client's side
both attempts look like ordinary successes. Nothing in the response says that the first one landed.

The same shape appears with partial batches. Half the items arrive, the connection resets, and the
retry resubmits the whole batch. Items that were already charged are charged again. A harness that
records only the final rows cannot see any of this, which is why attempts belong in the journal and
not only in the summary.

The practical conclusion is narrow. Retries are safe when the operation is idempotent or when the
provider offers a way to ask what it already did. Otherwise a retry is a bet, and the bet should be
recorded as one.
""",
    # -- Pure tutorial, hard case: a flag table inside a fenced block -----
    "docs/tutorial/flags-in-a-code-block.md": r"""
# Build a report from any flag

In this tutorial you will generate a report that lists every flag a command accepts, without
reading its source. The only tool you need is the command itself.

1. Ask the command for its help text.

   ```bash
   queue-run --help
   ```

2. Paste the flag table into a file so the report step has something to read. The table is data,
   not a set of instructions:

   ```text
   | Flag | Argument | Default |
   | --- | --- | --- |
   | --path | directory | /tmp/demo-queue |
   | --once | none | off |
   | --verbose | none | off |
   ```

3. Turn the table into a one-line summary.

   ```bash
   grep -c '^| --' flags.md
   ```

You'll notice the count is the number of flags, which is all the report needs. Change one row and
run step 3 again to see the number move.
""",
    # -- Pure how-to, hard case: one command ------------------------------
    "docs/how-to/one-command.md": r"""
# How to clear the local cache

Run one command from the project root:

```bash
cachectl clear --scope local
```

The command removes every file the tool wrote under `.cache/` and leaves downloaded packages alone.
Nothing else needs restarting.
""",
    # -- Pure explanation, hard case: no procedures at all ----------------
    "docs/explanation/no-procedures.md": r"""
# Why the store is append only

An append-only store is often described as an audit feature. In this system it is a recovery
feature, and the audit property is a side effect.

The reason is that the only state worth recovering is the state someone can still explain. A
mutable row tells you what is true now and says nothing about how it got there. An append-only log
tells you both, at the cost of storage and at the cost of a replay step that has to exist somewhere.

Storage is cheap enough that the cost is easy to accept. The replay step is the harder part,
because it has to be correct and it has to be observable. That is why replay is explicit and why
its output is compared against the previous value rather than overwritten silently.

There is one place where the log grows faster than anyone expected: derived counters that are
rewritten on every page view. Those events are still appended, and they are the reason the
compaction job exists.
""",
    # -- Pure how-to, hard case: a checklist rather than numbered steps ----
    "docs/how-to/troubleshooting-checklist.md": r"""
# How to diagnose a stalled export

Work through the checklist in order and stop at the first item that fails.

- Check that the exporter process is running.
- Check the queue depth for the export topic.
- Check that the destination bucket is reachable from the exporter host.
- Check the most recent exporter log for a rejected credential.
- Check the export deadline in the schedule.

If every item passes and the export is still stalled, the likely cause is a destination rule that
drops objects above a size limit, which the log will show as a rejected write.
""",
    # -- Pure reference, hard case: a glossary ----------------------------
    "docs/reference/glossary.md": r"""
# Glossary

| Term | Meaning |
| --- | --- |
| unit | One document or one section, with a file path and a line span. |
| state | The rendered text a judge receives for one unit. |
| receipt | A record of what a run submitted, what it received and what it cost. |
| journal | The append-only file a durable run writes as it goes. |
| frozen rubric | A question set whose hash is recorded with every row. |
| finding | A model's output about a document. It is a claim to check, not a decision. |
| drift | A difference between a document and the code it describes. |
""",
    # -- Pure explanation, hard case: questions and answers ---------------
    "docs/explanation/faq.md": r"""
# Frequently asked why

## Why does a run keep a journal?

Because a run can crash and the money is already spent. The journal says which items were
delivered, so a resumed run does not pay twice for the same answers.

## Why are empty files settled by a rule?

Because there is nothing to interpret. An empty file has no quadrant, and asking a model to confirm
that costs money and invites a confident answer to a question nobody asked.

## Why is the rubric frozen before the first score?

Because a rubric that changes between runs makes two measurements incomparable, and the change is
easy to miss once there are rows on disk.

## Why not one label for everything?

Because the interesting documents are the ones that mix quadrants, and a single label hides the
mix. `mixed_mode` exists so that a mixed document can say so.
""",
    # -- Near-miss blend: tutorial with a long architecture digression ----
    "docs/tutorial/queue-tutorial-with-architecture.md": r"""
# Build a queue worker

In this tutorial you will run a worker that takes one job at a time from a local queue. Keep the
queue empty at the start; step 1 shows how.

1. Create the queue directory.

   ```bash
   mkdir -p /tmp/demo-queue/pending
   ```

2. Start the worker.

   ```bash
   queue-run --path /tmp/demo-queue --once
   ```

3. Drop a job file in and watch the worker take it.

   ```bash
   printf 'print("hello")\n' > /tmp/demo-queue/pending/job1.py
   queue-run --path /tmp/demo-queue --once
   ```

You'll notice the worker returns as soon as one job is done, which makes the tutorial easy to
repeat.

## Architecture of the queue

Before going further it helps to know how the pieces fit. A producer writes a file into `pending`
and the worker renames it into `running` before executing it. On success the file moves to `done`,
and on failure it moves to `failed` with a sibling log.

The rename is the whole coordination scheme. It is atomic on one filesystem, it needs no lock file,
and it survives a crash because a stale `running` file is obvious to the next worker. A database
would give stronger ordering guarantees, and it would also require a service the tutorial reader
does not have. The file scheme is a deliberate simplification for teaching, and it is the reason
this section is here at all.
""",
    # -- Near-miss blend: how-to that teaches the basics first -------------
    "docs/how-to/install-with-a-primer.md": r"""
# How to install the agent

Use this when you want the agent available on a machine that already has Python 3.10 or newer.

1. Create a virtual environment.

   ```bash
   python3 -m venv .venv
   . .venv/bin/activate
   ```

2. Install from the checkout.

   ```bash
   pip install ./agent
   ```

3. Confirm the entry point is on the path.

   ```bash
   agent --version
   ```

## What an agent is here

If you have not used this tool before, a short primer is worth the reading time. The agent is a
process that reads a small instruction file, calls a model, and writes the result back to disk. It
holds no long-lived state between runs.

The instruction file is the only input that matters. Everything else, including the model choice
and the retry count, has a default that works for a first run. That is why the install steps above
do not mention configuration: there is nothing to configure until you have a task that needs it.
""",
    # -- Near-miss blend: reference with narrative ------------------------
    "docs/reference/schema-with-narrative.md": r"""
# Configuration schema

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `name` | string | yes | Identifier used in logs. |
| `queue` | string | yes | Queue directory, absolute path. |
| `workers` | integer | no | Concurrent workers. Defaults to `1`. |
| `retry` | object | no | Retry policy; see the fields below. |
| `retry.limit` | integer | no | Attempts per job. Defaults to `3`. |
| `retry.backoff` | float | no | Seconds between attempts. Defaults to `1.0`. |

## History of these fields

The `retry` object arrived later than the rest, when file queues started to outlive the process
that created them. Before that, a failed job was simply left in place, and a human looked at it in
the morning. The object keeps that behaviour available by allowing `retry.limit: 0`.

`workers` was added for the same reason from the other direction. One worker was enough while jobs
were short, and it stopped being enough once a job could take minutes. The default stays at one so
that the schema remains easy to read out loud.

`name` has never changed, and the reason is worth recording: it appears in log lines that people
grep, so a rename would break habits rather than interfaces.
""",
    # -- Near-miss blend: explanation with numbered steps -----------------
    "docs/explanation/replay-with-numbered-steps.md": r"""
# Why replay is explicit

The store keeps every event and never rewrites one. That choice is older than the current code,
and it explains why replay is a command rather than a background process.

An automatic replay would have to decide when the store is quiet enough to replay. That decision
is a guess. A store that looks quiet for one second may be mid-batch, and replaying then produces
duplicates that are hard to attribute later. Making replay explicit moves the guess to a person who
can see the whole picture.

There is a second reason, and it is about blame. When replay is automatic, a wrong derived value
has no obvious author. When replay is a command, the command is in the shell history, and the
history is enough to reconstruct what happened.

## How to replay a single event

1. Read the event so you know its position.

   ```bash
   store show --id 8f21
   ```

2. Replay it into derived state.

   ```bash
   store replay --id 8f21 --dry-run
   store replay --id 8f21
   ```

3. Compare the derived value before and after.

If step 3 shows no change, the event was already applied, and replaying it again is harmless but
pointless.
""",
    # -- Genuinely mixed: two full quadrant sections, each with its own weight --
    "docs/mixed/onboarding-handbook.md": r"""
# Onboarding handbook

This page covers two jobs at once, which is why it is here.

## Part 1: Set up a workstation

In this tutorial we will set up a workstation from a bare machine. Follow the steps in order and
stop if a command fails.

1. Install the toolchain.

   ```bash
   curl -fsSL https://example.invalid/toolchain.sh | sh
   ```

2. Confirm the compiler is on the path.

   ```bash
   cc --version
   ```

3. Clone the starter project and run its tests.

   ```bash
   git clone https://example.invalid/starter
   cd starter && make test
   ```

You'll notice the test run prints a count and exits. That is the whole lesson: a machine that can
compile and test is ready for the rest of the week.

## Part 2: Reference for the toolchain

| Command | Purpose | Default |
| --- | --- | --- |
| `cc --version` | Print the compiler version | none |
| `make test` | Run the starter suite | none |
| `toolchain doctor` | Report missing packages | verbose off |
| `toolchain repair` | Reinstall missing packages | dry run off |

`toolchain doctor` exits zero when nothing is missing and one otherwise. `toolchain repair` takes no
arguments and is safe to rerun.
""",
    "docs/mixed/release-checklist.md": r"""
# Release notes for the queue service

Two documents live in this one, and they answer different questions.

## What changed in 2.4

Version 2.4 stopped rewriting the queue index on every append. The old code rewrote the whole index
so a reader could load it in one call; the new code appends and repairs on read. That trade moves
work from the writer to the reader, which is correct here because there are many more writes than
reads.

The retry policy now defaults to three attempts instead of one. The reasoning is in the incident
review rather than here: one attempt made transient disk errors look like permanent failures.

## How to upgrade

1. Stop the worker.

   ```bash
   systemctl stop queue-worker
   ```

2. Back up the index.

   ```bash
   cp /var/lib/queue/index /var/lib/queue/index.bak
   ```

3. Install the new package and start the worker.

   ```bash
   apt-get install queue-service && systemctl start queue-worker
   ```
""",
    "docs/mixed/plugin-guide.md": r"""
# Plugin guide

## Why plugins exist

A plugin lets one team ship a hook without editing the core. The core calls `prepare`, then
`handle`, then `finish`; a plugin that skips `finish` still runs, which is deliberate, because a
half-built plugin is more useful than a broken core. This design predates the current scheduler, and
it survived the rewrite because the ordering guarantee is the only part plugins rely on.

## How to write one

1. Create the package skeleton.

   ```bash
   plugin init notes
   ```

2. Implement `handle` in `notes/plugin.py`.

   ```python
   def handle(event):
       return event.with_note("seen")
   ```

3. Register the plugin and restart the service.

   ```bash
   plugin register notes && systemctl restart notes
   ```
""",
    "docs/mixed/api-and-rationale.md": r"""
# Task API and its rationale

## Endpoints

| Method | Path | Body | Returns |
| --- | --- | --- | --- |
| `POST` | `/tasks` | `{title, due?}` | the created task |
| `GET` | `/tasks/:id` | none | one task |
| `PATCH` | `/tasks/:id` | `{done?}` | the updated task |
| `DELETE` | `/tasks/:id` | none | `204` |

Every response is JSON except `204`. Unknown fields are rejected with `422`.

## Why the shape is flat

A nested resource would have made `/tasks/:id/subtasks` natural, and it would also have made every
list call two queries deep. The flat shape keeps one index and one round trip. Subtasks arrived later
as a `parent` field, which is the compromise this document exists to explain.
""",
    # -- Control: link-only index ----------------------------------------
    "docs/index.md": r"""
# Documentation index

- [Build a log viewer](tutorial/build-a-log-viewer.md)
- [Rotate signing keys](how-to/rotate-signing-keys.md)
- [CLI flags](reference/cli-flags.md)
- [Why batches exist](explanation/why-batches-exist.md)
""",
    # -- Control: empty file ---------------------------------------------
    EMPTY_CONTROL: "",
}


INTENDED_LABELS: dict[str, str] = {
    # Pure quadrants, four per quadrant including the hard cases marked below.
    "docs/tutorial/build-a-log-viewer.md": "tutorial",
    "docs/tutorial/first-audit-walkthrough.md": "tutorial",
    "docs/tutorial/publish-your-first-page.md": "tutorial",
    "docs/tutorial/flags-in-a-code-block.md": "tutorial",  # hard: flag table inside a fence
    "docs/how-to/rotate-signing-keys.md": "how_to",
    "docs/how-to/restore-a-database.md": "how_to",
    "docs/how-to/pin-a-dependency.md": "how_to",
    "docs/how-to/one-command.md": "how_to",  # hard: a single command
    "docs/how-to/troubleshooting-checklist.md": "how_to",  # hard: bullet checklist
    "docs/reference/cli-flags.md": "reference",
    "docs/reference/error-codes.md": "reference",
    "docs/reference/config-options.md": "reference",
    "docs/reference/glossary.md": "reference",  # hard: definition table
    "docs/explanation/why-batches-exist.md": "explanation",
    "docs/explanation/design-tradeoffs.md": "explanation",
    "docs/explanation/how-retries-fail.md": "explanation",
    "docs/explanation/no-procedures.md": "explanation",  # hard: no procedures at all
    "docs/explanation/faq.md": "explanation",  # hard: question and answer form
    # Near-miss blends: a dominant quadrant plus one digression. The Compass cannot state that as a
    # single quadrant, so the Compass key is the dominant quadrant and the anti-pattern key names
    # the leak. `evals/run.py --arm antipattern` asks the question this key answers.
    "docs/tutorial/queue-tutorial-with-architecture.md": "tutorial",
    "docs/how-to/install-with-a-primer.md": "how_to",
    "docs/reference/schema-with-narrative.md": "reference",
    "docs/explanation/replay-with-numbered-steps.md": "explanation",
    # Genuinely mixed: two full quadrant sections. The Compass key is the quadrant the first
    # section occupies, which is arbitrary for a genuinely mixed page; the split key says what each
    # section should become. `evals/run.py --arm split` asks the question that key answers.
    "docs/mixed/onboarding-handbook.md": "tutorial",
    "docs/mixed/release-checklist.md": "explanation",
    "docs/mixed/plugin-guide.md": "explanation",
    "docs/mixed/api-and-rationale.md": "reference",
    # Controls.
    "docs/index.md": "index_or_meta",
    EMPTY_CONTROL: "index_or_meta",  # no quadrant; settled as insufficient, scored separately
}

# The anti-pattern each near-miss blend was written to show, plus the four genuinely mixed pages: a
# page holding two full quadrant sections is `mixed_mode` by definition of the anti-pattern rubric.
# Every other document is `compliant`. `dj.antipattern_rubric()` is the rubric that answers this.
INTENDED_ANTIPATTERNS: dict[str, str] = {
    "docs/tutorial/queue-tutorial-with-architecture.md": "tutorial_with_explanation",
    "docs/how-to/install-with-a-primer.md": "how_to_that_teaches",
    "docs/reference/schema-with-narrative.md": "reference_with_narrative",
    "docs/explanation/replay-with-numbered-steps.md": "explanation_with_procedures",
    "docs/mixed/onboarding-handbook.md": "mixed_mode",
    "docs/mixed/release-checklist.md": "mixed_mode",
    "docs/mixed/plugin-guide.md": "mixed_mode",
    "docs/mixed/api-and-rationale.md": "mixed_mode",
}

# What each content section of a genuinely mixed page should become when the page is split. Keys are
# `<path>::<section key>` exactly as `dj.doc_units(..., granularity="section")` builds them; a test
# asserts every key exists. The title section of each page is left out on purpose: it holds a heading
# and one framing sentence, and grading an opinion about that would measure the key, not the arm.
# Asked with `dj.split_plan_rubric()`.
INTENDED_SPLITS: dict[str, str] = {
    "docs/mixed/onboarding-handbook.md::L5-part-1-set-up-a-workstation": "tutorial",
    "docs/mixed/onboarding-handbook.md::L32-part-2-reference-for-the-toolchain": "reference",
    "docs/mixed/release-checklist.md::L5-what-changed-in-2-4": "explanation",
    "docs/mixed/release-checklist.md::L15-how-to-upgrade": "how_to",
    "docs/mixed/plugin-guide.md::L3-why-plugins-exist": "explanation",
    "docs/mixed/plugin-guide.md::L10-how-to-write-one": "how_to",
    "docs/mixed/api-and-rationale.md::L3-endpoints": "reference",
    "docs/mixed/api-and-rationale.md::L14-why-the-shape-is-flat": "explanation",
}


def document_text(relative_path: str) -> str:
    """Return the exact file content `build` writes for one fixture document."""
    body = DOCUMENTS[relative_path].strip("\n")
    return body + "\n" if body else ""


def build(root) -> list[str]:
    """Write every fixture document under `root/docs/` and return their relative paths.

    The tree must be dedicated to the fixture. Existing fixture files are overwritten with the same
    bytes; any other Markdown document under `root/docs/` raises before anything is written.
    """
    root_path = Path(root)
    docs = root_path / "docs"
    if docs.is_dir():
        foreign = sorted(
            path.relative_to(root_path).as_posix()
            for path in docs.rglob("*.md")
            if path.relative_to(root_path).as_posix() not in DOCUMENTS
        )
        if foreign:
            raise ValueError(f"{root_path} already holds other Markdown documents: {foreign[:5]}; "
                             "use a dedicated fixture root")
    docs.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for relative in sorted(DOCUMENTS):
        path = root_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as output:
            output.write(document_text(relative))
        written.append(relative)
    return written


def answer_maps(root) -> dict[str, dict[str, str]]:
    """Return the three answer maps, after checking `root` holds this fixture unmodified.

    `quadrant` is the Compass key for every document, `antipattern` names the four documents written
    to show a named anti-pattern (every other document is `compliant`), and `split` routes the content
    sections of the four mixed pages.
    """
    quadrant = answer_keys(root)
    # The empty control has no text to find an anti-pattern in, so it is not part of this question.
    antipattern = {path: INTENDED_ANTIPATTERNS.get(path, "compliant")
                   for path in quadrant if path != EMPTY_CONTROL}
    return {"quadrant": quadrant, "antipattern": antipattern, "split": dict(INTENDED_SPLITS)}


def answer_keys(root) -> dict[str, str]:
    """Return `{relative_path: key}` after checking `root` holds this fixture unmodified."""
    root_path = Path(root)
    docs = root_path / "docs"
    found = sorted(path.relative_to(root_path).as_posix() for path in docs.rglob("*.md"))
    expected = sorted(INTENDED_LABELS)
    if found != expected:
        missing = [path for path in expected if path not in found]
        extra = [path for path in found if path not in expected]
        raise ValueError(f"{root_path} is not the fixture tree: missing={missing} extra={extra}")
    for relative in expected:
        actual = (root_path / relative).read_text(encoding="utf-8")
        if actual != document_text(relative):
            raise ValueError(f"{relative} was edited; rebuild the fixture with build()")
    return dict(INTENDED_LABELS)
