"""Offline checks for both public draft-generation paths."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from reasoning_trace_optimizer.models import (
    AnalysisResult,
    LoopIteration,
    LoopResult,
    ReasoningTrace,
)
from reasoning_trace_optimizer.skill_generator import SkillGenerator


class DraftTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        with patch("reasoning_trace_optimizer.skill_generator.anthropic.Anthropic"):
            self.generator = SkillGenerator(api_key="unused")
        self.request = self.generator.client.messages.create
        self.analysis = AnalysisResult("t1", overall_score=42, recommendations=["Check the ID"])
        self.loop = LoopResult(
            task="Verify the account",
            iterations=[
                LoopIteration(1, ReasoningTrace("t1", "task", "First"), self.analysis, None)
            ],
            final_prompt="Revised",
            initial_score=42,
            final_score=35,
            total_iterations=1,
        )
        self.content = {
            "title": "Verify account ownership",
            "description": 'Compare "account: id" with the request at C:\\records.',
            "body": "Read the original ID.\n\nIf it differs, hold the write.",
        }
        self.reply(json.dumps(self.content))

    def reply(self, text):
        self.request.return_value.content = [SimpleNamespace(type="text", text=text)]

    def test_loop_keeps_metadata_out_of_instructions(self):
        path = Path(self.generator.generate(self.loop, "check-id", str(self.out), "Verify ID"))
        self.assertEqual(
            path.read_text(),
            "---\nname: check-id\ndescription: " + json.dumps(self.content["description"])
            + "\n---\n\n# Verify ID\n\n" + self.content["body"] + "\n",
        )
        refs = path.parent / "references"
        self.assertEqual(json.loads((refs / "optimization_summary.json").read_text())["final_score"], 35)
        self.assertEqual((refs / "optimized_prompt.txt").read_text(), "Revised")

    def test_analysis_only_has_no_improvement_claim(self):
        self.reply("```json\n" + json.dumps(self.content) + "\n```")
        path = Path(self.generator.generate_from_analysis(
            [self.analysis], "check-id", "Verify ID", str(self.out)
        ))
        self.assertIn("# Verify account ownership", path.read_text())
        refs = path.parent / "references"
        summary = json.loads((refs / "optimization_summary.json").read_text())
        self.assertEqual(summary["analyses"], [{"trace_id": "t1", "score": 42}])
        self.assertNotIn("improvement", summary)
        self.assertFalse((refs / "optimized_prompt.txt").exists())

    def test_invalid_response_never_replaces_existing_instructions(self):
        path = self.out / "check-id" / "SKILL.md"
        path.parent.mkdir()
        path.write_text("reviewed")
        for text in [
            "invalid", "null", "{}", "[]",
            json.dumps(dict(self.content, description="first\nextra: injected")),
            json.dumps(dict(self.content, title="title\n# New")),
            json.dumps(dict(self.content, body="   ")),
            json.dumps(dict(self.content, body="## When to Activate\nSearch")),
            json.dumps(dict(self.content, body="## When to **Activate**\n\nRun the test.")),
            json.dumps(dict(self.content, body="<!-- empty -->")),
            json.dumps(dict(self.content, body="# Instructions")),
            json.dumps(dict(self.content, body=["text"])),
        ]:
            with self.subTest(reply=text):
                self.reply(text)
                with self.assertRaises(ValueError):
                    self.generator.generate(self.loop, "check-id", str(self.out))
                self.assertEqual(path.read_text(), "reviewed")

    def test_bad_inputs_fail_before_a_model_request(self):
        for name in ["../outside", "/abs", "name\nextra", "a--b", "a" * 65]:
            with self.assertRaises(ValueError):
                self.generator.generate(self.loop, name, str(self.out))
        with self.assertRaises(ValueError):
            self.generator.generate_from_analysis([], "check-id", "task", str(self.out))
        self.request.assert_not_called()

    def test_linked_reference_directory_cannot_redirect_output(self):
        package = self.out / "check-id"
        package.mkdir()
        (package / "references").symlink_to(self.out, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.generator.generate(self.loop, "check-id", str(self.out))
        self.assertFalse((self.out / "optimization_summary.json").exists())
