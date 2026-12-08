# Package layout

`@ericjuta/omp-diataxis-jevify` is a skills-only Oh My Pi plugin. `package.json` carries an `omp`
field; without it the plugin loads nothing and reports no error.

## Files

The tarball holds 23 files. `npm pack --dry-run --json | jq -r '.[0].files[].path'` prints exactly
the set below, and `package.json`'s `files` allow-list is what keeps every other tracked path out.

### Packed files

| Path | Role | Licence |
|---|---|---|
| `package.json` | plugin manifest, `files` allow-list, version | MIT |
| `README.md` | install, usage and the version pin | MIT |
| `CHANGELOG.md` | release history, one `## [version]` heading per release | MIT |
| `LICENSE` | MIT licence for the plugin | MIT |
| `skills/omp-diataxis-jevify/SKILL.md` | the rubric skill: operating modes, method selection, governance | CC-BY-SA-4.0 |
| `skills/omp-diataxis-jevify/reference.md` | on-demand helper API and recipes | CC-BY-SA-4.0 |
| `skills/omp-diataxis-jevify/diataxis_jevify.py` | `dj` helper: inventory, signals, rubrics, checks, review wiring | MIT |
| `skills/omp-diataxis-jevify/jevify.py` | vendored harness `jv` | MIT |
| `skills/omp-diataxis-jevify/evidence.py` | vendored evidence registry | MIT |
| `skills/omp-diataxis-jevify/workflows.py` | vendored prepare/refresh workflows | MIT |
| `skills/omp-diataxis-jevify/references/{quadrants,compass,anti-patterns}.md` | Diátaxis references | CC-BY-SA-4.0 |
| `skills/diataxis/` | unmodified `keithpatton/diataxis-agent-skill`: `SKILL.md` and `references/{quadrants,compass,anti-patterns}.md` | CC-BY-SA-4.0 |
| `vendor/diataxis-agent-skill/` | upstream `LICENSE`, `CITATION.cff`, `README.md`, `UPSTREAM.md` | CC-BY-SA-4.0 |
| `licenses/omp-jevify-LICENSE` | MIT licence for the harness | MIT |
| `licenses/diataxis-agent-skill-LICENSE` | CC-BY-SA-4.0 licence for the vendored skill | CC-BY-SA-4.0 |

### Repo-only, not in the npm package

| Path | Why it stays out |
|---|---|
| `docs/` | this documentation set; read in the repository, not loaded from an installed plugin |
| `evals/` | 28-document labelled fixture, five classifier arms and the grader; a development harness, not a runtime dependency |
| `tests/` | offline suites for the helper, the packaging rules and the vendored copies |
| `setup.sh` | copies both skills into a skills directory, then runs the suite; run from a checkout |
| `.github/` | CI workflow: test matrix, `setup.sh` smoke and pack check |
| `.gitignore` | repository housekeeping |

## Discovery rules the tests enforce

- OMP discovers `<plugin>/skills/<dir>/SKILL.md`; the directory name must equal the front-matter
  `name`, and a description is required.
- `skills/` holds exactly `omp-diataxis-jevify` and `diataxis`.
- Skills must be real directories: a package tarball drops symlinks, so a symlinked skill would
  vanish on install.
- Every tracked file under `skills/`, `vendor/`, `licenses/`, plus `LICENSE` and `README.md`, must
  match the `files` allow-list, or the packed package would omit it.

## Version consistency

The package version, `skills/omp-diataxis-jevify/SKILL.md` `metadata.version`, the install pin in
`README.md` and a `## [version]` heading in `CHANGELOG.md` must all agree. One test fails if any
disagrees, which is why a release bump is done in one commit.

## Upstream provenance

| Component | Source | Pinned at |
|---|---|---|
| Jevify harness | `ericjuta/omp-jevify` | `eba98d7865c842106623f59f0e2d6d91112e8854` |
| Diátaxis agent skill | `keithpatton/diataxis-agent-skill` | `5b095a5e7aebe77ce4af855809123e12d92b9efd` |

The vendored references are copied byte for byte between `skills/diataxis/references/` and
`skills/omp-diataxis-jevify/references/`, and a test asserts they match and that
`dj.load_reference` returns the same bytes.

## Runtime requirements

Python 3.10 or newer, standard library only. Oh My Pi 19.4.0 was used to verify discovery from both
a linked checkout and the packed package. Judgment needs the host's `judge_batch`; everything else
works offline.
