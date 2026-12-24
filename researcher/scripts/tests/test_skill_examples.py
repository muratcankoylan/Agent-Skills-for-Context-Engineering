"""Run published data examples through their offline helpers. Never execute Markdown."""

import json
from pathlib import Path
import sys
import unittest

from markdown_it import MarkdownIt
import yaml

from researcher.benchmarks.effectiveness.retention import grade


SKILLS = Path(__file__).resolve().parents[3] / "skills"
HELPERS = ("multi-agent-patterns", "retrieval-diagnostics", "mid-run-steering", "context-degradation")
sys.path[:0] = [str(SKILLS / name / "scripts") for name in HELPERS]
try:
    from audit_retrieval import reports
    from coordination import Handoff, Reply, check_order_event
    from degradation_detector import summarize
    from replan import replan, unique_keys
finally:
    del sys.path[:len(HELPERS)]


def data_blocks(document: str, language: str) -> list[str]:
    tokens = MarkdownIt().parse((SKILLS / document).read_text(encoding="utf-8"))
    return [token.content for token in tokens if token.type == "fence" and token.info == language]


class SkillExampleTests(unittest.TestCase):
    def test_retention_captures_and_incomplete_answers(self):
        expected = grade.load("key.json")
        self.assertEqual(grade.load("tasks.json").keys(), expected.keys())
        for condition in ("none", "earlier", "preview", "revised"):
            with self.subTest(condition=condition):
                missed = grade.mismatches(expected, grade.load(f"{condition}.json"))
                self.assertEqual(missed, ["advanced-evaluation"] if condition == "earlier" else [])
        for wrong in ({}, {"test": [1]}, {"test": [True, True]}, {"test": [False]}):
            self.assertEqual(grade.mismatches({"test": [True]}, wrong), ["test"])
        with self.assertRaises(ValueError):
            grade.mismatches(expected, {"extra": [1]})
        with self.assertRaises(ValueError):
            grade.unique([("test", [True]), ("test", [False])])

    def test_both_writer_assignments_reject_late_delivery_and_verify_retry(self):
        entry = "multi-agent-patterns/SKILL.md"
        event, = data_blocks(entry, "json")
        for document in (entry, "multi-agent-patterns/references/frameworks.md"):
            with self.subTest(document=document):
                assignment, = data_blocks(document, "yaml")
                packet = yaml.safe_load(assignment)
                required = {"task", "worker", "revision", "attempt", "max_attempts"}
                self.assertLessEqual(required, packet.keys())
                job = Handoff(packet["task"], packet["worker"], packet["revision"],
                              packet["max_attempts"], check_order_event)
                # Use the sender and task from the writer fixture independently of the packet.
                first = Reply("inspect-writer", json.loads(event)["schema"], packet["attempt"], event)
                self.assertEqual(job.timeout(first.attempt), "retry")
                self.assertEqual(job.receive("writer", first), "ignored: closed or unexpected attempt")
                self.assertIsNone(job.accepted)
                retry = Reply(first.task, first.revision, first.attempt + 1, event)
                self.assertEqual(retry.attempt, job.max_attempts)
                self.assertEqual(job.receive("writer", retry), "verified")
                self.assertEqual(job.accepted, retry)

    def test_retrieval_loses_the_exception_despite_a_correct_answer(self):
        trace, = data_blocks("retrieval-diagnostics/references/trace-format.md", "json")
        report, = reports(trace.splitlines())
        self.assertEqual(report["answer"], "correct")
        self.assertEqual(report["scope"], "within")
        self.assertEqual(report["first_gap"], "packed")
        self.assertEqual(report["missing"], [["exception"], None])

    def test_steering_matches_the_published_decisions(self):
        request, expected = data_blocks("mid-run-steering/references/steering.md", "json")
        snapshot = json.loads(request, object_pairs_hook=unique_keys)
        self.assertEqual(replan(snapshot), json.loads(expected, object_pairs_hook=unique_keys))
        snapshot["inputs"]["records"] = "changed"
        self.assertEqual(replan(snapshot)["decisions"], {
            "table": "invalidate", "render": "stop", "notify": "reconcile", "announce": "stop",
        })

    def test_draft_filter_loses_historical_support_and_has_a_missing_replay(self):
        contrast, = data_blocks("context-degradation/references/patterns.md", "jsonl")
        result = summarize(json.loads(line) for line in contrast.splitlines())
        self.assertEqual(result["release"]["checks"]["answer"]["gain"], 1)
        history = result["history"]
        self.assertEqual(history["checks"]["answer"]["both_passed"], 1)
        self.assertEqual(history["checks"]["source"]["regression"], 1)
        self.assertEqual(history["checks"]["state"]["unknown"], 1)
        self.assertEqual(history["missing"]["variant"], [2])
