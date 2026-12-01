"""Grade the rows `evals/run.py` writes against the fixture's three intent maps.

No network and no judge: this reads two local files.

The fixture holds documents written to answer three different questions, so there are three answer
maps and each arm is scored against the one its question asks:

| Arm | Question its rows answer | Answer map |
|---|---|---|
| `plain`, `rubric` | which quadrant this document occupies | `quadrant` |
| `antipattern` | which named anti-pattern this page's digression shows | `antipattern` |
| `split` | what each section should become when the page is divided | `split` |

`grade(rows_path, cases_path)` returns a dict with one entry per arm under `arms`:

- `quadrant` arms report `pure` (accuracy over documents keyed to a quadrant), `blended` (how many
  near-miss blends came back `mixed_mode`), `controls`, and the empty control separately.
- `antipattern` arms report `accuracy` over the four documents written to show an anti-pattern, and
  `false_flags` (compliant documents labelled with a named anti-pattern), which is the number that
  decides whether the sweep is usable at all.
- `split` arms report `accuracy` over the routed sections.

Under ~20 units per question, as here, the question also needs a `summary` of what it measured, so
the report says plainly that it is not an accuracy estimate.
"""

from __future__ import annotations

import argparse
import json

try:  # `python3 evals/grade.py` has evals/ on sys.path; `import evals.grade` does not.
    from . import fixture
except ImportError:
    import fixture  # type: ignore[no-redef]

PURE = frozenset(fixture.QUADRANT_LABELS)
NOT_A_LABEL = "(none)"
EMPTY_SETTLED = "insufficient"

# Which answer map each arm's rows are scored against, and which field carries its answer.
ARM_INTENT: dict[str, tuple[str, str]] = {
    "plain": ("quadrant", "quadrant"),
    "rubric": ("quadrant", "quadrant"),
    "antipattern": ("antipattern", "violation"),
    "antipattern-chained": ("antipattern", "violation"),
    "split": ("split", "target_quadrant"),
}

ANTIPATTERN_LABELS = ("compliant",) + tuple(fixture.INTENDED_ANTIPATTERNS.values())


def _label(row: dict, column: str) -> str | None:
    """The answer in `row` for `column`: a flat field, or a nested `answers` entry."""
    value = row.get(column)
    if value is None:
        answers = row.get("answers")
        if isinstance(answers, dict):
            entry = answers.get(column)
            if isinstance(entry, dict):
                value = entry.get("choice")
            elif isinstance(entry, str):
                value = entry
    return str(value) if value is not None else None


def load_rows(rows_path) -> list[dict]:
    rows: list[dict] = []
    with open(rows_path, encoding="utf-8") as source:
        for number, line in enumerate(source, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{rows_path}:{number}: not JSON ({error})") from error
            if not isinstance(row, dict):
                raise ValueError(f"{rows_path}:{number}: row is not an object")
            rows.append(row)
    return rows


def load_cases(cases_path) -> dict[str, dict[str, str]]:
    with open(cases_path, encoding="utf-8") as source:
        cases = json.load(source)
    if not isinstance(cases, dict) or not cases:
        raise ValueError(f"{cases_path}: expected a nonempty mapping")
    for name in ("quadrant", "antipattern", "split"):
        if name not in cases:
            raise ValueError(f"{cases_path}: missing answer map {name!r}")
    for name, mapping in cases.items():
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError(f"{cases_path}: answer map {name!r} is empty or not a mapping")
    return cases


def _answers(rows: list[dict], column: str) -> dict[str, str | None]:
    answers: dict[str, str | None] = {}
    for row in rows:
        identifier = row.get("file") or row.get("id")
        if identifier is None:
            raise ValueError(f"row without a file: {row}")
        if identifier in answers:
            raise ValueError(f"more than one row for {identifier}")
        answers[str(identifier)] = _label(row, column)
    return answers


def _grade_quadrant(rows: list[dict], cases: dict[str, str]) -> dict:
    answers = _answers(rows, "quadrant")
    pure_total = pure_correct = 0
    by_quadrant = {label: {"total": 0, "correct": 0} for label in fixture.QUADRANT_LABELS}
    blended_total = blended_correct = 0
    control_total = control_correct = 0
    insufficient = missing = unknown = 0
    empty_control = None
    confusion: dict[str, dict[str, int]] = {}

    for path in sorted(cases):
        intended = cases[path]
        predicted = answers.get(path)
        if path == fixture.EMPTY_CONTROL:
            empty_control = {
                "predicted": predicted,
                "settled": EMPTY_SETTLED,
                "matches_settled": predicted == EMPTY_SETTLED,
            }
            continue
        bucket = confusion.setdefault(intended, {})
        bucket[predicted or NOT_A_LABEL] = bucket.get(predicted or NOT_A_LABEL, 0) + 1
        if predicted is None:
            missing += 1
        elif predicted == "insufficient":
            insufficient += 1
        elif predicted not in fixture.ALL_LABELS:
            unknown += 1
        if intended in PURE:
            pure_total += 1
            by_quadrant[intended]["total"] += 1
            if predicted == intended:
                pure_correct += 1
                by_quadrant[intended]["correct"] += 1
        elif intended == "mixed_mode":
            blended_total += 1
            if predicted == "mixed_mode":
                blended_correct += 1
        elif intended == "index_or_meta":
            control_total += 1
            if predicted == "index_or_meta":
                control_correct += 1

    return {
        "question": "which quadrant this document occupies",
        "rows": len(rows),
        "pure": {"total": pure_total, "correct": pure_correct,
                 "accuracy": round(pure_correct / pure_total, 4) if pure_total else None,
                 "by_quadrant": by_quadrant},
        "blended": {"total": blended_total, "correct": blended_correct},
        "controls": {"total": control_total, "correct": control_correct},
        "insufficient": insufficient,
        "unknown_labels": unknown,
        "missing": missing,
        "empty_control": empty_control,
        "confusion": confusion,
    }


def _grade_antipattern(rows: list[dict], cases: dict[str, str]) -> dict:
    answers = _answers(rows, "violation")
    total = correct = 0
    false_flags: list[str] = []
    wrong_kind: list[str] = []
    confusion: dict[str, dict[str, int]] = {}
    for path in sorted(cases):
        intended = cases[path]
        predicted = answers.get(path)
        bucket = confusion.setdefault(intended, {})
        bucket[predicted or NOT_A_LABEL] = bucket.get(predicted or NOT_A_LABEL, 0) + 1
        total += 1
        if predicted == intended:
            correct += 1
        elif intended == "compliant" and predicted not in (None, "compliant", "insufficient"):
            false_flags.append(path)
        elif intended != "compliant" and predicted not in (None, "compliant", "insufficient"):
            wrong_kind.append(path)
    return {
        "question": "which named anti-pattern this page's digression shows",
        "rows": len(rows),
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total, 4) if total else None,
        "false_flags": sorted(false_flags),
        "wrong_kind": sorted(wrong_kind),
        "confusion": confusion,
    }


