"""Matched replay counts, including missing observations and mixed outcomes."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[3] / "skills/context-degradation/scripts/degradation_detector.py"
sys.path.insert(0, str(SCRIPT.parent))
try:
    from degradation_detector import summarize
finally:
    sys.path.pop(0)


class ContrastTests(unittest.TestCase):
    def setUp(self):
        self.row = {
            "case": "affected", "repeat": 1,
            "baseline": {"answer": False, "source": True, "state": None},
            "variant": {"answer": True, "source": False, "state": True},
        }

    def test_repeated_replays_and_clean_control_stay_separate(self):
        report = summarize([
            self.row,
            {**self.row, "repeat": 2, "variant": self.row["baseline"]},
            {**self.row, "case": "control", "baseline": self.row["variant"],
             "variant": self.row["baseline"]},
        ])
        observed = report["affected"]
        self.assertEqual(observed["paired"], 2)
        self.assertEqual(observed["checks"], {
            "answer": {"gain": 1, "both_failed": 1},
            "source": {"regression": 1, "both_passed": 1},
            "state": {"unknown": 2},
        })
        self.assertEqual(report["control"]["checks"]["answer"], {"regression": 1})

    def test_missing_pairs_remain_visible(self):
        report = summarize([self.row, {**self.row, "repeat": 2, "variant": None}])["affected"]
        self.assertEqual((report["planned"], report["paired"]), (2, 1))
        self.assertEqual(report["missing"]["variant"], [2])
        self.assertEqual(report["checks"]["answer"], {"gain": 1})

    def test_reject_invalid_or_duplicate_observations(self):
        for change in [
            {"repeat": True}, {"case": ""}, {"baseline": {}}, {"variant": "pass"},
            {"variant": {**self.row["variant"], "answer": 1}}, {"extra": "unknown"},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                summarize([{**self.row, **change}])
        for rows in [[], [self.row, self.row]]:
            with self.assertRaises(ValueError):
                summarize(rows)

    def test_cli_never_reports_partial_results(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "observations.jsonl"
            valid = json.dumps(self.row)
            for content, ok in [(valid, True), (valid + '\n{"case": "x", ' + valid[1:], False)]:
                source.write_text(content, encoding="utf-8")
                result = subprocess.run([sys.executable, "-I", str(SCRIPT), str(source)],
                                        capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode == 0, ok)
                if ok:
                    self.assertEqual(json.loads(result.stdout), summarize([self.row]))
                else:
                    self.assertFalse(result.stdout)
                    self.assertIn("duplicate JSON key", result.stderr)


if __name__ == "__main__":
    unittest.main()
