# Changelog

All notable changes to this project are recorded here. Versions follow
[Semantic Versioning](https://semver.org/).

## [0.3.4] - 2026-12-20

### Fixed

- `%load skill://omp-diataxis-jevify/diataxis_jevify.py` now exposes `dj.DEFAULT_SKIP_DIRS` on the
  `dj` namespace mirror, matching the documented helper API.
- `docs/tutorial/first-audit.md` step 6 now prints the open review item and records a real
  `jv.adjudicate` decision with the required `reviewer`, so the tutorial reaches its stated goal.
- `docs/reference/helper.md` and `docs/how-to/audit-a-docs-folder.md` describe `jv.pilot_check` as
  returning a dict whose `verdict` is `proceed`, `use_direct` or `too_small`, and describe the
  subset manifest accurately.
- `docs/how-to/install-for-other-agents.md` distinguishes the vendored skill copy under
  `skills/diataxis/` from the provenance files under `vendor/diataxis-agent-skill/`.
- `tests/test_omp_plugin.py` now also checks the install pin in
  `docs/how-to/install-in-omp.md`.

## [0.3.3] - 2026-12-08

### Changed

- Two index pages no longer carry runnable procedure. `docs/diagrams/README.md` and
  `docs/walkthrough/README.md` are routers again; their regeneration and reader instructions moved
  into `docs/how-to/regenerate-diagrams.md` and `docs/how-to/run-the-walkthrough.md`, which the
  `docs/README.md` table now routes to.
- `docs/reference/package-layout.md` separates packed files from repo-only paths. The old table listed
  `docs/`, `tests/`, `evals/`, `setup.sh` and `.github/` as if they shipped; the packed table now
  matches `npm pack --dry-run --json` exactly (23 files).
- `docs/reference/helper.md` words `markdown_sections` as returning a list, names
  `deterministic_facts`' first value `judge_units` (matching the guides and `evals/`), and states the
  `doc_units`, `review_questions` and `report["counts"]` shapes its prose only implied. The
  `diataxis_jevify.py` docstring now uses the same name.

## [0.3.2] - 2026-12-01

### Added

- The repository map now shows the `evals/` harness, drawn into the stored isodia project at
  revision 12 with `edit_diagram` so every other tile stayed where it was. Only the repository map
  changed; the audit path, docs tree and evidence chain re-rendered byte-identical.
- `docs/diagrams/README.md` names the commit the pictures describe, so a reader can see how far the
  tree has moved since the render, and its regeneration section now prescribes `edit_diagram` with
  `add_item` plus `connect` and `export_project standalone:false` instead of the REST export, which
  embeds icon artwork.

### Changed

- `docs/walkthrough/omp-diataxis-jevify-onboarding-v1.json` was re-prepared from the updated model,
  so the published tour carries the same four views and seven steps with the `evals/` node present.

## [0.3.1] - 2026-12-01

### Fixed

- The audit how-to and `reference.md` recipe failed as written: `jv.remaining()` narrows the states,
  and `jv.run` refuses an extraction manifest whose state IDs do not match the states it is handed,
  with `extraction does not match the submitted states or source`. Both now build a second manifest
  for the sweep subset, and the review inbox binds to the sweep rows rather than to the combined list,
  which has no receipt of its own.
- Docs claimed the single `%load` wires the session's `judge_batch`. It cannot: the harness is a
  module and cannot see the session namespace, so the tutorial, `SKILL.md` and `reference.md` now call
  `dj.bind_host(judge_batch, completion=completion, wait=wait)` after loading.
- The tutorial said the consistency list would be empty for two clean documents. Every row on a stock
  host carries `provenance_unknown`, so the list is never empty; the text now says that and reads the
  remaining reasons. `missing_quadrants` counts only labels above `min_confidence`, which the tutorial
  and README now state instead of presenting it as a verdict on the folder.
- `evals/README.md` and `run.py` described `--arm both` as `plain` plus `rubric`; it runs all five
  arms, and is the default.

### Changed

- `docs/explanation/method-first.md` said nothing in the repository measures a quadrant label against
  an intent. `evals/` does exactly that on a 28-document fixture, so the paragraph now says which
  claim the numbers do and do not support.
- `docs/reference/rubrics.md` said an empty file settles every question. It settles choice and bool
  questions only, so a rubric carrying a score question (`antipattern_rubric`) still judges an empty
  unit and names it in `report["missing"]`.
- `docs/diagrams/README.md` counted seven how-to guides; there are six.
  `docs/reference/package-layout.md` lists `evals/`.

## [0.3.0] - 2026-12-01

### Added

- `evals/`: a fixed 28-document fixture and five arms (`plain`, `rubric`, `antipattern`,
  `antipattern-chained`, `split`) with a grader that scores each arm against the answer map its
  question asks. First run recorded in `evals/README.md`.
- `dj.export_adjudications()` and `dj.adjudications_status()`: review decisions export to a JSON
  ledger that expires when a cited source or the rubric changes. Ledgers never grant edit authority.

### Changed

- Documentation calls a model label a finding, not a verdict, and states that a model probability is
  not accuracy. The README leads with the two properties that have ground truth (drift and quadrant
  coverage); quadrant classification is described as a lint.
- CI runs Python 3.10 and 3.14 on Linux only; macOS was dropped from the matrix.

## [0.2.0] - 2026-12-01

### Added

- An onboarding documentation set under `docs/`: a tutorial, how-to guides for installs, audits,
  mixed-mode splits, drift checks and releases, reference pages for the helper, rubrics and package
  layout, and an explanation of the method. The root README is now a router into it.
- `dj.bind_host()` so a session that loads `jevify.py` and `diataxis_jevify.py` in separate cells can
  give the harness the kernel's `judge_batch`, `completion` and `wait`; without it the first sweep
  failed with `judge submission failed: 'judge_batch'`.
- Isometric diagrams of the repository, audit path, documentation tree and evidence chain in
  `docs/diagrams/`, plus a publishable isodia walkthrough in `docs/walkthrough/`.

## [0.1.1] - 2026-12-01

### Changed

- The README installs the plugin over public `git+https`, and the "other agents" install uses
  a plain `git clone`.

### Fixed

- `setup.sh` no longer copies Python bytecode (`__pycache__`) into installed skills.

### Added

- GitHub Actions CI: tests on Python 3.10 and 3.14 on Linux and 3.14 on macOS, a `setup.sh` install
  smoke test, and a check that the packed package contains both skills.
- A test that keeps the package version, skill metadata, README install pin and changelog in
  step.

## [0.1.0] - 2026-12-01

### Added

- Oh My Pi plugin manifest (`package.json` with an `omp` field). `omp plugin install` discovers
  the `omp-diataxis-jevify` and `diataxis` skills from `skills/`.
- `omp-diataxis-jevify` skill: rubric-first Diátaxis classification, doc-set audits,
  anti-pattern detection, mixed-mode split planning and doc-to-code drift review, built on
  [omp-jevify](https://github.com/ericjuta/omp-jevify).
- Unmodified vendored copy of
  [keithpatton/diataxis-agent-skill](https://github.com/keithpatton/diataxis-agent-skill) at
  `5b095a5e`.

[0.3.4]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.3.3...v0.3.4
[0.3.3]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/ericjuta/omp-diataxis-jevify/releases/tag/v0.1.0