def _grade_split(rows: list[dict], cases: dict[str, str]) -> dict:
    answers = _answers(rows, "target_quadrant")
    total = correct = 0
    confusion: dict[str, dict[str, int]] = {}
    wrong: list[str] = []
    for key in sorted(cases):
        intended = cases[key]
        predicted = answers.get(key)
        bucket = confusion.setdefault(intended, {})
        bucket[predicted or NOT_A_LABEL] = bucket.get(predicted or NOT_A_LABEL, 0) + 1
        total += 1
        if predicted == intended:
            correct += 1
        else:
            wrong.append(f"{key} intended={intended} got={predicted}")
    return {
        "question": "what each section should become when the page is divided",
        "rows": len(rows),
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total, 4) if total else None,
        "wrong": wrong,
        "confusion": confusion,
    }


GRADERS = {"quadrant": _grade_quadrant, "antipattern": _grade_antipattern, "split": _grade_split}


def grade(rows_path, cases_path) -> dict:
    """Return per-arm counts for the rows at `rows_path` against the maps at `cases_path`."""
    cases = load_cases(cases_path)
    rows = load_rows(rows_path)
    arms: list[str] = []
    for row in rows:
        arm = row.get("arm")
        if not isinstance(arm, str) or not arm:
            raise ValueError(f"row without an arm: {row.get('file') or row}")
        if arm not in arms:
            arms.append(arm)
    unknown_arms = [arm for arm in arms if arm not in ARM_INTENT]
    if unknown_arms:
        raise ValueError(f"unknown arm(s) {unknown_arms}; expected one of {sorted(ARM_INTENT)}")
    return {
        "rows": str(rows_path),
        "row_count": len(rows),
        "cases": str(cases_path),
        "documents": len(cases["quadrant"]),
        "arms": {
            arm: GRADERS[ARM_INTENT[arm][0]](
                [row for row in rows if row.get("arm") == arm], cases[ARM_INTENT[arm][0]]
            ) | {"arm": arm, "answers": ARM_INTENT[arm][0]}
            for arm in sorted(arms)
        },
    }


def _fmt(fraction: dict) -> str:
    return f"{fraction['correct']}/{fraction['total']}"


def render(report: dict) -> str:
    lines = [
        f"documents: {report['documents']}   rows: {report['row_count']}   cases: {report['cases']}",
        "",
        f"{'arm':12} {'question':10} {'score':>10} {'acc':>6}  notes",
    ]
    for arm, entry in report["arms"].items():
        if entry["answers"] == "quadrant":
            accuracy = entry["pure"]["accuracy"]
            notes = (f"blends as mixed_mode {_fmt(entry['blended'])}; "
                     f"index {_fmt(entry['controls'])}; "
                     f"empty {'settled' if (entry['empty_control'] or {}).get('matches_settled') else 'not settled'}")
            score = _fmt(entry["pure"])
        else:
            accuracy = entry["accuracy"]
            score = f"{entry['correct']}/{entry['total']}"
            if entry["answers"] == "antipattern":
                notes = (f"{len(entry['false_flags'])} false flags, "
                         f"{len(entry['wrong_kind'])} wrong anti-pattern")
            else:
                notes = f"{len(entry['wrong'])} sections mis-routed"
        lines.append(f"{arm:12} {entry['answers']:10} {score:>10} "
                     f"{'-' if accuracy is None else f'{accuracy:.2f}':>6}  {notes}")

    for arm, entry in report["arms"].items():
        lines.append("")
        lines.append(f"{arm}: intended -> predicted")
        for intended in sorted(entry["confusion"]):
            counts = ", ".join(f"{label}={count}" for label, count in sorted(entry["confusion"][intended].items()))
            lines.append(f"  {intended:28} {counts}")
        for path in entry.get("false_flags") or []:
            lines.append(f"  false flag: {path}")
        for line in entry.get("wrong") or []:
            lines.append(f"  {line}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Grade classifier rows against fixture answer maps.")
    parser.add_argument("rows", help="JSONL written by evals/run.py")
    parser.add_argument("cases", help="JSON answer maps written by evals/run.py")
    args = parser.parse_args(argv)
    report = grade(args.rows, args.cases)
    print(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
