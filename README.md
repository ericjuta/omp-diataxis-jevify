# omp-diataxis-jevify

A Diátaxis rubric-oriented documentation auditing, classification, restructuring, and drift
skill derived from [ericjuta/omp-jevify](https://github.com/ericjuta/omp-jevify/tree/main/skills/jevify)
and vendoring [keithpatton/diataxis-agent-skill](https://github.com/keithpatton/diataxis-agent-skill)
unchanged.

## What this repo contains

| Path | Role | Upstream & License |
|---|---|---|
| `skills/omp-diataxis-jevify/` | Diátaxis rubric-first Jevify skill (`SKILL.md`, `reference.md`, `diataxis_jevify.py`, vendored `jevify.py`/`evidence.py`/`workflows.py`, and vendored Diátaxis references) | Derived from `ericjuta/omp-jevify` (`eba98d78`, MIT) + `keithpatton/diataxis-agent-skill` (`5b095a5e`, CC-BY-SA-4.0) |
| `vendor/diataxis-agent-skill/` | Unmodified vendored copy of `keithpatton/diataxis-agent-skill` (`diataxis/SKILL.md`, `diataxis/references/*.md`, `LICENSE`, `CITATION.cff`, `README.md`) | `https://github.com/keithpatton/diataxis-agent-skill` @ `5b095a5e7aebe77ce4af855809123e12d92b9efd` (CC-BY-SA-4.0) |
| `tests/test_diataxis_jevify.py` | Offline verification suite covering inventory, fence-aware section splitting, deterministic signals, all 5 frozen rubrics, Compass consistency checks, doc-set balance reporting, durable review inbox drift, and vendor integrity | MIT |
| `setup.sh` | Idempotent installer copying both `omp-diataxis-jevify` and vendored `diataxis` into `~/.agents/skills/` (or a target directory) and running the test suite | MIT |

## Quick install

```sh
gh repo clone ericjuta/omp-diataxis-jevify /tmp/omp-diataxis-jevify
sh /tmp/omp-diataxis-jevify/setup.sh
```

To install into a specific skills directory (for example `.claude/skills`, `.codex/skills`,
or `.cursor/skills`):

```sh
sh /tmp/omp-diataxis-jevify/setup.sh .claude/skills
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

Requires Python 3.10+ (standard library only, zero external packages):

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
- See `LICENSE` for the component license notice.
