# omp-diataxis-jevify

An [Oh My Pi](https://github.com/can1357/oh-my-pi) plugin for Diátaxis rubric-oriented
documentation auditing, classification, restructuring, and drift review. It ships two skills,
`omp-diataxis-jevify` and the vendored `diataxis`. The rubric skill is derived from
[ericjuta/omp-jevify](https://github.com/ericjuta/omp-jevify/tree/main/skills/jevify), and the
plugin vendors [keithpatton/diataxis-agent-skill](https://github.com/keithpatton/diataxis-agent-skill)
unchanged.

## What this repo contains

| Path | Role | Upstream & License |
|---|---|---|
| `skills/omp-diataxis-jevify/` | Diátaxis rubric-first Jevify skill (`SKILL.md`, `reference.md`, `diataxis_jevify.py`, vendored `jevify.py`/`evidence.py`/`workflows.py`, and vendored Diátaxis references) | Derived from `ericjuta/omp-jevify` (`eba98d78`, MIT) + `keithpatton/diataxis-agent-skill` (`5b095a5e`, CC-BY-SA-4.0) |
| `skills/diataxis/` + `vendor/diataxis-agent-skill/` | Unmodified vendored copy of `keithpatton/diataxis-agent-skill`: the upstream `diataxis/` skill (`SKILL.md`, `references/*.md`) at `skills/diataxis/` so OMP discovers it, and `LICENSE`, `CITATION.cff`, `README.md`, `UPSTREAM.md` in `vendor/diataxis-agent-skill/` | `https://github.com/keithpatton/diataxis-agent-skill` @ `5b095a5e7aebe77ce4af855809123e12d92b9efd` (CC-BY-SA-4.0) |
| `tests/test_diataxis_jevify.py` | Offline verification suite covering inventory, fence-aware section splitting, deterministic signals, all 5 frozen rubrics, Compass consistency checks, doc-set balance reporting, durable review inbox drift, and vendor integrity | MIT |
| `package.json` | Oh My Pi plugin manifest (`omp` field); OMP discovers both skills from `skills/` | MIT |
| `tests/test_omp_plugin.py` | Plugin packaging checks: manifest, skill layout and frontmatter, no symlinked skills, packed files | MIT |
| `.github/workflows/ci.yml` | CI: tests on Python 3.10 and 3.14 on Linux and 3.14 on macOS, `setup.sh` install smoke, and a packed-package check | MIT |
| `CHANGELOG.md` | Release notes | MIT |
| `setup.sh` | Idempotent installer copying both `omp-diataxis-jevify` and vendored `diataxis` into `~/.agents/skills/` (or a target directory) and running the test suite | MIT |

## Install in Oh My Pi

```sh
omp plugin install 'git+https://github.com/ericjuta/omp-diataxis-jevify.git#v0.1.1'
```

Add `--force` to replace an existing installation. To work on a local checkout, run
`omp plugin install /path/to/omp-diataxis-jevify` instead; it links the directory, so edits apply
to new sessions without reinstalling.

The plugin ships skills only, so it needs no OMP SDK peer dependency. Verified with OMP 19.4.0:
both skills are discovered from a linked checkout and from the packed package. Start a new OMP
session afterwards, then:

- Ask for the job ("audit this docs folder against Diátaxis", "split this mixed how-to") and
  the model picks a skill from its description.
- Or type `/skill:omp-diataxis-jevify` or `/skill:diataxis` to inject one directly.
- Load the helpers in an eval cell with `%load skill://omp-diataxis-jevify/diataxis_jevify.py`.

## Install for other agents

Claude Code, Codex, Cursor and other agents that read `SKILL.md` folders can use the same two
skills. `setup.sh` copies them into `~/.agents/skills/` by default, replacing any earlier copy,
and then runs the test suite:

```sh
git clone https://github.com/ericjuta/omp-diataxis-jevify.git
sh omp-diataxis-jevify/setup.sh
```

Pass a skills directory to install somewhere else, for example `.claude/skills`,
`.codex/skills` or `.cursor/skills`:

```sh
sh omp-diataxis-jevify/setup.sh .claude/skills
```

## Method-first workflow

1. **Inventory and settle deterministic facts first:** `dj.doc_units(root)` +
   `dj.deterministic_facts(units, Q=Q)` discover every Markdown file/section with exact line spans
   and SHA-256 hashes, settling empty files and link-only indexes without model calls.
2. **Read small doc sets directly:** For small documentation sets, apply the vendored
   Diátaxis Compass and Anti-Patterns checklists directly.
3. **Run frozen Diátaxis rubrics for larger sweeps:**
   - `dj.compass_rubric()` (two-axis Action/Cognition x Acquisition/Application + quadrant)
   - `dj.antipattern_rubric(expected_quadrant=...)` (5 named Diátaxis anti-patterns + blur zones)
   - `dj.split_plan_rubric()` (section-level routing for mixed-mode splits)
   - `dj.doc_drift_rubric()` (code/contract alignment + quadrant fit)
   - `dj.generate_gate_rubric()` (Generate Mode Policy + Refusal-as-Success gate)
4. **Verify invariants and confirm in source:** Run `dj.compass_consistency(rows)` and
   `dj.audit_summary(rows)`, inspect every flagged/mixed/contradicted source span in full,
   and record decisions in a durable review inbox (`dj.open_review_inbox` + `jv.adjudicate`).
   Scores and review records never grant edit or deletion authority (`grants_authority: False`).

## Running tests

Requires Python 3.10 or newer and the standard library only; there are no packages to install:

```sh
python3 -m unittest discover -s tests -v
```

## Attribution and licensing

- **Diátaxis framework:** Created by Daniele Procida ([diataxis.fr](https://diataxis.fr),
  [evildmp/diataxis-documentation-framework](https://github.com/evildmp/diataxis-documentation-framework)),
  licensed under CC-BY-SA-4.0.
- **Vendored Diátaxis Agent Skill:** Created by Keith Patton
  ([keithpatton/diataxis-agent-skill](https://github.com/keithpatton/diataxis-agent-skill)
  at commit `5b095a5e7aebe77ce4af855809123e12d92b9efd`), licensed under CC-BY-SA-4.0
  (`licenses/diataxis-agent-skill-LICENSE`).
- **Jevify harness:** Adapted from Eric Juta's
  [omp-jevify](https://github.com/ericjuta/omp-jevify) at commit
  `eba98d7865c842106623f59f0e2d6d91112e8854`, licensed under the MIT License
  (`licenses/omp-jevify-LICENSE`).
- See `LICENSE` for which files fall under which license.

## Contributing

Issues and pull requests are welcome at
https://github.com/ericjuta/omp-diataxis-jevify. Run the test suite before opening a pull
request. Files under `skills/diataxis/` and `vendor/diataxis-agent-skill/` are an unmodified
upstream copy: send changes to them to
[keithpatton/diataxis-agent-skill](https://github.com/keithpatton/diataxis-agent-skill) instead.
