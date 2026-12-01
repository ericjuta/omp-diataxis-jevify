"""Run four classifier arms over the deterministic fixture and write one JSONL row per unit.

Three questions are asked, because the fixture holds documents written to answer three different
ones.

`plain`       one choice question (the four quadrants plus `mixed_mode` and `index_or_meta`), no
              rubric text, no criteria descriptions, no deterministic pre-checks.
`rubric`      the Compass rubric from `dj.compass_rubric()`, judged the way
              `docs/how-to/audit-a-docs-folder.md` describes: `doc_units` at document granularity,
              `deterministic_facts` settles what a rule decides, `jv.freeze` records the hash,
              `jv.states` renders each unit, `jv.run` judges the rest.
`antipattern` `dj.antipattern_rubric()` over the same document units, with no declared quadrant: for
              a page that reads as one quadrant, which named anti-pattern does its digression show.
              This is the rubric used without its `expected_quadrant` argument, which is not how
              `SKILL.md` says to chain it, and the comparison with the next arm is the point.
`antipattern-chained`
              the same rubric given each document's true quadrant as `expected_quadrant`, which
              isolates "does this page leak another quadrant" from "did it read the quadrant right".
              The true quadrant comes from the answer key, so this arm is oracle-chained by design
              and is not a run you could make on a real docs folder.
`split`       `dj.split_plan_rubric()` over section units of the mixed pages: what each section
              should become when the page is divided.

`grade.py` compares the rows with the fixture's three intent maps.

`--out` also gets `<out>.cases.json` (the answer keys) and, for the rubric arm,
`<out>.questions.json` and `<out>.receipt.json`.

Run `python3 evals/run.py --help` without a host judge: importing this module touches no judge.
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
import sys
import tempfile

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "omp-diataxis-jevify"
if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

try:  # `python3 evals/run.py` has evals/ on sys.path; `import evals.run` does not.
    from . import fixture
except ImportError:
    import fixture  # type: ignore[no-redef]

import diataxis_jevify as dj  # noqa: E402

ARMS = ("plain", "rubric", "antipattern", "antipattern-chained", "split")
PLAIN_INTENT = "Diataxis plain classification"
RUBRIC_INTENT = "Diataxis sweep"
ANTIPATTERN_INTENT = "Diataxis anti-pattern sweep"
ANTIPATTERN_CHAINED_INTENT = "Diataxis anti-pattern sweep, quadrant declared"
SPLIT_INTENT = "Diataxis split routing"


def plain_question() -> dict:
    """One choice question: the six labels, named but not described, and no rubric wording."""
    return {
        "quadrant": dj.jv.choice(
            "Classify this document into one Diátaxis quadrant.",
            **{label: label for label in fixture.ALL_LABELS},
        )
    }


def _jevify_module():
    return sys.modules.get(dj.jv.__module__)


def host_available() -> bool:
    """True when a host judge callable is bound where `jv.run` looks for it."""
    module = _jevify_module()
    return module is not None and callable(getattr(module, "judge_batch", None))


def _document_paths(root: Path) -> list[str]:
    return sorted(path.relative_to(root).as_posix() for path in (root / "docs").rglob("*.md"))


def _read_documents(root: Path) -> dict[str, str]:
    return {
        relative: (root / relative).read_text(encoding="utf-8")
        for relative in _document_paths(root)
    }


def _dropped_rows(documents: dict[str, str], kept: dict[str, str]) -> list[dict]:
    """One honest error row per document the harness refused to submit (empty text)."""
    return [
        {"id": relative, "error": "empty state; not submitted", "quadrant": None}
        for relative in documents
        if relative not in kept
    ]


async def run_plain(root: Path) -> list[dict]:
    documents = _read_documents(root)
    report: dict = {}
    states = dj.jv.states(documents, None, report=report)
    rows = await dj.jv.run(states, plain_question(), intent=PLAIN_INTENT)
    return list(rows) + _dropped_rows(documents, states)


async def run_rubric(root: Path, out: Path) -> list[dict]:
    """The audit path: rubric text, frozen hash, deterministic settlement, then one sweep."""
    units = dj.doc_units(root, globs=["docs/**/*.md"], granularity="document")
    Q = dj.compass_rubric()
    judge_units, settled_rows, report = dj.deterministic_facts(units, Q=Q)
    # Freeze before any score is seen, so the hash on every row names this wording.
    dj.jv.freeze(Q, str(out) + ".questions.json")
    states = dj.jv.states(judge_units, dj.render_doc_state, report=report)
    new_rows = await dj.jv.run(states, Q, intent=RUBRIC_INTENT,
                               receipt_path=str(out) + ".receipt.json")
    rows = list(settled_rows) + list(new_rows)
    # The audit how-to verifies invariants before reading: print what the rules prove here.
    flagged = dj.compass_consistency(rows)
    summary = dj.audit_summary(rows)
    print(f"rubric invariants: {len(flagged)} flagged by compass_consistency; "
          f"missing_quadrants={summary['missing_quadrants']} over pure rows only")
    return rows


def _mixed_paths() -> list[str]:
    """Documents the fixture wrote to hold two full quadrant sections."""
    return sorted(path for path in fixture.DOCUMENTS if path.startswith("docs/mixed/"))


async def run_antipattern(root: Path) -> list[dict]:
    """Document units judged for which named anti-pattern each one shows."""
    units = dj.doc_units(root, globs=["docs/**/*.md"], granularity="document")
    Q = dj.antipattern_rubric()
    judge_units, settled_rows, report = dj.deterministic_facts(units, Q=Q)
    dj.jv.freeze(Q, str(root / "antipattern.questions.json"))
    states = dj.jv.states(judge_units, dj.render_doc_state, report=report)
    new_rows = await dj.jv.run(states, Q, intent=ANTIPATTERN_INTENT)
    return list(settled_rows) + list(new_rows)


async def run_antipattern_chained(root: Path) -> list[dict]:
    """The anti-pattern rubric with `expected_quadrant` declared from the answer key.

    Oracle-chained on purpose: the fixture's true quadrant is not prediction, so this measures purity
    detection alone. `docs/reference/rubrics.md` says to pass `expected_quadrant` once the role is
    agreed, and this is that usage.
    """
    units = dj.doc_units(root, globs=["docs/**/*.md"], granularity="document")
    keys = fixture.answer_keys(root)
    rows: list[dict] = []
    by_expected: dict[str, dict] = {}
    undeclared: dict[str, dict] = {}
    for path, unit in units.items():
        expected = keys.get(path)
        if expected in fixture.QUADRANT_LABELS:
            by_expected.setdefault(expected, {})[path] = unit
        else:
            # An index has no quadrant to declare, so it is judged the way the unchained arm judges
            # it. Skipping it would score the arm's bookkeeping instead of its answer.
            undeclared[path] = unit
    by_expected["(none)"] = undeclared
    for expected, chosen in sorted(by_expected.items()):
        if not chosen:
            continue
        if expected == "(none)":
            Q = dj.antipattern_rubric()
        else:
            Q = dj.antipattern_rubric(expected_quadrant=expected)
        judge_units, settled_rows, report = dj.deterministic_facts(chosen, Q=Q)
        dj.jv.freeze(Q, str(root / f"antipattern-{expected}.questions.json"))
        states = dj.jv.states(judge_units, dj.render_doc_state, report=report)
        judged = await dj.jv.run(states, Q, intent=f"{ANTIPATTERN_CHAINED_INTENT}: {expected}")
        rows.extend(settled_rows)
        rows.extend(judged)
    return rows


async def run_split(root: Path) -> list[dict]:
    """Section units of the mixed pages, routed to a destination quadrant."""
    paths = _mixed_paths()
    units = dj.doc_units(root, paths=paths, granularity="section")
    Q = dj.split_plan_rubric()
    judge_units, settled_rows, report = dj.deterministic_facts(units, Q=Q)
    dj.jv.freeze(Q, str(root / "split.questions.json"))
    states = dj.jv.states(judge_units, dj.render_doc_state, report=report)
    new_rows = await dj.jv.run(states, Q, intent=SPLIT_INTENT)
    return list(settled_rows) + list(new_rows)


def _write_rows(out: Path, arm: str, rows: list[dict]) -> None:
    with open(out, "a", encoding="utf-8", newline="\n") as sink:
        for row in rows:
            identifier = row.get("id")
            record = {**row, "arm": arm, "file": identifier, "id": identifier}
            sink.write(json.dumps(record, sort_keys=True, ensure_ascii=False, default=str) + "\n")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the Diátaxis classifier arms over the fixed fixture.")
    parser.add_argument("--arm", choices=(*ARMS, "both"), default="both",
                        help="which arm to run (default: both, meaning every arm)")
    parser.add_argument("--out", default="results.jsonl",
                        help="JSONL path for one row per document per arm (default: results.jsonl)")
    parser.add_argument("--root", default=None,
                        help="fixture root; built into a temporary directory when omitted")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out = Path(args.out)
    if out.suffix != ".jsonl":
        out = out.with_name(out.name + ".jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    selected = list(ARMS) if args.arm == "both" else [args.arm]

    temporary = None
    if args.root is None:
        temporary = tempfile.TemporaryDirectory(prefix="diataxis-fixture-")
        root = Path(temporary.name)
        fixture.build(root)
        print(f"fixture: built into {root}")
    else:
        root = Path(args.root)
        fixture.build(root)
        print(f"fixture: built into {root}")

    keys = fixture.answer_maps(root)
    cases_path = Path(str(out) + ".cases.json")
    with open(cases_path, "w", encoding="utf-8", newline="\n") as sink:
        json.dump(keys, sink, indent=2, sort_keys=True, ensure_ascii=False)
        sink.write("\n")
    print(f"cases: {len(keys['quadrant'])} documents, {len(keys['antipattern'])} anti-pattern keys, "
          f"{len(keys['split'])} sections written to {cases_path}")

    if not host_available():
        print("no host judge bound: run this inside an Oh My Pi eval kernel with judge_batch, or "
              "bind one with dj.bind_host(judge_batch, completion=completion, wait=wait)",
              file=sys.stderr)
        if temporary is not None:
            temporary.cleanup()
        return 2

    if out.exists():
        out.unlink()
    for arm in selected:
        runner = {"plain": run_plain, "rubric": run_rubric, "antipattern": run_antipattern,
                  "antipattern-chained": run_antipattern_chained, "split": run_split}[arm]
        rows = asyncio.run(runner(root) if arm != "rubric" else runner(root, out))
        _write_rows(out, arm, rows)
        print(f"{arm}: {len(rows)} rows")

    print(f"rows: {out}")
    print(f"grade: python3 evals/grade.py {out} {cases_path}")
    if temporary is not None:
        temporary.cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
