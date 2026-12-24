"""Exercise the real research commands without touching local runs or fetching sources."""

import io
import json
import shutil
import subprocess
import sys
import unittest
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
FIXTURES = SCRIPTS.parent / "fixtures"
SOURCE = FIXTURES / "source-evaluations/approved-harness-source.json"
PROPOSAL = FIXTURES / "skill-proposals/harness-engineering-proposal.md"
URL = json.loads(SOURCE.read_text())["source"]["url"]

sys.path.insert(0, str(SCRIPTS))
try:
    import loop_discover
    import loop_step
finally:
    sys.path.pop(0)


def response(data, status=200, length=None):
    stream = io.BytesIO(data)
    stream.status = status
    stream.headers = {"Content-Length": str(len(data) if length is None else length)}
    return stream


class RetrievalTests(unittest.TestCase):
    def test_partial_empty_and_oversized_responses_park_without_evidence(self):
        with TemporaryDirectory() as tmp:
            run = Path(tmp)
            for reply in (response(b""), response(b"part", status=206), response(b"part", length=5),
                          response(b"x" * (loop_step.MAX_FETCH_BYTES + 1))):
                with self.subTest(reply=reply), patch.object(loop_step.urllib.request, "urlopen", return_value=reply), \
                        patch.object(loop_step, "park_run") as park, patch.object(loop_step, "record_failure") as log:
                    result = loop_step.advance_initialized(run, {"source_url": URL}, True)
                    self.assertEqual("parked", result["action"])
                    park.assert_called_once()
                    log.assert_called_once()
                    self.assertFalse(list(run.iterdir()))

    def test_zero_discovery_budget_never_adds_a_record(self):
        with patch.object(loop_discover, "queue_lock", return_value=nullcontext()), \
                patch.object(loop_discover, "read_jsonl", return_value=[]), \
                patch.object(loop_discover, "existing_urls", return_value=set()):
            config = {"feeds": {"manual_seed": "researcher/discovery/manual-seed.jsonl"}}
            self.assertEqual(loop_discover.discover(config, True, 0)["new"], 0)
            with self.assertRaises(ValueError):
                loop_discover.discover(config, True, -1)


class RunTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        scripts = self.root / "researcher/scripts"
        scripts.mkdir(parents=True)
        for source in SCRIPTS.glob("*.py"):
            shutil.copyfile(source, scripts / source.name)
        shutil.copytree(SCRIPTS.parent / "templates", scripts.parent / "templates")
        self.cli = scripts / "research_loop.py"
        created = self.command("init", "--title", "Example", "--url", URL)
        self.run_dir = self.root / created.stdout.strip()
        self.queue = self.run_dir / "sources/queue.jsonl"
        self.evaluation = self.run_dir / "sources/evaluations/source-evaluation.json"
        self.proposal = self.run_dir / "proposals/skill-proposal.md"
        self.notes = ("--summary", "Review a mechanism", "--test-plan", "Run probes", "--risks", "Limited scope")

    def command(self, command, *args, code=0):
        run_args = [] if command == "init" else ["--run-dir", self.run_dir]
        result = subprocess.run([sys.executable, self.cli, command, *run_args, *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def state(self):
        return json.loads((self.run_dir / "run-state.json").read_text())

    def check(self):
        result = subprocess.run([sys.executable, self.cli.with_name("validate_run.py"),
                                 "--run-dir", self.run_dir, "--json"], capture_output=True, text=True)
        return json.loads(result.stdout)

    def propose(self):
        shutil.copyfile(SOURCE, self.evaluation)
        self.command("evaluate")
        shutil.copyfile(PROPOSAL, self.proposal)
        self.command("propose")
        self.command("novelty")

    def test_daemon_retains_original_evidence_and_cannot_skip_validation(self):
        self.command("pr-ready", *self.notes, code=2)
        self.command("evaluate", code=2)
        self.command("close", "--status", "accepted", "--reason", "Premature", "--reviewed-by", "test", code=2)
        with (patch.object(loop_step.urllib.request, "urlopen", return_value=response(b"source")),
              patch.object(loop_step, "RESEARCH_LOOP", self.cli), patch.object(loop_step, "ROOT", self.root),
              patch.object(loop_step, "park_run"), patch.object(loop_step, "record_failure")):
            result = loop_step.advance_initialized(self.run_dir, self.state(), True)
        self.assertEqual(result["action"], "advanced")
        record = json.loads(self.queue.read_text())
        evidence, = record["raw_evidence"]
        self.assertEqual((self.root / evidence).read_bytes(), b"source")
        self.propose()
        self.assertEqual(json.loads(self.queue.read_text()), record)
        self.command("retrieve", "--if-initialized", "--file", SOURCE, code=78)
        self.assertEqual(json.loads(self.queue.read_text()), record)
        self.command("validate-run")
        self.assertEqual(self.state()["current_state"], "validated")
        self.queue.write_text(json.dumps({**record, "raw_evidence": []}))
        self.assertFalse(self.check()["ok"])
        self.queue.write_text(json.dumps(record))
        (self.root / evidence).write_bytes(b"")
        self.command("pr-ready", *self.notes, code=2)
        self.assertFalse((self.run_dir / "reports/pr-readiness.md").exists())
        (self.root / evidence).write_bytes(b"source")
        self.command("pr-ready", *self.notes)
        self.command("validate-run")
        self.assertEqual(self.state()["current_state"], "pr_ready")
        self.command("close", "--status", "accepted", "--reason", "Test only", code=2)
        self.command("close", "--status", "reference-only", "--reason", "Test only")
        self.assertTrue(self.check()["ok"])
        self.command("retrieve", "--file", SOURCE, code=2)
        self.command("validate-run", code=2)
        self.assertEqual(self.state()["current_state"], "closed")
        (self.run_dir / "reports/closure.json").unlink()
        self.assertFalse(self.check()["ok"])

    def test_manual_receipt_and_mutations(self):
        self.command("retrieve", code=2)
        empty = self.root / "empty"
        empty.touch()
        self.command("retrieve", "--file", empty, code=2)
        self.command("retrieve", "--notes", "Read the evaluator section at the queued URL.")
        self.propose()
        self.assertEqual(self.check()["summary"], {"errors": 0, "warnings": 1})
        bad_source = json.loads(SOURCE.read_text())
        bad_source["source"]["url"] = "https://example.org/unrelated"
        bad_score = json.loads(SOURCE.read_text())
        bad_score["scoring"]["weighted_total"] = 0
        proposal = PROPOSAL.read_text()
        for path, text in [
            (self.queue, ""), (self.queue, "{}"), (self.evaluation, json.dumps(bad_source)),
            (self.queue, '{"retrieval_status":"partial",' + self.queue.read_text()[1:]),
            (self.evaluation, json.dumps(bad_score)), (self.evaluation, "[]"),
            (self.proposal, ""), (self.proposal, proposal.replace("- URL:", "- Omitted:")),
            (self.proposal, proposal.replace("## Evidence", "## Unrelated table")),
            (self.proposal, proposal.replace("## Mechanism", "## Mechanism\nDifferent action.")),
            (self.run_dir / "reports/novelty-result.json", '{"verdict":"human_review","error":"failed"}'),
        ]:
            with self.subTest(mutation=path.name):
                original = path.read_bytes()
                path.write_text(text)
                self.assertFalse(self.check()["ok"])
                path.write_bytes(original)
        self.command("validate-run")
        self.command("propose")
        self.command("pr-ready", *self.notes, code=2)
        self.command("validate-run", code=2)
        self.assertEqual(self.state()["current_state"], "proposed")
