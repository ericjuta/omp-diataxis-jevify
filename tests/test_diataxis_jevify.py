"""Offline verification suite for omp-diataxis-jevify and vendored diataxis-agent-skill."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "omp-diataxis-jevify"
VENDOR_DIR = REPO_ROOT / "vendor" / "diataxis-agent-skill"
VENDORED_SKILL_DIR = REPO_ROOT / "skills" / "diataxis"

if str(SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(SKILL_DIR))

import diataxis_jevify as dj  # noqa: E402

jv = dj.jv


def _choice(label: str, top: float, other_label: str) -> dict:
    return {
        "type": "choice",
        "choice": label,
        "confidence": top,
        "probabilities": {label: top, other_label: round(1.0 - top, 6)},
    }


def _compass_answers(content: str, context: str, quadrant: str, conf: float = 0.92) -> dict:
    other_c = "cognition" if content != "cognition" else "action"
    other_x = "application" if context != "application" else "acquisition"
    other_q = "reference" if quadrant != "reference" else "explanation"
    return {
        "axis_content": _choice(content, conf, other_c),
        "axis_context": _choice(context, conf, other_x),
        "quadrant": _choice(quadrant, conf, other_q),
    }


class TestVendorIntegrity(unittest.TestCase):
    def test_vendored_diataxis_files_and_references_match(self) -> None:
        self.assertTrue((VENDOR_DIR / "LICENSE").is_file())
        self.assertTrue((VENDOR_DIR / "CITATION.cff").is_file())
        self.assertTrue((VENDOR_DIR / "UPSTREAM.md").is_file())
        self.assertTrue((VENDORED_SKILL_DIR / "SKILL.md").is_file())
        for name in ("quadrants.md", "compass.md", "anti-patterns.md"):
            vendored = (VENDORED_SKILL_DIR / "references" / name).read_bytes()
            copied = (SKILL_DIR / "references" / name).read_bytes()
            self.assertEqual(vendored, copied, f"Reference {name} drifted from vendored upstream")
            loaded = dj.load_reference(name.removesuffix(".md"))
            self.assertEqual(loaded.encode("utf-8"), vendored)


class TestInventoryAndSignals(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs").mkdir()

        (self.root / "docs" / "tutorial.md").write_text(
            "# Build your first decoy\n\n"
            "In this tutorial, we will build a small canary listener.\n\n"
            "1. Create a workspace directory.\n"
            "2. Run the server:\n\n"
            "```bash\n"
            "# not a markdown heading\n"
            "cargo run --bin listener\n"
            "```\n\n"
            "You'll notice the listener prints ready.\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "how-to-rotate.md").write_text(
            "# How to rotate TLS keys\n\n"
            "Prerequisites: listener stopped.\n\n"
            "1. Generate a new key pair.\n"
            "2. Restart the service.\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "reference.md").write_text(
            "# Configuration Options\n\n"
            "| Option | Type | Default |\n"
            "| --- | --- | --- |\n"
            "| `port` | int | `4400` |\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "explanation.md").write_text(
            "# Why file locking matters\n\n"
            "The reason for POSIX advisory locks is that separate operator and daemon\n"
            "processes mutate the same state directory. Consider the trade-off against\n"
            "a single embedded database.\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "mixed.md").write_text(
            "# Getting Started\n\n"
            "In this tutorial we will start the service.\n\n"
            "## API Reference\n\n"
            "| Flag | Meaning |\n| --- | --- |\n| `--port` | Listen port |\n\n"
            "## Architecture and Why It Works\n\n"
            "This is because stateless verification scales cleanly.\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "index.md").write_text(
            "# Documentation Index\n\n"
            "- [Tutorial](tutorial.md)\n"
            "- [How to rotate](how-to-rotate.md)\n"
            "- [Reference](reference.md)\n"
            "- [Explanation](explanation.md)\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "empty.md").write_text("", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_markdown_sections_ignores_fenced_headings(self) -> None:
        text = (self.root / "docs" / "tutorial.md").read_text(encoding="utf-8")
        sections = dj.markdown_sections(text)
        self.assertEqual(len(sections), 1)
        self.assertEqual(sections[0]["heading"], "Build your first decoy")
        self.assertEqual(sections[0]["line"], 1)
        self.assertEqual(sections[0]["end_line"], len(text.splitlines()))

    def test_scan_doc_units_and_deterministic_facts(self) -> None:
        paths = dj.scan_docs(self.root)
        self.assertEqual(len(paths), 7)

        units = dj.doc_units(self.root, granularity="document")
        self.assertEqual(set(units), set(paths))
        self.assertTrue(units["docs/mixed.md"]["signals"]["mixed_heading_collision"])
        self.assertTrue(units["docs/index.md"]["signals"]["looks_like_index"])
        self.assertTrue(units["docs/empty.md"]["signals"]["empty"])
        self.assertGreaterEqual(units["docs/tutorial.md"]["signals"]["tutorial_cues"], 2)
        self.assertEqual(units["docs/reference.md"]["signals"]["table_count"], 1)
        self.assertGreaterEqual(units["docs/explanation.md"]["signals"]["explanation_cues"], 2)

        Q = dj.compass_rubric()
        remaining, settled_rows, _fact_report = dj.deterministic_facts(units, Q=Q)
        settled_by_id = {row["id"]: row for row in settled_rows}
        self.assertEqual(settled_by_id["docs/empty.md"]["quadrant"], "insufficient")
        self.assertEqual(settled_by_id["docs/index.md"]["quadrant"], "index_or_meta")
        self.assertNotIn("docs/empty.md", remaining)
        self.assertNotIn("docs/index.md", remaining)
        self.assertIn("docs/mixed.md", remaining)

        sec_units = dj.doc_units(self.root, paths=["docs/mixed.md"], granularity="section")
        self.assertEqual(len(sec_units), 3)


class TestHostBinding(unittest.TestCase):
    def test_bind_host_gives_jevify_the_kernel_callables(self) -> None:
        # `%load` imports jevify as a module, so jv.run cannot see the kernel's judge_batch until
        # dj.bind_host copies it across; without this the first sweep fails with KeyError.
        module = __import__(dj.jv.__module__)
        saved = {name: getattr(module, name, None) for name in ("judge_batch", "completion", "wait")}
        for name in saved:
            if hasattr(module, name):
                delattr(module, name)

        def fake_judge(*args, **kwargs):
            raise AssertionError("not called by this test")

        try:
            self.assertFalse(hasattr(module, "judge_batch"))
            self.assertEqual(
                dj.bind_host(fake_judge),
                {"judge_batch": True, "completion": False, "wait": False},
            )
            self.assertIs(module.judge_batch, fake_judge)
        finally:
            for name, value in saved.items():
                if value is None:
                    if hasattr(module, name):
                        delattr(module, name)
                else:
                    setattr(module, name, value)


class TestRubricsConsistencyAndInbox(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs").mkdir()
        for name, body in {
            "ref-a.md": "# API A\n\n| Key | Val |\n| --- | --- |\n| `a` | `1` |\n",
            "ref-b.md": "# API B\n\n| Key | Val |\n| --- | --- |\n| `b` | `2` |\n",
            "ref-c.md": "# API C\n\n| Key | Val |\n| --- | --- |\n| `c` | `3` |\n",
            "howto.md": "# How to deploy\n\n1. Build.\n2. Deploy.\n",
            "contradicted.md": "# Ambiguous page\n\nStep 1: run it. Also theory.\n",
            "mixed.md": "# Everything guide\n\nTutorial plus reference.\n",
        }.items():
            (self.root / "docs" / name).write_text(body, encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_all_five_rubrics_freeze_and_build_policies(self) -> None:
        rubrics = [
            dj.compass_rubric(),
            dj.antipattern_rubric(expected_quadrant="reference"),
            dj.split_plan_rubric(),
            dj.doc_drift_rubric(),
            dj.generate_gate_rubric(),
        ]
        for idx, Q in enumerate(rubrics):
            qpath = self.root / f"q-{idx}.json"
            h1 = jv.freeze(Q, str(qpath))
            h2 = jv.qhash(Q)
            self.assertEqual(h1, h2)
            pol = dj.default_policy(Q)
            self.assertEqual(pol["qhash"], h1)

    def test_compass_consistency_audit_summary_and_durable_review_inbox(self) -> None:
        units = dj.doc_units(self.root, granularity="document")
        report: dict = {}
        states = jv.states(units, dj.render_doc_state, report=report)
        manifest = jv.extraction(units, states, outcomes=report, root=self.root)
        Q = dj.compass_rubric()
        jv.freeze(Q, str(self.root / "compass-q.json"))
        policy = dj.default_policy(Q)

        answers = {
            "docs/ref-a.md": _compass_answers("cognition", "application", "reference"),
            "docs/ref-b.md": _compass_answers("cognition", "application", "reference"),
            "docs/ref-c.md": _compass_answers("cognition", "application", "reference"),
            "docs/howto.md": _compass_answers("action", "application", "how_to"),
            # Deliberate Compass contradiction: action+acquisition implies tutorial, not reference.
            "docs/contradicted.md": _compass_answers("action", "acquisition", "reference"),
            "docs/mixed.md": _compass_answers("mixed", "mixed", "mixed_mode"),
        }
        rows = jv.adopt(answers, states, Q, extraction=manifest)

        issues = dj.compass_consistency(rows)
        issue_by_key = {item["key"]: item for item in issues}
        self.assertIn("docs/contradicted.md", issue_by_key)
        self.assertTrue(
            any(r.startswith("compass_contradiction:") for r in issue_by_key["docs/contradicted.md"]["reasons"])
        )
        self.assertIn("docs/mixed.md", issue_by_key)

        summary = dj.audit_summary(rows)
        self.assertFalse(summary["grants_authority"])
        self.assertEqual(summary["quadrants"]["reference"], 3)
        self.assertEqual(summary["quadrants"]["how_to"], 1)
        self.assertEqual(summary["quadrants"]["tutorial"], 0)
        self.assertEqual(summary["quadrants"]["explanation"], 0)
        self.assertEqual(summary["other"]["mixed_mode"], 1)
        self.assertIn("docs/contradicted.md", summary["compass_contradictions"])
        self.assertIn("docs/contradicted.md", summary["unresolved_keys"])
        self.assertIn("docs/mixed.md", summary["unresolved_keys"])
        self.assertIn("tutorial", summary["missing_quadrants"])
        self.assertIn("reference_heavy_tutorial_missing", summary["imbalances"])

        # Open durable review inbox for flagged units and adjudicate cleanly.
        review_dir = self.root / "review-inbox"
        queued = dj.open_review_inbox(
            review_dir,
            manifest,
            rows,
            Q=Q,
            policy=policy,
            question="quadrant",
            root=self.root,
            keys=["docs/contradicted.md", "docs/mixed.md"],
        )
        self.assertFalse(queued["grants_authority"])
        asked = jv.review_questions(str(review_dir), Q=Q, root=str(self.root), limit=5)
        self.assertEqual(asked["open"], 2)

        decisions = []
        for item_id, binding in asked["bindings"].items():
            decisions.append(
                {
                    "item": item_id,
                    "fingerprint": binding["fingerprint"],
                    "view": binding["view"],
                    "verdict": "confirmed",
                    "evidence": [binding["citation"]],
                    "note": "Read full source span; requires split.",
                }
            )
        jv.adjudicate(
            str(review_dir),
            decisions,
            Q=Q,
            reviewer={"kind": "human", "id": "doc-reviewer"},
            root=str(self.root),
        )
        status = jv.review_status(str(review_dir), Q=Q, root=str(self.root))
        self.assertTrue(status["settled"])
        self.assertFalse(status["grants_authority"])

        # Modifying a reviewed source file must invalidate settlement (stale source drift).
        (self.root / "docs" / "mixed.md").write_text("# Split done\n\nUpdated text.\n", encoding="utf-8")
        stale_status = jv.review_status(str(review_dir), Q=Q, root=str(self.root))
        self.assertFalse(stale_status["settled"])
        self.assertIn("docs/mixed.md", stale_status["drift"]["source"])

    def test_vendored_prepare_documentation_works(self) -> None:
        sources = [
            {"id": "doc1", "role": "original_comment", "path": "docs/howto.md"},
        ]
        documents = [
            {
                "id": "howto-doc",
                "source_id": "doc1",
                "required_questions": ["quadrant"],
                "requirements": {"quadrant": []},
            }
        ]
        plan = jv.prepare_documentation(documents, root=str(self.root), sources=sources)
        self.assertEqual(len(plan["records"]), 1)
        rec = next(iter(plan["records"].values()))
        self.assertEqual(rec["facts"]["heading"], "How to deploy")


if __name__ == "__main__":
    unittest.main()
