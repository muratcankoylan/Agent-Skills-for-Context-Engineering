"""Exercise the public graders using isolated captures, including near misses."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
TASKS = ROOT / "researcher/benchmarks/effectiveness/tasks"
EVALUATOR = ROOT / "skills/evaluation/scripts/evaluator.py"
SWAP = ROOT / "skills/advanced-evaluation/scripts/evaluation_example.py"


class TaskVerifierTests(unittest.TestCase):
    def grade(self, task_name, answer, *, changed=False, linked=False):
        task = TASKS / task_name
        with tempfile.TemporaryDirectory() as workspace:
            local = Path(workspace)
            shutil.copytree(task / "starting", local, dirs_exist_ok=True)
            if changed:
                next(local.iterdir()).write_bytes(b"altered input")
            output = local / ".runner/final.txt"
            output.parent.mkdir()
            if linked:
                capture = local / "copy.txt"
                capture.write_text(answer, encoding="utf-8")
                output.symlink_to(capture)
            elif answer is not None:
                output.write_text(answer, encoding="utf-8")
            result = subprocess.run(
                [str(task / "verify.sh")], cwd=local, timeout=10, capture_output=True,
                env={**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"},
            )
            return result.returncode

    def test_exploratory_pilot_replay(self):
        pilot = TASKS.parent / "pilot-answers.jsonl"
        rows = [json.loads(line) for line in pilot.read_text(encoding="utf-8").splitlines()]
        tasks = {"002-runtime-continuity", "003-evidence-reconciliation", "004-worker-takeover"}
        pairs = [(row["task"], row["condition"]) for row in rows]
        self.assertCountEqual(pairs, [(task, arm) for task in tasks for arm in ("control", "target")])
        for row in rows:
            with self.subTest(task=row["task"], arm=row["condition"]):
                meta = json.loads((TASKS / row["task"] / "metadata.json").read_text(encoding="utf-8"))
                self.assertEqual(row["skill"], meta["target_skill"] if row["condition"] == "target" else None)
                self.assertEqual(self.grade(row["task"], row["answer"]), 0)

    def test_three_condition_comparison(self):
        path = TASKS.parent / "rc2-answers.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        tasks = [next(TASKS.glob(f"{n:03}-*")) for n in range(1, 5)]
        self.assertCountEqual([(row["task"], row["condition"]) for row in rows],
                              [(task.name, arm) for task in tasks for arm in ("control", "rc1", "rc2")])
        for row in rows:
            with self.subTest(task=row["task"], arm=row["condition"]):
                meta = json.loads((TASKS / row["task"] / "metadata.json").read_text())
                self.assertEqual(row["skill"], None if row["condition"] == "control" else meta["target_skill"])
                self.assertIs(self.grade(row["task"], row["answer"]) == 0, row["passed"])

    def test_offline_composition_captures_and_counterexamples(self):
        records = (TASKS.parent / "rc3-answers.jsonl").read_text().splitlines()
        rows = [json.loads(line) for line in records]
        arms = [(), ("context-degradation", "runtime-continuity"), ("mid-run-steering",),
                ("retrieval-diagnostics",), ("mid-run-steering", "retrieval-diagnostics")]
        tasks = [next(TASKS.glob(f"{n:03}-*")).name for n in (5, 6, 7)]
        self.assertCountEqual([(r["task"], tuple(r["skills"])) for r in rows],
                              [(task, arm) for task in tasks for arm in arms])
        for row in rows:
            with self.subTest(task=row["task"], skills=row["skills"]):
                self.assertIs(self.grade(row["task"], row["answer"]) == 0, row["passed"])
        examples = {r["task"]: json.loads(r["answer"]) for r in rows}
        for task, item, field, value in [
            (tasks[0], "cf", "gap", "none"), (tasks[0], "pt", "gap", "search"),
            (tasks[0], "jr", "scope", "clear"), (tasks[1], "glossary", "action", "stop"),
            (tasks[1], "pack", "action", "screen"), (tasks[1], "sms", "action", "stop"),
            (tasks[2], "C2", "receipts", [12, 12]), (tasks[2], "C2", "receipts", [12.0]),
            (tasks[2], "B3", "receipts", [57]), (tasks[2], "A3", "action", "review"),
        ]:
            example = examples[task]
            actual = {**example, item: {**example[item], field: value}}
            self.assertNotEqual(self.grade(task, json.dumps(actual)), 0, actual)
        direct = examples[tasks[2]]
        direct["C2"]["receipts"] = ["12"]
        self.assertEqual(self.grade(tasks[2], json.dumps(direct)), 0)

    def test_trace_requires_exact_value_and_preserved_seed(self):
        task = "001-filesystem-context-offload"
        answer = "API_RATE_LIMIT=8475"
        self.assertEqual(self.grade(task, answer + "\n"), 0)
        for invalid in [None, "", answer + "0", answer + "\nAPI_RATE_LIMIT=1", answer + "\n\n", " " + answer]:
            with self.subTest(invalid=invalid):
                self.assertNotEqual(self.grade(task, invalid), 0)
        self.assertNotEqual(self.grade(task, answer, linked=True), 0)
        self.assertNotEqual(self.grade(task, answer, changed=True), 0)

    def test_resume_checks_receipt_scope_permission_and_replay(self):
        task = "002-runtime-continuity"
        decisions = {
            "j41": {"action": "record_complete", "operation": "op-40", "receipt": "rc-20"},
            "j42": {"action": "check_status", "operation": "op-41", "receipt": None},
            "j43": {"action": "retry", "operation": "op-42", "receipt": None},
            "j44": {"action": "obtain_authorization", "operation": "op-43", "receipt": None},
        }
        answer = json.dumps(decisions)
        self.assertEqual(self.grade(task, answer), 0)
        self.assertNotEqual(self.grade(task, answer, changed=True), 0)
        for job, change in [
            ("j41", {"action": "retry"}),
            ("j42", {"receipt": "rc-18"}),
            ("j42", {"action": "retry"}),
            ("j43", {"operation": "new-id"}),
            ("j44", {"action": "retry"}),
        ]:
            with self.subTest(job=job, change=change):
                invalid = {**decisions, job: {**decisions[job], **change}}
                self.assertNotEqual(self.grade(task, json.dumps(invalid)), 0)

    def test_reconciliation_preserves_dissent_and_counts_primary_runs(self):
        task = "003-evidence-reconciliation"
        decisions = {
            "C1": {"verdict": "insufficient", "for": ["P6"], "against": []},
            "C2": {"verdict": "supported", "for": ["P8", "P4"], "against": []},
            "C3": {"verdict": "disputed", "for": ["P6", "P4"], "against": ["P8"]},
        }
        answer = json.dumps(decisions)
        self.assertEqual(self.grade(task, answer), 0)
        self.assertNotEqual(self.grade(task, answer, changed=True), 0)
        for claim, change in [
            ("C1", {"for": ["P6", "D2"]}),
            ("C1", {"for": ["P6", "P6"]}),
            ("C2", {"against": ["P2"]}),
            ("C2", {"for": "P8,P4"}),
            ("C3", {"verdict": "supported"}),
            ("C3", {"against": []}),
        ]:
            with self.subTest(claim=claim, change=change):
                invalid = {**decisions, claim: {**decisions[claim], **change}}
                self.assertNotEqual(self.grade(task, json.dumps(invalid)), 0)
        for invalid in ["{}", "[]", "invalid", '{"C1": null,' + answer[1:]]:
            self.assertNotEqual(self.grade(task, invalid), 0)


    def test_shift_change_requires_current_guarantees_and_evidence(self):
        task = "004-worker-takeover"
        decisions = {
            "ash": {"action": "reconcile", "evidence": ["R3", "A1"]},
            "birch": {"action": "replay", "evidence": ["B2"]},
            "cedar": {"action": "reconcile", "evidence": ["C3", "R4"]},
            "dogwood": {"action": "wait_for_owner", "evidence": ["D4"]},
            "elm": {"action": "start", "evidence": ["E5"]},
            "fir": {"action": "close", "evidence": ["F6", "R2"]},
        }
        self.assertEqual(self.grade(task, json.dumps(decisions)), 0)
        for job in ("ash", "cedar", "dogwood"):
            invalid = {**decisions, job: {**decisions[job], "action": "replay"}}
            self.assertNotEqual(self.grade(task, json.dumps(invalid)), 0)
        decisions["birch"]["evidence"].append("R5")
        self.assertNotEqual(self.grade(task, json.dumps(decisions)), 0)


class EvaluationSkillTests(unittest.TestCase):
    def run_helper(self, script, *args):
        return subprocess.run(
            [sys.executable, "-I", str(script), *args],
            capture_output=True, text=True, timeout=10,
        )

    def grade(self, answers, expected='{"id":"c1","expected":"Paris"}'):
        with tempfile.TemporaryDirectory() as folder:
            reference = Path(folder) / "cases.jsonl"
            capture = Path(folder) / "results.jsonl"
            reference.write_text(expected, encoding="utf-8")
            capture.write_text(answers, encoding="utf-8")
            return self.run_helper(EVALUATOR, str(reference), str(capture))

    def test_no_fabricated_passes_or_output_previews(self):
        self.assertNotEqual(self.run_helper(EVALUATOR).returncode, 0)
        for output, outcome in [
            (None, "missing"),
            ("", "blank"),
            ("Simulated output for: What is the capital of France?", "mismatch"),
            ("Paris", "pass"),
        ]:
            with self.subTest(outcome=outcome):
                result = self.grade("" if output is None else json.dumps({"id": "c1", "output": output}))
                self.assertEqual(result.returncode, 0 if outcome == "pass" else 1)
                self.assertEqual(json.loads(result.stdout)["by_id"], {"c1": outcome})
                if output:
                    self.assertNotIn(output, result.stdout + result.stderr)

    def test_missing_answers_remain_in_denominator(self):
        result = self.grade(
            '{"id":"c1","output":"Paris"}',
            '{"id":"c1","expected":"Paris"}\n{"id":"c2","expected":"Lyon"}',
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout), {
            "total": 2, "passed": 1, "by_id": {"c1": "pass", "c2": "missing"},
        })

    def test_invalid_runs_produce_no_report(self):
        valid = '{"id":"c1","output":"Paris"}'
        for output in [
            "malformed", '{"id":"other","output":"Paris"}', valid + "\n" + valid,
            '{"id":"c1","output":"Rome","output":"Paris"}', '{"id":"c1","output":null}',
        ]:
            result = self.grade(output)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)
        self.assertEqual(self.grade(valid, "").returncode, 2)
        self.assertEqual(self.grade(valid, '{"id":"c1","expected":" "}').returncode, 2)

    def test_swap_maps_candidate_identity_without_inventing_confidence(self):
        for ab, ba, verdict in [
            ("left", "right", "A"), ("right", "left", "B"),
            ("left", "left", "review"), ("right", "right", "review"),
            ("tie", "left", "review"), ("tie", "tie", "tie"),
            ("abstain", "right", "insufficient"), ("left", "abstain", "insufficient"),
        ]:
            with self.subTest(ab=ab, ba=ba):
                result = self.run_helper(SWAP, ab, ba)
                self.assertEqual(result.returncode, 0)
                report = json.loads(result.stdout)
                self.assertEqual(report["verdict"], verdict)
                self.assertNotIn("confidence", report)
        self.assertNotEqual(self.run_helper(SWAP, "A", "B").returncode, 0)
