# omp-diataxis-jevify documentation

Find the page that matches what you are doing.

| I want to… | Read |
|---|---|
| Learn the tool by doing one audit | [Your first Diátaxis audit](tutorial/first-audit.md) |
| Check docs against the code they describe | [Check docs for drift](how-to/check-docs-for-drift.md) |
| Audit someone's docs folder, including the quadrants it is missing | [Audit a docs folder](how-to/audit-a-docs-folder.md) |
| Split one document that mixes quadrants | [Split a mixed-mode document](how-to/split-a-mixed-mode-document.md) |
| Know what has actually been measured | [What has actually been measured](../evals/README.md) |
| Install the plugin in Oh My Pi | [Install in Oh My Pi](how-to/install-in-omp.md) |
| Use the skills from Claude Code, Codex or Cursor | [Install for other agents](how-to/install-for-other-agents.md) |
| Run the tests or cut a release | [Run the tests and cut a release](how-to/run-tests-and-cut-a-release.md) |
| Look up a helper function or rubric label | [Helper API](reference/helper.md), [Rubrics](reference/rubrics.md) |
| Know what is in the package | [Package layout](reference/package-layout.md) |
| Understand why the method works this way | [Method before judgment](explanation/method-first.md) |
| See the repository as a picture | [Diagrams](diagrams/README.md) |
| Take the guided tour of the audit path | [Walkthrough](walkthrough/README.md) |
| Run or publish that tour | [Run the walkthrough](how-to/run-the-walkthrough.md) |
| Regenerate the repository pictures | [Regenerate the diagrams](how-to/regenerate-diagrams.md) |

## What this project is

An [Oh My Pi](https://github.com/can1357/oh-my-pi) plugin that ships two skills for
[Diátaxis](https://diataxis.fr) documentation work: `omp-diataxis-jevify`, which applies frozen
rubrics through the vendored [omp-jevify](https://github.com/ericjuta/omp-jevify) harness, and
`diataxis`, an unmodified copy of
[keithpatton/diataxis-agent-skill](https://github.com/keithpatton/diataxis-agent-skill).

One rule governs everything else: a score describes a document, it never authorises an edit.
Every summary and review record from the helper reports `grants_authority: False`.

## How these documents are organised

The set follows the framework the skill enforces:

- **Tutorial** — [Your first Diátaxis audit](tutorial/first-audit.md) takes you through one
  complete audit and expects you to follow along.
- **How-to guides** — task-shaped directions for someone who already knows what they want.
- **Reference** — lookup material: helper signatures, rubric questions and labels, file layout.
- **Explanation** — the reasoning behind the method.

The four-quadrant organisation describes how these documents are written. It is not a quality score
for the set: a tidy quadrant split says nothing about whether the claims still match the code, or
whether a quadrant a reader needs is missing.

Files under `skills/diataxis/` and `vendor/diataxis-agent-skill/` are an unmodified upstream
copy; send changes there to the upstream repository instead.
