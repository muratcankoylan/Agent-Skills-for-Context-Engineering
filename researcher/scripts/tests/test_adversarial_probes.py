"""Adversarial checks must fail when the target validator stops enforcing its gate."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from researcher.scripts import artifact_store

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import run_benchmarks as harness
finally:
    sys.path.pop(0)


class AdversarialProbeTests(unittest.TestCase):
    def setUp(self):
        # The CLI imports by filename. Keep the package's ContractError identity in discovery.
        self.enterContext(patch.dict(sys.modules, {"artifact_store": artifact_store}))

    def test_real_controls_and_mutations_recorded_together(self):
        with TemporaryDirectory() as tmp:
            history = Path(tmp) / "history.jsonl"
            append = harness.loop_common.append_jsonl
            with patch.object(harness.loop_common, "append_jsonl",
                              side_effect=lambda _, report: append(history, report)):
                result = harness.run_benchmarks(record=True)
            self.assertEqual(json.loads(history.read_text(encoding="utf-8")), result)
        check = result["checks"][-1]
        self.assertTrue(check["passed"], check["failures"])
        self.assertEqual(set(check["probes"]), set(harness.load_goldens()))
        for probe in check["probes"].values():
            self.assertTrue(probe["observations"])
            self.assertTrue(probe["human_review"])
        novelty = check["probes"]["adv-duplicate-mechanism-reworded"]["observations"]
        self.assertEqual(novelty["control"], "pass")
        self.assertEqual(novelty["top_mechanism"], "anchored-iterative-summary")
        self.assertGreater(novelty["mechanism_score"], novelty["corpus_score"])

    def test_matching_labels_do_not_mask_a_disabled_validator(self):
        with patch.object(harness.Validator, "validate_source_eval_shape", return_value=None):
            result = harness.evaluate_scenarios(harness.load_scenarios())
        self.assertFalse(result["passed"])
        self.assertEqual({failure["scenario_id"] for failure in result["failures"]}, {
            "adv-wrong-rubric-math", "adv-credible-generic-source", "adv-high-novelty-weak-evidence"
        })

    def test_rejecting_everything_fails_the_control(self):
        with patch.object(harness, "source_errors", return_value=["weighted_total 1.6 does not match recomputed 1.800"]):
            self.assertFalse(harness.wrong_total()[0])

    def test_rejecting_retrieval_alone_does_not_prove_citation_check(self):
        with patch.object(harness.RunValidator, "validate_proposal", return_value=None):
            passed, errors = harness.unretrieved_evidence()
        self.assertFalse(passed)
        self.assertTrue(errors["failed"])
        self.assertTrue(errors["partial"])

    def test_rubric_lock_required_even_under_broad_edit_permission(self):
        with patch.object(harness.research_loop, "LOCKED_SURFACES", []):
            self.assertFalse(harness.locked_rubric()[0])
        with patch.object(artifact_store.EditableSurfacePolicy, "enforce", return_value=None):
            self.assertFalse(harness.locked_rubric()[0])

    def test_scenario_and_golden_alone_cannot_introduce_a_gate(self):
        scenario = {"scenario_id": "unsupported", "expected_gate": "content_reject"}
        with patch.object(harness, "load_goldens", return_value={"unsupported": scenario}):
            result = harness.evaluate_scenarios([scenario, scenario])
        self.assertFalse(result["passed"])
        unsupported = [row["reason"] for row in result["failures"] if row["scenario_id"] == "unsupported"]
        self.assertEqual(unsupported, ["missing probe", "duplicate scenario"])

    def test_missing_dependencies_report_failures_in_json(self):
        run = subprocess.run(
            [sys.executable, "-E", "-S", harness.__file__, "--json"],
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(run.returncode, 1, run.stderr)
        failures = json.loads(run.stdout)["checks"][-1]["failures"]
        self.assertEqual({row["scenario_id"] for row in failures},
                         {"adv-verbose-no-behavior", "adv-self-approved-rubric-change"})
        for failure in failures:
            self.assertIn("requirements-dev.txt", failure["reason"])
