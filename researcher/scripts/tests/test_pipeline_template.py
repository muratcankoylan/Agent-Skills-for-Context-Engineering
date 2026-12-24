"""Regression cases for the local project-development demo's storage boundary."""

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
