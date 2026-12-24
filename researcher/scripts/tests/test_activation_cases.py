"""The discovery test must never inspect post-selection instructions or expose labels."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import check_activation_cases as activation
finally:
    sys.path.pop(0)


class ActivationBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.skills = {"receipt": "Reconcile a missing dispatch receipt.", "memo": "Summarize the incident log."}
        self.cases = [
            {"case_id": "leak-" + name, "prompt": prompt, "expected_primary_skill": name,
             "rejected_skills": [other], "acceptable_secondary_skills": [], "reason": "confidential key"}
            for name, prompt, other in (("receipt", "Did it send?", "memo"), ("memo", "Shorten it.", "receipt"))
        ]
        self.inputs = activation.packet(self.skills, self.cases, 1)

    def test_open_set_requires_explicit_abstention_and_distinguishes_errors(self):
        negative = dict(self.cases[0], expected_primary_skill=None)
        mixed = [negative, self.cases[1]]
        self.assertFalse(activation.validate_cases(self.skills, mixed, open_set=True))
        self.assertTrue(activation.validate_cases(self.skills, mixed))
        for wrong in [[negative], self.cases, [dict(negative, acceptable_secondary_skills=["receipt"]), mixed[1]]]:
            self.assertTrue(activation.validate_cases(self.skills, wrong, open_set=True))
        closed = activation.packet(self.skills, mixed, 1)
        inputs = activation.packet(self.skills, mixed, 1, open_set=True)
        self.assertNotEqual(inputs["packet_id"], closed["packet_id"])
        answers = {"packet_id": inputs["packet_id"], "predictions": [None, None]}
        with self.assertRaises(ValueError):
            activation.grade(closed, mixed, dict(answers, packet_id=closed["packet_id"]))
        results = activation.grade(inputs, mixed, answers)
        self.assertCountEqual([r["outcome"] for r in results], ["missed", "abstained"])
        answers["predictions"] = ["receipt", "receipt"]
        results = activation.grade(inputs, mixed, answers)
        self.assertCountEqual([r["outcome"] for r in results], ["wrong_owner", "false_activation"])

    def test_only_metadata_affects_packet(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "skills" / "receipt" / "SKILL.md"
            path.parent.mkdir(parents=True)
            for body in ["## When to Activate\nSecret memo", "# Dispatch\nRead the receipt."]:
                path.write_text("---\nname: receipt\ndescription: Reconcile a missing dispatch receipt.\n---\n" + body)
                self.assertEqual(activation.catalog(Path(tmp)), {"receipt": self.skills["receipt"]})
        self.assertNotIn("leak-", str(self.inputs))
        self.assertNotIn("confidential", str(self.inputs))
        self.assertEqual(self.inputs, activation.packet(self.skills, self.cases, 1))

    def test_reject_bad_labels_and_missing_coverage(self):
        self.assertFalse(activation.validate_cases(self.skills, self.cases))
        for mutation in [dict(case_id="leak-memo"), dict(prompt="Shorten  it."), dict(reason=""),
                         dict(rejected_skills=["receipt"]), dict(acceptable_secondary_skills=["memo"]),
                         dict(rejected_skills=["nonexistent"]), dict(expected_primary_skill="missing")]:
            cases = [dict(self.cases[0], **mutation), self.cases[1]]
            self.assertTrue(activation.validate_cases(self.skills, cases), mutation)
        self.assertTrue(activation.validate_cases(self.skills, self.cases[1:]))
        self.assertTrue(activation.validate_cases(self.skills, []))
        duplicate = dict(self.skills, memo=self.skills["receipt"].upper())
        self.assertTrue(activation.validate_cases(duplicate, self.cases))

    def test_wrong_predictions_fail_scoring_even_with_valid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, description in self.skills.items():
                path = root / "skills" / name / "SKILL.md"
                path.parent.mkdir(parents=True)
                path.write_text(f"---\nname: {name}\ndescription: {description}\n---\nRead the record.")
            cases = root / "cases"
            cases.write_text("\n".join(map(json.dumps, self.cases)))
            answers = root / "answers"
            by_prompt = {row["prompt"]: row["rejected_skills"][0] for row in self.cases}
            answers.write_text(json.dumps({"packet_id": self.inputs["packet_id"],
                                           "predictions": [by_prompt[q] for q in self.inputs["tasks"]]}))
            run = subprocess.run([sys.executable, activation.__file__, "--root", root, "--cases", cases,
                                  "--answers", answers, "--json"], text=True, capture_output=True)
            report = json.loads(run.stdout)
            self.assertEqual(run.returncode, 1)
            self.assertTrue(report["inputs_valid"])
            self.assertFalse(report["exact_match"])
            self.assertEqual(report["rejected"], 2)

    def test_score_actual_predictions_in_shuffled_order(self):
        answers = {"packet_id": self.inputs["packet_id"], "predictions": ["memo", "memo"]}
        results = activation.grade(self.inputs, self.cases, answers)
        self.assertEqual({r["expected"]: (r["correct"], r["rejected"]) for r in results},
                         {"receipt": (False, True), "memo": (True, False)})
        for invalid in ([], ["memo"], ["memo", "unknown"]):
            with self.assertRaises(ValueError):
                activation.grade(self.inputs, self.cases, dict(answers, predictions=invalid))
        changed = activation.packet(dict(self.skills, memo="Different description."), self.cases, 1)
        with self.assertRaises(ValueError):
            activation.grade(changed, self.cases, answers)


class PublishedTrials(unittest.TestCase):
    def test_published_rc3_inputs_and_per_case_outcomes(self):
        import hashlib
        benchmarks = activation.ROOT / "researcher/benchmarks/router"
        data = json.loads((benchmarks / "results-published/rc3-captures.json").read_text())
        a = activation.load_cases(benchmarks / "prompts.jsonl")
        b = activation.load_cases(activation.DEFAULT_CASES)
        cases = {"common": a[:69], "boundary": b[:37],
                 "mixed": activation.load_cases(benchmarks / "open-set.jsonl")[:24],
                 "new": a[69:75] + b[37:41]}
        for name, rows in cases.items():
            digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
            self.assertEqual(data["labels"][name], digest)
        self.assertEqual(set(data["responses"]), {"rc2", "draft", "rc3"})
        for catalog, responses in data["responses"].items():
            expected = {"common", "boundary"} if catalog == "rc2" else set(cases)
            self.assertEqual(set(responses), expected)
            for key, answers in responses.items():
                with self.subTest(catalog=catalog, fixture=key):
                    inputs = activation.packet(data["catalogs"][catalog], cases[key],
                                               data["seed"], open_set=key == "mixed")
                    grades = activation.grade(inputs, cases[key], answers)
                    errors = {r["id"]: r["predicted"] for r in grades if not r["correct"]}
                    observed = {}
                    if key == "common":
                        observed = {k: "project-development" for k in ("p045", "p046", "p047")}
                        observed["p048"] = "latent-briefing"
                        if catalog == "draft":
                            observed["p031"] = "context-fundamentals"
                    self.assertEqual(errors, observed)
                    self.assertFalse(any(r["rejected"] for r in grades))
                    if key == "mixed":
                        self.assertEqual(sum(r["outcome"] == "abstained" for r in grades), 12)
