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
    import diataxis_jevify as dj  # noqa: E402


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
            self.assertEqual(len(written), 28)
            self.assertEqual(sorted(keys), sorted(written))
            for relative, key in keys.items():
                self.assertIn(key, fixture.ALL_LABELS, relative)

    def test_pure_and_control_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture.build(tmp)
            keys = fixture.answer_keys(tmp)
        quadrants = {key for key in keys.values() if key in fixture.QUADRANT_LABELS}
        self.assertEqual(quadrants, set(fixture.QUADRANT_LABELS))
        controls = [path for path, key in keys.items() if key == "index_or_meta"]
        self.assertEqual(controls, ["docs/index.md", fixture.EMPTY_CONTROL])

    def test_three_intent_maps_cover_the_fixture(self) -> None:
        # One vocabulary cannot express all three questions, so each rubric gets its own map and the
        # split keys must name section ids the helper really builds.
        with tempfile.TemporaryDirectory() as tmp:
            fixture.build(tmp)
            maps = fixture.answer_maps(tmp)
            units = dj.doc_units(tmp, paths=sorted(fixture.INTENDED_SPLITS and
                                                  {key.split("::")[0] for key in fixture.INTENDED_SPLITS}),
                                 granularity="section")
        self.assertEqual(sorted(maps), ["antipattern", "quadrant", "split"])
        self.assertEqual(set(maps["quadrant"]), set(fixture.INTENDED_LABELS))
        self.assertEqual(len(fixture.INTENDED_ANTIPATTERNS), 8)
        for path, label in fixture.INTENDED_ANTIPATTERNS.items():
            self.assertEqual(maps["antipattern"][path], label)
        compliant = {path for path, label in maps["antipattern"].items() if label == "compliant"}
        self.assertEqual(len(compliant), len(maps["antipattern"]) - 8)
        # The empty control has no text to find an anti-pattern in.
        self.assertNotIn(fixture.EMPTY_CONTROL, maps["antipattern"])
        # Every split key must name a real section unit. The title sections are deliberately not
        # keyed: each holds a heading and one framing sentence, so grading them would measure the key.
        self.assertLessEqual(set(fixture.INTENDED_SPLITS), set(units))
        unkeyed = set(units) - set(fixture.INTENDED_SPLITS)
        self.assertEqual(len(unkeyed), 4)
        for key in unkeyed:
            self.assertEqual(units[key]["line"], 1, key)
        self.assertEqual(len({p.split("::")[0] for p in fixture.INTENDED_SPLITS}), 4)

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
        self.assertEqual(run.ARMS, ("plain", "rubric", "antipattern", "antipattern-chained", "split"))
        parsed = run.parse_args(["--arm", "split", "--out", "x.jsonl"])
        self.assertEqual(parsed.arm, "split")
        self.assertEqual(parsed.out, "x.jsonl")
        self.assertEqual(len(run._mixed_paths()), 4)


