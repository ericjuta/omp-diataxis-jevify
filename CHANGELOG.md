# Changelog

All notable changes to this project are recorded here. Versions follow
[Semantic Versioning](https://semver.org/).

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

[0.1.1]: https://github.com/ericjuta/omp-diataxis-jevify/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/ericjuta/omp-diataxis-jevify/releases/tag/v0.1.0
