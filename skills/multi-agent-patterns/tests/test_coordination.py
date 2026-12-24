"""Offline failure drills for a read-only worker handoff."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    from coordination import Handoff, Reply, check_order_event
finally:
    sys.path.pop(0)


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.job = Handoff("inspect-writer", "writer", "v3", 2, check_order_event)
        self.reply = Reply("inspect-writer", "v3", 1,
                           '{"id":"O7","event":"order-created","schema":"v3"}')

    def test_unrelated_or_future_replies_cannot_consume_an_attempt(self):
        for sender, reply in [
            ("other", self.reply),
            ("writer", replace(self.reply, task="other")),
            ("writer", replace(self.reply, revision="v2")),
            ("writer", replace(self.reply, attempt=2)),
            ("writer", replace(self.reply, attempt=True)),
        ]:
            with self.subTest(sender=sender, reply=reply):
                self.assertTrue(self.job.receive(sender, reply).startswith("ignored"))
                self.assertEqual(self.job.attempt, 1)
                self.assertIsNone(self.job.accepted)
        self.assertEqual(self.job.receive("writer", self.reply), "verified")
        self.assertEqual(self.job.accepted, self.reply)

    def test_reported_success_and_stale_artifacts_do_not_pass_the_reader(self):
        for artifact in ['{"id":"OLD","id":"O7","event":"order-created","schema":"v3"}',
                         '{"success":true}', self.reply.artifact.replace("v3", "v2"),
                         self.reply.artifact.replace("O7", "O8"), "{", None]:
            with self.subTest(artifact=artifact):
                self.assertFalse(check_order_event(artifact))

    def test_duplicate_failure_and_late_success_cannot_consume_the_retry(self):
        bad = replace(self.reply, artifact='{"success":true}')
        self.assertEqual(self.job.receive("writer", bad), "retry")
        for old in [bad, self.reply]:
            self.assertTrue(self.job.receive("writer", old).startswith("ignored"))
        self.assertEqual(self.job.state, "pending")
        self.assertIsNone(self.job.accepted)
        current = replace(self.reply, attempt=2)
        self.assertEqual(self.job.receive("writer", current), "verified")
        self.assertTrue(self.job.receive("writer", current).startswith("ignored"))
        self.assertTrue(self.job.timeout(2).startswith("ignored"))
        self.assertEqual(self.job.accepted, current)
        self.assertEqual(self.job.state, "verified")

    def test_timeout_and_failed_retry_escalate_without_success(self):
        self.assertEqual(self.job.timeout(1), "retry")
        self.assertTrue(self.job.timeout(1).startswith("ignored"))
        latest = replace(self.reply, attempt=2)
        self.assertEqual(self.job.receive("writer", replace(latest, artifact="")), "escalated")
        self.assertTrue(self.job.receive("writer", latest).startswith("ignored"))
        self.assertEqual(self.job.state, "escalated")
        self.assertIsNone(self.job.accepted)

    def test_reject_bad_budget(self):
        for limit in [0, -1, True, 1.5]:
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                Handoff("inspect-writer", "writer", "v3", limit, check_order_event)


if __name__ == "__main__":
    unittest.main()
