"""Offline coverage of the router report CLI with synthetic runner records."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "render_router_report.py"


class RouterReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.fixture = self.root / "prompts.jsonl"
        self.fixture.write_bytes(b"".join(
            json.dumps(dict(prompt_id=f"p{i}", prompt=f"task {i}", expected_primary_skill="evaluation")).encode()
            + b"\r\n" for i in range(2)
        ))
        self.output = self.root / "report.md"
        self.current = self.sweep("current")

    def sweep(self, name, statuses=("finished", "error"), *, model="router", seed=0):
        directory = self.root / name
        directory.mkdir()
        digest = hashlib.sha256(name.encode()).hexdigest()
        meta = dict(
            prompts=2, reps=len(statuses), models=[model], skills=7, seed=seed, sweep_sha=digest,
            fixture_sha=hashlib.sha256(self.fixture.read_bytes()).hexdigest()[:16],
        )
        (directory / "summary.json").write_text(json.dumps(meta))
        for prompt in ("p0", "p1"):
            for rep, status in enumerate(statuses):
                key = f"{prompt}|{model}|{rep}|{seed}"
                shuffle = int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)
                record = dict(
                    prompt_id=prompt, model_id=model, rep=rep, status=status, sweep_sha=digest,
                    shuffle_seed=shuffle, duration_ms=5, attempts=1,
                )
                if status == "finished":
                    ranking = ["evaluation"] if prompt == "p0" else ["tool-design", "evaluation"]
                    record.update(
                        raw_text=json.dumps(dict(ranking=ranking, rationale="task", confidence=0.9)),
                        predicted_primary=ranking[0], predicted_top3=ranking,
                        top1_correct=prompt == "p0", top3_correct=True,
                    )
                elif status == "format_failure":
                    record.update(attempts=2, raw_text="bad")
                (directory / f"{prompt}-{model}-{rep}.json").write_text(json.dumps(record))
        return directory

    def render(self, *extra, valid=True, hashseed="1"):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--results", self.current, "--fixture", self.fixture,
             "--output", self.output, *extra],
            capture_output=True, timeout=10, text=True, env={**os.environ, "PYTHONHASHSEED": hashseed},
        )
        if valid:
            self.assertEqual(result.returncode, 0, result.stderr)
            return self.output.read_text()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.output.exists())

    def test_all_runs_and_finished_only_across_all_sections(self):
        result = self.render()
        self.assertIn("seed 0", result)
        self.assertIn("7 skill descriptions", result)
        self.assertIn("| `router` | 2/4 | 0.250 | [0.000, 0.500] | 0.500 | [0.500, 0.500]", result)
        self.assertIn("| `router` | 0.500 | 1.000 | 0 | 0 | 2 | 0 |", result)
        self.assertIn("| `evaluation` | 2/4 | 0.250 |", result)
        self.assertIn("| p0 | `evaluation` | 1/2 | 0.500 |", result)
        self.assertEqual(self.render(hashseed="987"), result)

    def test_zero_finished_is_observable(self):
        self.current = self.sweep("failed", ("format_failure", "model_unavailable", "cancelled"))
        result = self.render()
        self.assertIn("| `router` | 0/6 | 0.000 |", result)
        self.assertIn("| `router` | n/a | n/a | 2 | 2 | 0 | 2 |", result)
        self.assertIn("| `evaluation` | 0/6 | 0.000 |", result)

    def test_delta_matches_keys_across_sweeps_and_counts_failed_runs(self):
        baseline = self.sweep("base", ("finished", "finished"))
        result = self.render("--baseline", baseline, "--baseline-label", "original")
        self.assertIn("Baseline original", result)
        self.assertIn("| `router` | 4/4 | 2/4 | 0.500 | 0.250 | -0.250 | 1.000 | 0.500 | -0.500 |", result)
        self.assertIn("| `evaluation` | 4/4 | 2/4 | 0.500 | 0.250 | -0.250 |", result)
        self.assertIn("| `p0` | 2/2 | 1/2 | 1.000 | 0.500 | -0.500 |", result)

    def test_incomplete_or_unmatched_baselines_cannot_generate_deltas(self):
        partial = self.sweep("partial")
        (partial / "p1-router-0.json").unlink()
        for baseline in [
            self.root / "absent", partial, self.sweep("model", model="other"),
            self.sweep("seed", seed=1), self.sweep("reps", ("finished",)),
        ]:
            with self.subTest(baseline=baseline):
                self.render("--baseline", baseline, valid=False)

    def test_duplicate_prompt_ids_and_mismatched_fixture(self):
        data = self.fixture.read_bytes()
        self.fixture.write_bytes(data + b"\n")
        self.render(valid=False)
        self.fixture.write_bytes(data + data)
        self.current = self.sweep("duplicate")
        self.render(valid=False)

    def test_malformed_stale_duplicate_and_missing_records_fail_closed(self):
        path = self.current / "p0-router-0.json"
        record = json.loads(path.read_text())
        extra = self.current / "duplicate.json"
        extra.write_text(json.dumps(record))
        self.render(valid=False)
        extra.unlink()
        for change in [
            dict(sweep_sha="different"), dict(shuffle_seed=0), dict(top1_correct=False),
            dict(status="cancelled"), dict(rep=4), dict(model_id="other"), dict(raw_text="{}"),
        ]:
            with self.subTest(change=change):
                path.write_text(json.dumps({**record, **change}))
                self.render(valid=False)
        path.write_text('{"rep":0,' + json.dumps(record)[1:])
        self.render(valid=False)
        path.write_text("{")
        self.render(valid=False)
        path.unlink()
        self.render(valid=False)
