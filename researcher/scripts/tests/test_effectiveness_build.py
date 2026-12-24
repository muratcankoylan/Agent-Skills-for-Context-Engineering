"""Replay the policy-writing study and test the corrected key against regressions."""

import hashlib
import json
import unittest
from pathlib import Path

from researcher.benchmarks.effectiveness.controller import grade

BASE = Path(grade.__file__).parent


class PolicyTest(unittest.TestCase):
    def test_frozen_inputs_and_both_scores(self):
        for filename, digest in [
            ("cases.py", "7ea448230c4e7ee35cb5734028beccf6e58f5922eb4ee324e0173234b419b995"),
            ("task.md", "ff9434c10cbc4769485cffc6392714beb13ca39eba762b563cc4c6d88133ef39"),
        ]:
            self.assertEqual(hashlib.sha256((BASE / filename).read_bytes()).hexdigest(), digest)
        arms = json.loads((BASE / "captures.json").read_text())
        self.assertEqual(set(arms), {"control", "previous", "new"})
        for capture in arms.values():
            results = capture["outcomes"]
            self.assertEqual(sum(grade.grade(results, original=True).values()), 7)
            self.assertEqual(sum(grade.grade(results).values()), 10)
            results["withdrawal"]["decisions"]["notify"] = "stop"
            self.assertFalse(grade.grade(results)["withdrawal"])
            results["original"]["preserved"] = False
            self.assertFalse(grade.grade(results)["original"])
            del results["lost_log"]
            with self.assertRaises(ValueError):
                grade.grade(results)
