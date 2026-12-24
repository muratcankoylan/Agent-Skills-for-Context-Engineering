"""Evidence coverage, access boundaries and ambiguous traces."""

import json
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[3] / "skills/retrieval-diagnostics/scripts/audit_retrieval.py"
sys.path.insert(0, str(SCRIPT.parent))
try:
    from audit_retrieval import STAGES, audit
finally:
    sys.path.pop(0)


def trace(**changes):
    return {
        "case": "build", "support": [["a", "b"], ["c", "d"]], "answer": "incorrect",
        **{name: list("abcd") for name in STAGES}, **changes,
    }


class CoverageTests(unittest.TestCase):
    def test_all_possible_drop_points_for_two_alternative_routes(self):
        # Each route fails when its first dependency goes. Coverage lasts until
        # the last intact route fails, including when it survives every stage.
        boundaries = [*STAGES, None]
        for stops in product(range(len(boundaries)), repeat=4):
            stages = {stage: [item for item, stop in zip("abcd", stops) if stop > i]
                      for i, stage in enumerate(STAGES)}
            expected = max(min(stops[:2]), min(stops[2:]))
            result = audit(trace(**stages))
            self.assertEqual(result["first_gap"], boundaries[expected], stops)
            self.assertEqual(result["scope"], "within")
            self.assertFalse(result["added_at"])

    def test_half_of_each_path_cannot_support_a_correct_answer(self):
        pair = ["a", "c"]
        result = audit(trace(retrieved=pair, packed=pair, rendered=pair, answer="correct"))
        self.assertEqual(result["answer"], "correct")
        self.assertEqual(result["coverage"]["rendered"], "incomplete")
        self.assertEqual(result["missing"], [["b"], ["d"]])
        self.assertEqual(result["first_gap"], "retrieved")

    def test_wrong_answer_with_an_alternate_path_intact(self):
        result = audit(trace(packed=["c", "d"], rendered=["c", "d"]))
        self.assertEqual(result["coverage"]["rendered"], "complete")
        self.assertIsNone(result["first_gap"])
        self.assertEqual(result["answer"], "incorrect")

    def test_permissions_can_remove_all_paths_without_a_breach(self):
        row = trace(**{name: ["a"] for name in STAGES[1:]}, answer="abstained")
        result = audit(row)
        self.assertEqual(result["first_gap"], "eligible")
        self.assertIsNone(result["missing"])
        self.assertEqual(result["scope"], "within")

    def test_do_not_suggest_reading_a_restricted_or_already_lost_id(self):
        row = trace(eligible=list("abc"), indexed=list("abc"), retrieved=list("ab"),
                    packed=["a"], rendered=[])
        result = audit(row)
        self.assertEqual(result["missing"], [["b"], None])
        self.assertEqual(result["first_gap"], "packed")

    def test_distractor_outside_scope_is_a_violation_even_if_later_removed(self):
        row = trace(eligible=list("ab"), indexed=None, retrieved=list("abc"),
                    packed=list("ab"), rendered=list("ab"), answer="correct")
        result = audit(row)
        self.assertEqual(result["scope"], "violation")
        self.assertEqual(result["added_at"], ["retrieved"])
        self.assertEqual(result["coverage"]["rendered"], "complete")
        self.assertEqual(result["first_gap"], "unknown")

    def test_rehydration_requires_a_separate_pass(self):
        result = audit(trace(retrieved=list("ab"), packed=[], rendered=list("ab")))
        self.assertEqual(result["scope"], "within")
        self.assertEqual(result["added_at"], ["rendered"])
        self.assertEqual(result["first_gap"], "unknown")

    def test_unobserved_is_distinct_from_observed_empty(self):
        result = audit(trace(indexed=None, retrieved=[], packed=[], rendered=[], answer=None))
        self.assertEqual(result["coverage"]["indexed"], "unknown")
        self.assertEqual(result["coverage"]["retrieved"], "incomplete")
        self.assertEqual(result["first_gap"], "unknown")
        self.assertEqual(result["scope"], "unknown")
        self.assertIsNone(result["answer"])
        self.assertEqual(audit(trace(rendered=None))["first_gap"], "unknown")
        self.assertEqual(audit(trace(rendered=[]))["first_gap"], "rendered")
        self.assertEqual(audit(trace(indexed=None, rendered=[]))["first_gap"], "rendered")
        self.assertEqual(audit(trace(source=None, eligible=None))["scope"], "unknown")

    def test_no_reviewer_labels_means_unknown_coverage(self):
        result = audit(trace(support=None, rendered=[]))
        self.assertEqual(set(result["coverage"].values()), {"unknown"})
        self.assertEqual(result["first_gap"], "unknown")

    def test_malformed_records_do_not_turn_into_misses(self):
        for bad in (
            trace(support=[]), trace(support=[[]]), trace(support=[["a", "a"]]),
            trace(support=[["b", "a"], ["a", "b"]]), trace(support=["a"]),
            trace(answer=False), trace(extra=True), trace(case=" "), trace(indexed="a"),
            trace(packed=[1]), trace(source=["a "]), trace(source=["a", "a"]),
            trace(source=[{}]), trace(rendered=[None]), {}, [],
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                audit(bad)


class CommandTests(unittest.TestCase):
    def run_cli(self, arg, data=None):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), arg], input=data,
                              capture_output=True, text=True, timeout=10)

    def test_installed_example_replays_from_stdin_and_file(self):
        examples = self.run_cli("--example")
        examples.check_returncode()
        result = self.run_cli("-", examples.stdout)
        result.check_returncode()
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([r["first_gap"] for r in rows], ["packed", "unknown", None])
        self.assertEqual(rows[0]["missing"], [["exception"], None])
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "observations.jsonl"
            file.write_text(examples.stdout, encoding="utf-8")
            self.assertEqual(self.run_cli(str(file)).stdout, result.stdout)

    def test_invalid_batch_never_prints_partial_success(self):
        valid = json.dumps(trace())
        for data in ("", valid + "\n{", valid + "\n" + valid, '{"case":"extra",' + valid[1:]):
            with self.subTest(data=data):
                result = self.run_cli("-", data)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
                self.assertIn("error:", result.stderr)


if __name__ == "__main__":
    unittest.main()
