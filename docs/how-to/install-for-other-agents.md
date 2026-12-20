# Install for other agents

Claude Code, Codex, Cursor and any other agent that reads `SKILL.md` folders can use the same two
skills. `setup.sh` copies them into a skills directory, replacing earlier copies, then runs the
test suite.

## Install to the default location

```sh
git clone https://github.com/ericjuta/omp-diataxis-jevify.git
sh omp-diataxis-jevify/setup.sh
```

The skills land in `~/.agents/skills/omp-diataxis-jevify` and `~/.agents/skills/diataxis`.
`setup.sh` removes Python bytecode left by an earlier test run, so the installed copy carries only
skill files.

## Install somewhere else

Pass the target directory as the first argument:

```sh
sh omp-diataxis-jevify/setup.sh .claude/skills
sh omp-diataxis-jevify/setup.sh .codex/skills
sh omp-diataxis-jevify/setup.sh .cursor/skills
```

## Use the helper outside Oh My Pi

`diataxis_jevify.py` needs only the Python standard library. Import it directly:

```python
import sys
sys.path.insert(0, "/path/to/omp-diataxis-jevify/skills/omp-diataxis-jevify")
import diataxis_jevify as dj
jv = dj.jv
```

Inventory, signal extraction, rubric construction, `jv.freeze`, `jv.extraction`, `jv.policy`,
`jv.adopt`, `jv.flag`, `dj.compass_consistency`, `dj.audit_summary` and the durable review queue
all work offline. Judgment needs either the host's `judge_batch` (Oh My Pi) or answers you bind
yourself with `jv.adopt`; see [Helper API](../reference/helper.md).

For a doc set of ten short documents or fewer, reading them directly and applying the vendored
checklists is usually faster than wiring a judge.

## Keep the vendored copy unmodified

`skills/diataxis/` holds the vendored skill copy from `keithpatton/diataxis-agent-skill` at commit
`5b095a5e`; `vendor/diataxis-agent-skill/` holds its provenance files (`LICENSE`, `CITATION.cff`,
`README.md`, `UPSTREAM.md`). The four references under `skills/omp-diataxis-jevify/references/`
must stay byte-identical to `skills/diataxis/references/`; a test asserts that. Send changes to the
upstream repository rather than editing them here.
