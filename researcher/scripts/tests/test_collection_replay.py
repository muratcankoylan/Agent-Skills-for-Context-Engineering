"""Run the release entrypoint from the ZIP with no checkout on the import path."""

import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import package_skills
finally:
    sys.path.pop(0)


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        name, data = package_skills.build(package_skills.ROOT)
        with ZipFile(io.BytesIO(data)) as archive:
            archive.extractall(cls.root)
        cls.cmd = [sys.executable, "-I", "-B", str(cls.root / Path(name).stem / "replay.py")]
        cls.sample = subprocess.check_output([*cls.cmd, "--example"], cwd=cls.root, text=True)

    def review(self, record):
        local = self.root / "incident.json"
        original = json.dumps(record)
        local.write_text(original)
        result = subprocess.run([*self.cmd, str(local), "--json"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(local.read_text(), original)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_dependency_survives_only_when_evidence_is_checked(self):
        record = json.loads(self.sample)
        report = self.review(record)
        self.assertEqual(report["decisions"], {"contacts": "reuse", "eligibility": "hold",
                         "draft": "stop", "publish": "stop", "notification": "reconcile"})
        self.assertEqual(report["superseded_decisions"], {"eligibility": "reuse"})
        trace = record["traces"][0]
        trace["packed"].append("exception")
        self.assertEqual(self.review(record)["evidence"]["policy"]["first_gap"], "rendered")
        trace["rendered"].append("exception")
        self.assertEqual(self.review(record)["decisions"]["eligibility"], "reuse")
        for status, expected in (("unknown", "hold"), ("changed", "invalidate")):
            record["plan"]["inputs"]["policy"] = status
            self.assertEqual(self.review(record)["decisions"]["eligibility"], expected)

    def test_missing_scope_or_disputed_grade_cannot_clear_a_hold(self):
        for field, value in (("source", None), ("eligible", None), ("answer", None), ("answer", "incorrect"),
                             ("support", None), ("eligible", ["terms", "reservation"])):
            record = json.loads(self.sample)
            trace = record["traces"][0]
            trace.update(packed=trace["retrieved"], rendered=trace["retrieved"])
            trace[field] = value
            self.assertEqual(self.review(record)["decisions"]["eligibility"], "hold")

    def test_no_silent_trace_loss(self):
        for change in ("duplicate", "undeclared", "missing", "omitted", "overlap"):
            record = json.loads(self.sample)
            if change == "duplicate":
                record["traces"] *= 2
            elif change == "undeclared":
                record["traces"][0]["case"] = "typo"
            elif change == "omitted":
                record["direct_inputs"].pop()
            elif change == "overlap":
                record["direct_inputs"].append("policy")
            else:
                record["traces"] = []
            local = self.root / "incident.json"
            local.write_text(json.dumps(record))
            result = subprocess.run([*self.cmd, str(local)], cwd=self.root, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
