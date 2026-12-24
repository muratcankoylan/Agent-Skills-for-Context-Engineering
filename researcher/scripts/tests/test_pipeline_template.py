"""Regression cases for the local project-development demo's parser and storage."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[3] / "skills/project-development/scripts/pipeline_template.py"
spec = importlib.util.spec_from_file_location("pipeline_template", SCRIPT)
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


class ResponseTests(unittest.TestCase):
    def setUp(self):
        self.response = pipeline.call_llm("", "")

    def test_fixture_and_score_fields_in_prose(self):
        for text in (self.response, self.response.replace(
                "Mock output.", "Rating: 1\nConfidence: low\nMock output.")):
            result = pipeline.parse_response(text)
            self.assertEqual(result.parse_errors, [])
            self.assertEqual((result.score, result.confidence), (7, "medium"))
            self.assertEqual(result.key_points, ["Sample list item", "Another sample list item"])
            self.assertIn("Mock output.", result.summary)
            self.assertEqual(result.reasoning, "Fixed text for the local parsing demo.")

    def test_boundary_scores_and_common_markdown_variants(self):
        for rating, confidence in [(1, "low"), (10, "high")]:
            text = (self.response.replace("Rating: 7", f"**Rating**: {rating}")
                    .replace("Confidence: medium", f"**Confidence:** {confidence.upper()}")
                    .replace("## Score", "### SCORE:").replace("- ", "* ").replace("\n", "\r\n"))
            result = pipeline.parse_response(text)
            self.assertEqual(result.parse_errors, [])
            self.assertEqual((result.score, result.confidence), (rating, confidence))

    def assert_rejected(self, text):
        result = pipeline.parse_response(text)
        self.assertTrue(result.parse_errors)
        self.assertIsNone(result.score)
        self.assertEqual(result.confidence, "")

    def test_rating_is_one_complete_integer_in_range(self):
        for value in ["", "0", "97", "-4", "10.2", "7/10", "7e0", "maybe 7", "7\nRating: 1",
                      "7\n**RATING**: 7", "9" * 5000]:
            with self.subTest(value=value[:40]):
                self.assert_rejected(self.response.replace("Rating: 7", f"Rating: {value}"))

    def test_invalid_confidence_and_ambiguous_sections(self):
        for fragment, replacement in [
            ("Confidence: medium", ""), ("Confidence: medium", "Confidence:"),
            ("Confidence: medium", "Confidence: maybe"),
            ("Confidence: medium", "Confidence: medium\nconfidence: high"),
            ("## Score", "## Score\nRating: 3\n## Score"),
            ("Rating: 7", ""), ("## Score", "## Unrelated"),
            ("## Summary", "## Summary\nOld\n## Summary"),
            ("Fixed text for the local parsing demo.", ""),
            ("- Sample list item\n- Another sample list item", "not a list"),
        ]:
            with self.subTest(replacement=replacement):
                self.assert_rejected(self.response.replace(fragment, replacement))
        for malformed in ["", "unparseable", "Rating: 7\nConfidence: high", None]:
            with self.subTest(malformed=malformed):
                self.assert_rejected(malformed)


class PipelineTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.data = self.root / "data"
        self.output = self.root / "output"
        self.batch = self.data / "batch-1"
        self.item = self.batch / "item-0000"
        self.outside = self.root / "separate"
        self.outside.mkdir()
        self.enterContext(patch.multiple(pipeline, DATA_DIR=self.data, OUTPUT_DIR=self.output))

    def link(self, path, target, *, directory=False):
        try:
            path.symlink_to(target, target_is_directory=directory)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlinks unavailable: {exc}")

    def test_ids_are_single_components_including_external_items(self):
        for invalid in ("", ".", "..", "a/b", "a\\b", "/root", "C:batch", "ok\n", None, 4):
            with self.subTest(invalid=invalid):
                for fn in (pipeline.get_batch_dir, pipeline.get_output_dir):
                    with self.assertRaises(ValueError):
                        fn(invalid)
                with self.assertRaises(ValueError):
                    pipeline.get_item_dir("batch-1", invalid)
        with patch.object(pipeline, "fetch_items_from_source", return_value=[pipeline.Item("../separate", "x", "y")]):
            with self.assertRaises(ValueError):
                pipeline.stage_acquire("batch-1")
        self.assertFalse((self.data / "separate").exists())

    def test_cleanup_refuses_outside_batch(self):
        self.data.mkdir()
        sentinel = self.outside / "all_results.json"
        sentinel.write_text("unchanged")
        with self.assertRaises(ValueError):
            pipeline.stage_clean("../separate")
        self.assertEqual(sentinel.read_text(), "unchanged")

    def test_linked_roots_batches_and_items_are_refused(self):
        sentinel = self.outside / "raw.json"
        sentinel.write_text("unchanged")
        for linked in (self.data, self.batch, self.item):
            with self.subTest(linked=linked):
                linked.parent.mkdir(parents=True, exist_ok=True)
                self.link(linked, self.outside, directory=True)
                with self.assertRaises(ValueError):
                    pipeline.stage_clean("batch-1")
                with self.assertRaises(ValueError):
                    pipeline.stage_acquire("batch-1", 1)
                self.assertEqual(sentinel.read_text(), "unchanged")
                linked.unlink()
        self.assertEqual(list(self.outside.iterdir()), [sentinel])

    def test_rejects_existing_and_dangling_stage_file_links(self):
        self.item.mkdir(parents=True)
        outside = self.outside / "separate-file"
        outside.write_text("unchanged")
        for path, stage in [
            (self.item / "raw.json", pipeline.stage_prepare),
            (self.item / "prompt.md", pipeline.stage_estimate),
            (self.item / "response.md", pipeline.stage_process),
            (self.item / "parsed.json", pipeline.stage_parse),
            (self.batch / "all_results.json", pipeline.stage_parse),
            (self.batch / "all_results.json", pipeline.stage_render),
        ]:
            with self.subTest(path=path, stage=stage):
                self.link(path, outside)
                with self.assertRaises(ValueError):
                    stage("batch-1")
                self.assertEqual(outside.read_text(), "unchanged")
                path.unlink()
        missing = self.outside / "missing"
        self.link(self.item / "raw.json", missing)
        with self.assertRaises(ValueError):
            pipeline.stage_acquire("batch-1", 1)
        self.assertFalse(missing.exists())

    def test_clean_validates_selection_before_deleting(self):
        self.item.mkdir(parents=True)
        raw = self.item / "raw.json"
        raw.write_text("unchanged")
        with self.assertRaises(ValueError):
            pipeline.stage_clean("batch-1", "")
        self.link(self.batch / "all_results.json", self.outside / "missing")
        with self.assertRaises(ValueError):
            pipeline.stage_clean("batch-1")
        self.assertEqual(raw.read_text(), "unchanged")

    def test_invalid_work_limits_and_zero_items(self):
        with self.assertRaises(ValueError):
            pipeline.stage_acquire("batch-1", limit=-1)
        with self.assertRaises(ValueError):
            pipeline.stage_process("batch-1", max_workers=0)
        self.assertEqual(pipeline.stage_acquire("batch-1", limit=0), [])
        self.assertEqual(list(self.batch.iterdir()), [])

    def test_partial_publication_leaves_existing_result_intact(self):
        self.batch.mkdir(parents=True)
        aggregate = self.batch / "all_results.json"
        aggregate.write_text('[{"id":"prior"}]')
        with patch.object(pipeline.os, "replace", side_effect=OSError("write failed")):
            with self.assertRaises(OSError):
                pipeline.stage_parse("batch-1")
        self.assertEqual(aggregate.read_text(), '[{"id":"prior"}]')
        self.assertEqual(list(self.batch.iterdir()), [aggregate])

    def test_linked_data_is_neither_reused_nor_deleted(self):
        self.item.mkdir(parents=True)
        protected = self.outside / "separate.json"
        protected.write_text("unchanged")
        raw = self.item / "raw.json"
        try:
            raw.hardlink_to(protected)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"hard links unavailable: {exc}")
        with self.assertRaises(ValueError):
            pipeline.stage_prepare("batch-1")
        with self.assertRaises(ValueError):
            pipeline.stage_clean("batch-1")
        self.assertTrue(raw.exists())
        self.assertEqual(protected.read_text(), "unchanged")

    def test_render_rejects_linked_output_paths(self):
        self.batch.mkdir(parents=True)
        (self.batch / "all_results.json").write_text("[]")
        for path in (self.output, self.output / "batch-1", self.output / "batch-1/index.html"):
            path.parent.mkdir(parents=True, exist_ok=True)
            leaf = path.name == "index.html"
            self.link(path, self.outside / "index.html" if leaf else self.outside, directory=not leaf)
            with self.assertRaises(ValueError):
                pipeline.stage_render("batch-1")
            path.unlink()
            self.assertEqual(list(self.outside.iterdir()), [])

    def test_normal_batch_cache_render_and_partial_cleanup(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "all", "--batch-id", "batch-1", "--limit", "2"],
            cwd=self.root, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("mock", result.stdout.lower())
        self.assertEqual(len(json.loads((self.batch / "all_results.json").read_text())), 2)
        self.assertIn("mock", (self.output / "batch-1/index.html").read_text().lower())
        self.assertIn("mock", (self.item / "response.md").read_text().lower())
        self.assertEqual(pipeline.stage_prepare("batch-1"), 0)
        self.assertEqual(pipeline.stage_process("batch-1"), [])
        self.assertEqual(pipeline.stage_clean("batch-1", "process"), 5)
        self.assertTrue((self.item / "prompt.md").exists())
        self.assertFalse((self.item / "response.md").exists())
        self.assertEqual(pipeline.stage_clean("batch-1", "process"), 0)

    def test_explicit_empty_cli_batch_id_cannot_select_today(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "acquire", "--batch-id", ""],
            cwd=self.root, capture_output=True, text=True, timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.data.exists())

    def test_partial_batch_and_rejected_record_recovery(self):
        first, other = pipeline.stage_acquire("batch-1", limit=2)
        pipeline.stage_prepare("batch-1")
        pipeline.stage_process("batch-1", max_workers=1)
        response = first / "response.md"
        response.rename(first / "response.unavailable")
        partial = pipeline.stage_parse("batch-1")
        self.assertEqual([row["id"] for row in partial], [other.name])
        retried = pipeline.stage_process("batch-1", max_workers=1)
        self.assertEqual([(item, error) for item, _, error in retried], [(first.name, None)])

        good = response.read_bytes()
        for bad in [good.replace(b"Rating: 7", b"Rating: -4"), b"\xff"]:
            response.write_bytes(bad)
            rejected, accepted = pipeline.stage_parse("batch-1")
            self.assertTrue(rejected["parse_errors"])
            self.assertIsNone(rejected["score"])
            self.assertEqual(accepted["parse_errors"], [])
            self.assertEqual(accepted["confidence"], "medium")
            self.assertIn("Rejected", pipeline.stage_render("batch-1").read_text())

        response.write_bytes(good)
        restored = pipeline.stage_parse("batch-1")
        self.assertEqual([(r["score"], r["confidence"], r["parse_errors"]) for r in restored],
                         [(7, "medium", []), (7, "medium", [])])
        self.assertNotIn("Rejected", pipeline.stage_render("batch-1").read_text())
        self.assertEqual(pipeline.stage_process("batch-1"), [])

    def test_invalid_cached_response_causes_unsuccessful_cli_parse(self):
        self.item.mkdir(parents=True)
        (self.item / "response.md").write_text("unparseable", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "parse", "--batch-id", "batch-1"],
            cwd=self.root, capture_output=True, text=True, timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("parse_errors", result.stderr)
        rejected, = json.loads((self.batch / "all_results.json").read_text())
        self.assertTrue(rejected["parse_errors"])
        self.assertIsNone(rejected["score"])