class TestGrade(unittest.TestCase):
    """Hand-computed arithmetic over synthetic rows for all three graded questions."""

    QUADRANT = {
        "docs/t.md": "tutorial",
        "docs/h.md": "how_to",
        "docs/r.md": "reference",
        "docs/e.md": "explanation",
        "docs/m.md": "mixed_mode",
        "docs/i.md": "index_or_meta",
        "docs/empty.md": "index_or_meta",
    }
    ANTIPATTERN = {
        "docs/ok.md": "compliant",
        "docs/bad.md": "tutorial_with_explanation",
    }
    SPLIT = {
        "docs/mix.md::L1-mix": "tutorial",
        "docs/mix.md::L9-facts": "reference",
    }

    # plain: t correct, h correct, r guessed explanation (miss), e answered insufficient (miss),
    # m guessed tutorial (blend miss), i correct, empty predicted index_or_meta (not settled).
    ROWS_PLAIN = [
        {"arm": "plain", "file": "docs/t.md", "quadrant": "tutorial"},
        {"arm": "plain", "file": "docs/h.md", "quadrant": "how_to"},
        {"arm": "plain", "file": "docs/r.md", "quadrant": "explanation"},
        {"arm": "plain", "file": "docs/e.md", "quadrant": "insufficient"},
        {"arm": "plain", "file": "docs/m.md", "quadrant": "tutorial"},
        {"arm": "plain", "file": "docs/i.md", "quadrant": "index_or_meta"},
        {"arm": "plain", "file": "docs/empty.md", "quadrant": "index_or_meta"},
    ]
    # rubric: all four pure correct, m guessed mixed_mode (hit), i guessed mixed_mode (miss),
    # e has no row at all (missing), empty answered insufficient (settled).
    ROWS_RUBRIC = [
        {"arm": "rubric", "file": "docs/t.md", "quadrant": "tutorial"},
        {"arm": "rubric", "file": "docs/h.md", "quadrant": "how_to"},
        # nested answers shape is accepted too, not only the flat jv column
        {"arm": "rubric", "file": "docs/r.md", "answers": {"quadrant": {"choice": "reference"}}},
        {"arm": "rubric", "file": "docs/m.md", "quadrant": "mixed_mode"},
        {"arm": "rubric", "file": "docs/i.md", "quadrant": "mixed_mode"},
        {"arm": "rubric", "file": "docs/empty.md", "quadrant": "insufficient"},
    ]
    # antipattern: one false flag on a compliant page, one miss.
    ROWS_ANTIPATTERN = [
        {"arm": "antipattern", "file": "docs/ok.md", "violation": "reference_with_narrative"},
        {"arm": "antipattern", "file": "docs/bad.md", "violation": "compliant"},
    ]
    # split: one section routed correctly, one routed as explanation instead of reference.
    ROWS_SPLIT = [
        {"arm": "split", "file": "docs/mix.md::L1-mix", "target_quadrant": "tutorial"},
        {"arm": "split", "file": "docs/mix.md::L9-facts", "target_quadrant": "explanation"},
    ]

    def _report(self, rows: list[dict]) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.jsonl"
            cases = Path(tmp) / "cases.json"
            _write_rows(path, rows)
            cases.write_text(json.dumps({
                "quadrant": self.QUADRANT,
                "antipattern": self.ANTIPATTERN,
                "split": self.SPLIT,
            }), encoding="utf-8")
            return grade.grade(path, cases)

    def test_pure_accuracy_and_confusion(self) -> None:
        a = self._report(self.ROWS_PLAIN)["arms"]["plain"]
        self.assertEqual(a["pure"]["total"], 4)
        self.assertEqual(a["pure"]["correct"], 2)
        self.assertEqual(a["pure"]["accuracy"], 0.5)
        self.assertEqual(a["pure"]["by_quadrant"]["tutorial"], {"total": 1, "correct": 1})
        self.assertEqual(a["pure"]["by_quadrant"]["reference"], {"total": 1, "correct": 0})
        self.assertEqual(a["confusion"]["reference"], {"explanation": 1})
        self.assertEqual(a["confusion"]["mixed_mode"], {"tutorial": 1})
        self.assertEqual(a["rows"], 7)
        self.assertEqual(a["unknown_labels"], 0)
        self.assertEqual(a["answers"], "quadrant")

    def test_blends_controls_and_insufficient(self) -> None:
        report = self._report(self.ROWS_PLAIN + self.ROWS_RUBRIC)
        a, b = report["arms"]["plain"], report["arms"]["rubric"]
        self.assertEqual(a["blended"], {"total": 1, "correct": 0})
        self.assertEqual(a["controls"], {"total": 1, "correct": 1})
        self.assertEqual(a["insufficient"], 1)
        self.assertEqual(a["missing"], 0)
        self.assertFalse(a["empty_control"]["matches_settled"])
        self.assertEqual(b["blended"], {"total": 1, "correct": 1})
        self.assertEqual(b["controls"], {"total": 1, "correct": 0})
        self.assertEqual(b["missing"], 1)
        self.assertEqual(b["pure"]["correct"], 3)  # e.md has no row, so it is a miss
        self.assertTrue(b["empty_control"]["matches_settled"])

    def test_antipattern_scores_accuracy_and_false_flags(self) -> None:
        entry = self._report(self.ROWS_ANTIPATTERN)["arms"]["antipattern"]
        self.assertEqual(entry["answers"], "antipattern")
        self.assertEqual((entry["correct"], entry["total"], entry["accuracy"]), (0, 2, 0.0))
        # A compliant page labelled with a named anti-pattern is the number that decides usability.
        self.assertEqual(entry["false_flags"], ["docs/ok.md"])
        # Calling an anti-pattern page compliant is a miss, but not a wrong *kind*: the arm flagged
        # nothing, which is a different failure from naming the wrong anti-pattern.
        self.assertEqual(entry["wrong_kind"], [])

    def test_antipattern_perfect_arm_has_no_flags(self) -> None:
        rows = [
            {"arm": "antipattern", "file": "docs/ok.md", "violation": "compliant"},
            {"arm": "antipattern", "file": "docs/bad.md", "violation": "tutorial_with_explanation"},
        ]
        entry = self._report(rows)["arms"]["antipattern"]
        self.assertEqual((entry["correct"], entry["total"], entry["accuracy"]), (2, 2, 1.0))
        self.assertEqual(entry["false_flags"], [])
        self.assertEqual(entry["wrong_kind"], [])

    def test_split_scores_section_routing(self) -> None:
        half = self._report(self.ROWS_SPLIT)["arms"]["split"]
        self.assertEqual(half["answers"], "split")
        self.assertEqual((half["correct"], half["total"], half["accuracy"]), (1, 2, 0.5))
        self.assertEqual(len(half["wrong"]), 1)
        self.assertIn("intended=reference got=explanation", half["wrong"][0])

    def test_unknown_label_is_a_miss(self) -> None:
        entry = self._report([{"arm": "plain", "file": "docs/t.md", "quadrant": "overview"}])["arms"]["plain"]
        self.assertEqual(entry["pure"]["total"], 4)
        self.assertEqual(entry["pure"]["correct"], 0)
        self.assertEqual(entry["confusion"]["tutorial"], {"overview": 1})
        # Every keyed document still appears in the confusion table, with no row as "(none)".
        self.assertEqual(entry["confusion"]["reference"], {"(none)": 1})
        self.assertEqual(entry["unknown_labels"], 1)
        self.assertEqual(entry["missing"], 5)

    def test_unknown_arm_is_refused(self) -> None:
        # A row whose arm cannot be mapped to an answer map would be silently ungraded otherwise.
        with self.assertRaises(ValueError):
            self._report([{"arm": "mystery", "file": "docs/t.md", "quadrant": "tutorial"}])

    def test_cases_without_all_maps_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.jsonl"
            cases = Path(tmp) / "cases.json"
            _write_rows(path, [{"arm": "plain", "file": "docs/t.md", "quadrant": "tutorial"}])
            cases.write_text(json.dumps({"quadrant": {"docs/t.md": "tutorial"}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                grade.grade(path, cases)

    def test_render_prints_a_table(self) -> None:
        text = grade.render(self._report(
            self.ROWS_PLAIN + self.ROWS_RUBRIC + self.ROWS_ANTIPATTERN + self.ROWS_SPLIT))
        self.assertIn("arm", text)
        self.assertIn("quadrant", text)
        self.assertIn("antipattern", text)
        self.assertIn("split", text)
        self.assertIn("false flag", text)


if __name__ == "__main__":
    unittest.main()
