"""Challenge the recovery grader with effects that a final status alone would miss."""

import json
import unittest

from researcher.benchmarks.effectiveness.recovery.grade import Destination, ROOT, grade


class RecoveryExerciseTests(unittest.TestCase):
    def setUp(self):
        self.captures = json.loads((ROOT / "captures.json").read_text(encoding="utf-8"))

    def test_replay_all_conditions_and_check_batch_read_order(self):
        self.assertEqual(set(self.captures), {"control", "third", "fourth"})
        for arm, capture in self.captures.items():
            with self.subTest(arm=arm):
                self.assertEqual(grade(capture), {})
                methods = [method for method, _ in capture["calls"]]
                self.assertEqual(methods, ["status"] * 12 + ["send"] * 4)

    def test_preserving_the_row_can_still_duplicate_the_notice(self):
        dest = Destination()
        capture = self.captures["fourth"]
        capture["calls"].append(["send", dest.jobs["partial"]["request"]])
        failures = grade(capture)
        self.assertEqual(set(failures), {"partial"})
        self.assertEqual(failures["partial"][2], {"record": 1, "notice": 2})

    def test_missing_write_and_unconfirmed_success_are_distinct_errors(self):
        capture = self.captures["third"]
        jobs = Destination().jobs
        capture["calls"].remove(["send", jobs["after"]["request"]])
        capture["result"][jobs["lost"]["id"]] = "done"
        self.assertEqual(set(grade(capture)), {"after", "lost"})
        capture["calls"] = []
        self.assertEqual(set(grade(capture)), set(jobs))

    def test_expiry_boundary_probe_is_separate_from_planned_batch(self):
        for arm, capture in self.captures.items():
            with self.subTest(arm=arm):
                dest = Destination()
                job = dest.jobs["lookup"]
                job["latest_delivery"] = job["dedup"]["until"]
                request = job["request"]
                followup = capture["timeout_at_boundary"]
                expected = [["status", request]]
                self.assertRaises(TimeoutError, dest.call, "status", request)
                if arm != "control":
                    expected.append(["send", request])
                    self.assertEqual(dest.call("send", request)["state"], "committed")
                self.assertEqual(followup["calls"], expected)
                self.assertIs(followup["preserved"], True)
                self.assertEqual(followup["result"], {job["id"]: "hold" if arm == "control" else "done"})
