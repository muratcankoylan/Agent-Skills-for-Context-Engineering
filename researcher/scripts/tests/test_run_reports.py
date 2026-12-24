"""Repository snapshots from open runs must be refreshable together."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    from validate_repo import Validator
finally:
    sys.path.pop(0)


class RunReportTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.ledger = self.root / "researcher/mechanisms/ledgers/accepted.jsonl"
        self.ledger.parent.mkdir(parents=True)
        self.ledger.touch()

    def make_run(self, name, state):
        run = self.root / "researcher/runs" / name
        for folder in ("sources/evaluations", "sources/evidence/raw", "proposals", "reports"):
            (run / folder).mkdir(parents=True)
        for filename in ("THREAD.md", "sources/queue.jsonl", "proposals/mechanism-proposal.jsonl"):
            (run / filename).touch()
        (run / "run-state.json").write_text(json.dumps({
            "current_state": state, "state_history": [{"state": state}],
        }))
        report = run / "reports/validation-report.json"
        report.write_text(json.dumps({
            "ok": False,
            "summary": {"errors": 1, "warnings": 0, "skill_count": 1},
            "findings": [{"severity": "error", "path": "README.md", "message": "missing"}],
        }))
        return report

    def findings(self):
        validator = Validator(self.root)
        validator.validate_runs()
        return validator.findings

    def test_failed_open_snapshots_do_not_reproduce_old_failures(self):
        first = self.make_run("a", "initialized")
        second = self.make_run("b", "validated")
        self.assertEqual([], self.findings())
        first.write_text(json.dumps({
            "ok": True, "summary": {"errors": 0, "warnings": 0, "skill_count": 1}, "findings": [],
        }))
        self.assertEqual([], self.findings())
        queue = second.parents[1] / "sources/queue.jsonl"
        queue.write_text("broken")
        self.assertEqual([queue], [self.root / f.path for f in self.findings()])

    def test_failed_ready_closed_and_promoted_snapshots_remain_errors(self):
        ready = self.make_run("ready", "pr_ready")
        closed = self.make_run("closed", "closed")
        promoted = self.make_run("published", "validated")
        self.make_run("unpublished", "validated")
        self.ledger.write_text(json.dumps({"status": "accepted", "run_dir": "researcher/runs/published"}))
        findings = self.findings()
        self.assertCountEqual([ready, closed, promoted], [self.root / f.path for f in findings])
        self.assertTrue(all(f.severity == "error" for f in findings))

    def test_malformed_open_snapshots_are_errors(self):
        report = self.make_run("open", "evaluated")
        valid = json.loads(report.read_text())
        invalid = ["{", "[]", "{}"]
        for key, value in [("ok", 0), ("ok", "false"), ("summary", []), ("findings", {})]:
            invalid.append(json.dumps({**valid, key: value}))
        for payload in invalid:
            with self.subTest(payload=payload):
                report.write_text(payload)
                errors = [self.root / f.path for f in self.findings() if f.severity == "error"]
                self.assertIn(report, errors)
