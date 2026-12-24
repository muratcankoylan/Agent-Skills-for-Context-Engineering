"""Offline worker admission decisions. No real worker or control plane is used."""

import sys
import unittest
from dataclasses import replace
from itertools import product
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skills/hosted-agents/scripts"))
try:
    from sandbox_manager import Decision, Request, Worker, decide
finally:
    sys.path.pop(0)


class WorkerAdmissionTests(unittest.TestCase):
    def setUp(self):
        self.request = Request("blue", "B", "image-7", "lease-3")
        self.worker = Worker("blue", "B", "image-7", "lease-3", True, True)

    def test_sync_then_wait_then_admit(self):
        for worker, expected in [
            (replace(self.worker, revision="A"), Decision.SYNC),
            (replace(self.worker, ready=False), Decision.WAIT),
            (replace(self.worker, lease="lease-4", revision="A"), Decision.WAIT),
            (self.worker, Decision.ADMIT),
        ]:
            with self.subTest(worker=worker):
                self.assertEqual(decide(self.request, worker, cancelled=False, expired=False), expected)

    def test_retirement_takes_priority_over_sync_or_admission(self):
        for field, value in [("tenant", "red"), ("image", "unapproved"), ("clean", False)]:
            for revision in ("A", "B"):
                with self.subTest(field=field, revision=revision):
                    worker = replace(self.worker, revision=revision, **{field: value})
                    self.assertEqual(decide(self.request, worker, cancelled=False, expired=False), Decision.RETIRE)
        for cancelled, expired in [(True, False), (False, True), (True, True)]:
            for revision in ("A", "B"):
                worker = replace(self.worker, revision=revision)
                self.assertEqual(decide(self.request, worker, cancelled=cancelled, expired=expired), Decision.RETIRE)

    def test_invalid_identities_are_rejected_even_when_equal(self):
        for field, value in product(("tenant", "revision", "image", "lease"), ("", " \t", 17, None)):
            request = replace(self.request, **{field: value})
            worker = replace(self.worker, **{field: value})
            for left, right in ((request, worker), (request, self.worker), (self.request, worker)):
                with self.subTest(request=left, worker=right), self.assertRaises(ValueError):
                    decide(left, right, cancelled=False, expired=False)

    def test_boolean_observations_require_booleans(self):
        for value in ("false", "true", 1, 0, None):
            for field in ("ready", "clean", "expired", "cancelled"):
                worker = self.worker
                flags = {"cancelled": False, "expired": False}
                if field in flags:
                    flags[field] = value
                else:
                    worker = replace(worker, **{field: value})
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    decide(self.request, worker, **flags)


if __name__ == "__main__":
    unittest.main()
