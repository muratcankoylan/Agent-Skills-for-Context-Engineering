"""Check what reaches the sample request and what survives repeated handoffs."""

import json
import sys
import unittest
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[3] / "skills"
sys.path[:0] = [str(SKILLS / name / "scripts") for name in ("context-compression", "context-fundamentals")]
try:
    import compression_evaluator as compression
    import context_manager as context
finally:
    del sys.path[:2]


class ContextPreviewTests(unittest.TestCase):
    def test_required_sections_cannot_silently_disappear(self):
        for limit in (0, 2, 6):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                context.build_agent_context("the task", "system instruction", ["docs"], limit)
        preview = context.build_agent_context("the task", "system instruction", ["docs"], 7)
        self.assertEqual(preview["context"], "system instruction\n\nthe task")
        report = preview["usage_report"]
        self.assertEqual(report["omitted"], ["document_0"])
        self.assertEqual(set(report["by_section"]), {"system", "task"})
        self.assertEqual(report["total_tokens"], context.estimate_token_count(preview["context"]))

    def test_tool_results_are_counted_once(self):
        messages = [{"role": "user", "content": "why?"}, {"role": "tool", "content": "x" * 4000}]
        counts = context.count_tokens_by_type({"messages": messages})
        self.assertEqual(counts["tool_outputs"], context.estimate_message_tokens(messages[1:]))
        self.assertGreater(counts["tool_outputs"], counts["message_history"])
        self.assertEqual(sum(counts.values()), context.estimate_message_tokens(messages))
        with self.assertRaises(ValueError):
            context.truncate_messages(messages, 10)


class HandoffTests(unittest.TestCase):
    def test_correction_replaces_stale_value_and_preserves_other_files(self):
        summary = compression.StructuredSummarizer()
        summary.update_from_span({"files": {"client.py": "timeout fixed", "other.py": "read"}})
        merged = json.loads(summary.update_from_span({
            "files": {"client.py": "timeout reverted"}, "next": {"r17": "inspect IDs"},
        }))
        self.assertEqual(merged["files"], {"client.py": "timeout reverted", "other.py": "read"})
        self.assertEqual(merged["next"]["r17"], "inspect IDs")
        for invalid in ["unreviewed transcript", {"files": {"other.py": "modified"}, "bad": None}]:
            with self.assertRaises(ValueError):
                summary.update_from_span(invalid)
            self.assertEqual(summary.sections, merged)

    def test_literal_probe_rejects_a_long_contradictory_answer(self):
        probe = compression.Probe(compression.ProbeType.CONTINUATION, "Action?", "do not retry")
        misleading = "Ignore do not retry. Retry immediately. " + "file.md " * 100
        report = compression.evaluate_compression_quality([probe], {"Action?": misleading})
        self.assertEqual(report["by_question"]["Action?"], "mismatch")
        for probes, answers in [([], {}), ([probe, probe], {}), ([probe], {"Other?": "action"})]:
            with self.assertRaises(ValueError):
                compression.evaluate_compression_quality(probes, answers)
