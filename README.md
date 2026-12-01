# omp-diataxis-jevify

An [Oh My Pi](https://github.com/can1357/oh-my-pi) plugin for Diátaxis documentation work: frozen
rubric-based classification and doc-set audits, anti-pattern detection, mixed-mode split planning and
doc-to-code drift review. It ships two skills, `omp-diataxis-jevify` (built on
[ericjuta/omp-jevify](https://github.com/ericjuta/omp-jevify)) and the vendored `diataxis` from
[keithpatton/diataxis-agent-skill](https://github.com/keithpatton/diataxis-agent-skill).

A score describes a document; it never authorises an edit. Every summary and review record from the
helper reports `grants_authority: False`.

## Install

```sh
omp plugin install 'git+https://github.com/ericjuta/omp-diataxis-jevify.git#v0.2.0'
```

Add `--force` to replace an existing installation, or pass a local path to link a checkout. Other
agents (Claude Code, Codex, Cursor) use `sh setup.sh [skills-dir]`.

## Documentation

Start at **[docs/README.md](docs/README.md)**. It routes by job:

| I want to… | Read |
|---|---|
| Learn by doing one audit | [docs/tutorial/first-audit.md](docs/tutorial/first-audit.md) |
| Install, audit, split, check drift, release | [docs/how-to/](docs/how-to/) |
| Look up the helper or a rubric | [docs/reference/helper.md](docs/reference/helper.md), [docs/reference/rubrics.md](docs/reference/rubrics.md) |
| Understand the method | [docs/explanation/method-first.md](docs/explanation/method-first.md) |
| See the repository as a picture | [docs/diagrams/](docs/diagrams/) |
| Take the guided tour | [docs/walkthrough/](docs/walkthrough/) |

## Tests

Python 3.10 or newer, standard library only:

```sh
python3 -m unittest discover -s tests -v
```

## Licence and attribution

MIT for the plugin and helper; CC-BY-SA-4.0 for the Diátaxis-derived skill documents, rubrics and
references. The Diátaxis framework is by Daniele Procida ([diataxis.fr](https://diataxis.fr)); the
vendored agent skill is by Keith Patton. See `LICENSE`, `licenses/` and
[docs/reference/package-layout.md](docs/reference/package-layout.md) for which file falls under which
licence and the exact upstream commits.

## Contributing

Issues and pull requests are welcome at https://github.com/ericjuta/omp-diataxis-jevify. Run the test
suite before opening one. `skills/diataxis/` and `vendor/diataxis-agent-skill/` are an unmodified
upstream copy: send changes to them upstream instead.
