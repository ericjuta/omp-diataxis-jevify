"""Grade the rows `evals/run.py` writes against the fixture's answer keys.

No network and no judge: this reads two local files.

`grade(rows_path, cases_path)` returns a dict with one entry per arm under `arms`. For each arm:

- `pure`: accuracy over the documents whose key is one of the four quadrants.
- `blended`: how many of the near-miss documents were labelled `mixed_mode`.
- `controls`: how many link-only index documents were labelled `index_or_meta`.
- `insufficient`: answers of `insufficient` outside the empty control, each also a miss.
- `unknown_labels`: answers outside the six keys, each also a miss.
- `missing`: documents with no row at all, each also a miss.
- `empty_control`: reported separately, because an empty file has no quadrant. The honest answer is
  the deterministic `insufficient`, so the entry says whether the arm matched that, and nothing here
  adds to or subtracts from the other counts.
- `confusion`: `{intended: {predicted: count}}` over every graded document.

Any label that is not a known key is kept in the confusion table as-is and counts as a miss.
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


def _label(row: dict) -> str | None:
    """Read the predicted quadrant from a flat jv row or a nested answers row."""
    value = row.get("quadrant")
    if isinstance(value, str) and value:
        return value
    nested = row.get("answers")
    if isinstance(nested, dict):
        answer = nested.get("quadrant")
        if isinstance(answer, str) and answer:
            return answer
        if isinstance(answer, dict):
            choice = answer.get("choice")
            if isinstance(choice, str) and choice:
                return choice
    return None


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


def load_cases(cases_path) -> dict[str, str]:
    with open(cases_path, encoding="utf-8") as source:
        cases = json.load(source)
    if not isinstance(cases, dict) or not cases:
        raise ValueError(f"{cases_path}: expected a nonempty mapping of path to key")
    unknown = sorted(key for key in cases.values() if key not in fixture.ALL_LABELS)
    if unknown:
        raise ValueError(f"{cases_path}: unknown answer key(s): {unknown}")
    return cases


def _empty(predicted: str | None, settled: str) -> dict:
    return {
        "predicted": predicted,
        "settled": settled,
        "matches_settled": predicted == settled,
        "counted": "separate from pure, blended and control counts",
    }


def _grade_arm(rows: list[dict], cases: dict[str, str], arm: str) -> dict:
    by_file: dict[str, str | None] = {}
    for row in rows:
        identifier = row.get("file") or row.get("id")
        if identifier is None:
            raise ValueError(f"row without a file: {row}")
        if identifier in by_file:
            raise ValueError(f"{arm}: more than one row for {identifier}")
        by_file[str(identifier)] = _label(row)

    pure_total = pure_correct = 0
    by_quadrant = {label: {"total": 0, "correct": 0} for label in fixture.QUADRANT_LABELS}
    blended_total = blended_correct = 0
    control_total = control_correct = 0
    insufficient = missing = unknown = 0
    empty_control = None
    confusion: dict[str, dict[str, int]] = {}

    for path in sorted(cases):
        intended = cases[path]
        predicted = by_file.get(path)
        if path == fixture.EMPTY_CONTROL:
            empty_control = _empty(predicted, EMPTY_SETTLED)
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
        "arm": arm,
        "rows": len(rows),
        "pure": {
            "total": pure_total,
            "correct": pure_correct,
            "accuracy": round(pure_correct / pure_total, 4) if pure_total else None,
            "by_quadrant": by_quadrant,
        },
        "blended": {"total": blended_total, "correct": blended_correct},
        "controls": {"total": control_total, "correct": control_correct},
        "insufficient": insufficient,
        "unknown_labels": unknown,
        "missing": missing,
        "empty_control": empty_control,
        "confusion": confusion,
    }


def grade(rows_path, cases_path) -> dict:
    """Return per-arm counts for the rows at `rows_path` against the keys at `cases_path`."""
    cases = load_cases(cases_path)
    rows = load_rows(rows_path)
    arms: list[str] = []
    for row in rows:
        arm = row.get("arm")
        if not isinstance(arm, str) or not arm:
            raise ValueError(f"row without an arm: {row.get('file') or row}")
        if arm not in arms:
            arms.append(arm)
    return {
        "rows": str(rows_path),
        "row_count": len(rows),
        "cases": str(cases_path),
        "documents": len(cases),
        "arms": {arm: _grade_arm([row for row in rows if row.get("arm") == arm], cases, arm)
                 for arm in sorted(arms)},
    }


def _fmt(fraction: dict) -> str:
    return f"{fraction['correct']}/{fraction['total']}"


def render(report: dict) -> str:
    lines = [
        f"documents: {report['documents']}   rows: {report['row_count']}   "
        f"cases: {report['cases']}",
        "",
        f"{'arm':8} {'pure':>10} {'acc':>6} {'mixed':>8} {'index':>7} {'insuff':>7} {'other':>7}"
        f" {'missing':>8}  empty",
    ]
    for arm, entry in report["arms"].items():
        accuracy = entry["pure"]["accuracy"]
        empty = entry["empty_control"] or {}
        empty_text = "-" if not empty else ("settled" if empty["matches_settled"] else "not settled")
        lines.append(
            f"{arm:8} {_fmt(entry['pure']):>10} "
            f"{'-' if accuracy is None else f'{accuracy:.2f}':>6} "
            f"{_fmt(entry['blended']):>8} {_fmt(entry['controls']):>7} "
            f"{entry['insufficient']:>7} {entry['unknown_labels']:>7} {entry['missing']:>8}  {empty_text}"
        )
    for arm, entry in report["arms"].items():
        lines.append("")
        lines.append(f"{arm} confusion (intended -> predicted)")
        for intended in sorted(entry["confusion"]):
            counts = ", ".join(f"{label}={count}" for label, count in sorted(entry["confusion"][intended].items()))
            lines.append(f"  {intended:14} {counts}")
        empty = entry["empty_control"]
        if empty:
            lines.append(f"  {'(empty)':14} predicted={empty['predicted']} settled={empty['settled']} "
                         f"{'match' if empty['matches_settled'] else 'no match'}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Grade classifier rows against fixture answer keys.")
    parser.add_argument("rows", help="JSONL written by evals/run.py")
    parser.add_argument("cases", help="JSON answer keys written by evals/run.py, or fixture.answer_keys")
    args = parser.parse_args(argv)
    report = grade(args.rows, args.cases)
    print(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
