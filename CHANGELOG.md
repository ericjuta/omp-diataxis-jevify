# Changelog

All notable changes to this project are recorded here. Versions follow
[Semantic Versioning](https://semver.org/).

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

[0.3.0]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/ericjuta/omp-diataxis-jevify/releases/tag/v0.1.0
