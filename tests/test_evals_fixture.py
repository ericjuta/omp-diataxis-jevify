"""Offline checks for the classifier measurement harness in evals/.

No judge and no network: the fixture is generated into temporary directories and the grader is fed
a hand-written rows file whose arithmetic is computed by hand below.
"""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

with contextlib.redirect_stdout(io.StringIO()):
    import evals.fixture as fixture  # noqa: E402
    import evals.grade as grade  # noqa: E402
    import evals.run as run  # noqa: E402


def _tree(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def _write_rows(path: Path, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as sink:
        for row in rows:
            sink.write(json.dumps(row, sort_keys=True) + "\n")


class TestFixture(unittest.TestCase):
    def test_build_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            fixture.build(first)
            fixture.build(second)
            self.assertEqual(_tree(Path(first)), _tree(Path(second)))

    def test_every_document_has_an_answer_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            written = fixture.build(tmp)
            keys = fixture.answer_keys(tmp)
            self.assertEqual(len(written), 24)
            self.assertEqual(sorted(keys), sorted(written))
            for relative, key in keys.items():
                self.assertIn(key, fixture.ALL_LABELS, relative)

    def test_pure_and_blended_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture.build(tmp)
            keys = fixture.answer_keys(tmp)
        quadrants = {key for key in keys.values() if key in fixture.QUADRANT_LABELS}
        self.assertEqual(quadrants, set(fixture.QUADRANT_LABELS))
        blended_or_control = [path for path, key in keys.items() if key in fixture.CONTROL_LABELS]
        self.assertGreaterEqual(len(blended_or_control), 4)
        self.assertGreaterEqual(
            sum(1 for key in keys.values() if key == "mixed_mode"), 4)

    def test_only_the_designated_control_is_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture.build(tmp)
            empty = [
                path.relative_to(tmp).as_posix()
                for path in sorted((Path(tmp) / "docs").rglob("*.md"))
                if not path.read_text(encoding="utf-8").strip()
            ]
            self.assertEqual(empty, [fixture.EMPTY_CONTROL])

    def test_answer_keys_refuses_an_edited_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture.build(tmp)
            target = Path(tmp) / "docs" / "index.md"
            target.write_text(target.read_text(encoding="utf-8") + "\nextra\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                fixture.answer_keys(tmp)

    def test_build_refuses_a_root_with_other_documents(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "docs").mkdir()
            (Path(tmp) / "docs" / "unrelated.md").write_text("# Unrelated\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                fixture.build(tmp)

    def test_answer_keys_refuses_a_foreign_document(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture.build(tmp)
            (Path(tmp) / "docs" / "extra.md").write_text("# Extra\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                fixture.answer_keys(tmp)


class TestRunImport(unittest.TestCase):
    def test_help_needs_no_host_judge(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as raised:
                run.main(["--help"])
        self.assertEqual(raised.exception.code, 0)

    def test_arms_are_named(self) -> None:
        self.assertEqual(run.ARMS, ("plain", "rubric"))
        parsed = run.parse_args(["--arm", "rubric", "--out", "x.jsonl"])
        self.assertEqual(parsed.arm, "rubric")
        self.assertEqual(parsed.out, "x.jsonl")


class TestGrade(unittest.TestCase):
    """Hand-computed arithmetic over six synthetic documents plus the empty control."""

    CASES = {
        "docs/t.md": "tutorial",
        "docs/h.md": "how_to",
        "docs/r.md": "reference",
        "docs/e.md": "explanation",
        "docs/m.md": "mixed_mode",
        "docs/i.md": "index_or_meta",
        "docs/empty.md": "index_or_meta",
    }

    # arm "a": t correct, h correct, r guessed explanation (miss), e answered insufficient (miss),
    # m guessed tutorial (blend miss), i correct, empty predicted index_or_meta (not settled).
    ROWS_A = [
        {"arm": "a", "file": "docs/t.md", "quadrant": "tutorial"},
        {"arm": "a", "file": "docs/h.md", "quadrant": "how_to"},
        {"arm": "a", "file": "docs/r.md", "quadrant": "explanation"},
        {"arm": "a", "file": "docs/e.md", "quadrant": "insufficient"},
        {"arm": "a", "file": "docs/m.md", "quadrant": "tutorial"},
        {"arm": "a", "file": "docs/i.md", "quadrant": "index_or_meta"},
        {"arm": "a", "file": "docs/empty.md", "quadrant": "index_or_meta"},
    ]
    # arm "b": all four pure correct, m guessed mixed_mode (hit), i guessed mixed_mode (miss),
    # e has no row at all (missing), empty answered insufficient (settled).
    ROWS_B = [
        {"arm": "b", "file": "docs/t.md", "quadrant": "tutorial"},
        {"arm": "b", "file": "docs/h.md", "quadrant": "how_to"},
        # nested answers shape is accepted too, not only the flat jv column
        {"arm": "b", "file": "docs/r.md", "answers": {"quadrant": {"choice": "reference"}}},
        {"arm": "b", "file": "docs/m.md", "quadrant": "mixed_mode"},
        {"arm": "b", "file": "docs/i.md", "quadrant": "mixed_mode"},
        {"arm": "b", "file": "docs/empty.md", "quadrant": "insufficient"},
    ]

    def _report(self) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            rows = Path(tmp) / "rows.jsonl"
            cases = Path(tmp) / "cases.json"
            _write_rows(rows, self.ROWS_A + self.ROWS_B)
            cases.write_text(json.dumps(self.CASES), encoding="utf-8")
            return grade.grade(rows, cases)

    def test_pure_accuracy_and_confusion(self) -> None:
        report = self._report()
        a = report["arms"]["a"]
        self.assertEqual(a["pure"]["total"], 4)
        self.assertEqual(a["pure"]["correct"], 2)
        self.assertEqual(a["pure"]["accuracy"], 0.5)
        self.assertEqual(a["pure"]["by_quadrant"]["tutorial"], {"total": 1, "correct": 1})
        self.assertEqual(a["pure"]["by_quadrant"]["how_to"], {"total": 1, "correct": 1})
        self.assertEqual(a["pure"]["by_quadrant"]["reference"], {"total": 1, "correct": 0})
        self.assertEqual(a["pure"]["by_quadrant"]["explanation"], {"total": 1, "correct": 0})
        self.assertEqual(a["confusion"]["reference"], {"explanation": 1})
        self.assertEqual(a["confusion"]["tutorial"], {"tutorial": 1})
        self.assertEqual(a["confusion"]["mixed_mode"], {"tutorial": 1})
        self.assertEqual(a["rows"], 7)
        self.assertEqual(a["unknown_labels"], 0)

    def test_blends_controls_and_insufficient(self) -> None:
        report = self._report()
        a, b = report["arms"]["a"], report["arms"]["b"]
        self.assertEqual(a["blended"], {"total": 1, "correct": 0})
        self.assertEqual(a["controls"], {"total": 1, "correct": 1})
        self.assertEqual(a["insufficient"], 1)
        self.assertEqual(a["missing"], 0)
        self.assertFalse(a["empty_control"]["matches_settled"])
        self.assertEqual(a["empty_control"]["predicted"], "index_or_meta")
        self.assertEqual(b["blended"], {"total": 1, "correct": 1})
        self.assertEqual(b["controls"], {"total": 1, "correct": 0})
        self.assertEqual(b["insufficient"], 0)
        self.assertEqual(b["missing"], 1)
        self.assertEqual(b["pure"]["total"], 4)
        self.assertEqual(b["pure"]["correct"], 3)  # e.md has no row, so it is a miss
        self.assertTrue(b["empty_control"]["matches_settled"])

    def test_unknown_label_is_a_miss(self) -> None:
        rows = [{"arm": "c", "file": "docs/t.md", "quadrant": "overview"}]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.jsonl"
            cases = Path(tmp) / "cases.json"
            _write_rows(path, rows)
            cases.write_text(json.dumps({"docs/t.md": "tutorial"}), encoding="utf-8")
            report = grade.grade(path, cases)
        entry = report["arms"]["c"]
        self.assertEqual(entry["pure"], {
            "total": 1, "correct": 0, "accuracy": 0.0,
            "by_quadrant": {label: {"total": 1 if label == "tutorial" else 0,
                                    "correct": 0} for label in fixture.QUADRANT_LABELS},
        })
        self.assertEqual(entry["confusion"], {"tutorial": {"overview": 1}})
        self.assertEqual(entry["unknown_labels"], 1)
        self.assertIsNone(entry["empty_control"])

    def test_render_prints_a_table(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rows = Path(tmp) / "rows.jsonl"
            cases = Path(tmp) / "cases.json"
            _write_rows(rows, self.ROWS_A + self.ROWS_B)
            cases.write_text(json.dumps(self.CASES), encoding="utf-8")
            report = grade.grade(rows, cases)
        text = grade.render(report)
        self.assertIn("pure", text)
        self.assertIn("confusion", text)
        self.assertIn("rows: 13", text)


if __name__ == "__main__":
    unittest.main()
