"""Exercise revised goals, dependency closure and outstanding effects offline."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[3] / "skills/mid-run-steering/scripts/replan.py"
sys.path.insert(0, str(SCRIPT.parent))
try:
    from replan import EXAMPLE, replan
finally:
    sys.path.pop(0)


class SteeringTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = deepcopy(EXAMPLE)
        self.inputs = self.snapshot["inputs"]
        self.work = self.snapshot["work"]

    def decisions(self):
        return replan(self.snapshot)["decisions"]

    def test_selective_stop_on_revised_cohort(self):
        expected = {
            "archive": "reuse",
            "table": "invalidate",
            "chart": "stop",
            "post": "stop",
            "mail": "reconcile",
        }
        self.assertEqual(self.decisions(), expected)
        self.snapshot["work"] = dict(reversed(list(self.work.items())))
        self.assertEqual(self.decisions(), expected)

    def test_scope_withdrawal_invalidates_transitive_consumers(self):
        self.inputs.update(source="changed", cohort="same", publish="same")
        self.assertEqual(
            self.decisions(),
            {
                "archive": "invalidate",
                "table": "invalidate",
                "chart": "stop",
                "post": "stop",
                "mail": "reconcile",
            },
        )

    def test_withdraw_only_publication_and_account_for_prior_effects(self):
        self.inputs["cohort"] = "same"
        self.work["mail"]["state"] = "committed"
        self.assertEqual(
            self.decisions(),
            {"archive": "reuse", "table": "reuse", "chart": "continue", "post": "stop", "mail": "flag"},
        )
        self.inputs["publish"] = "same"
        self.assertEqual(self.decisions()["mail"], "record")
        self.assertEqual(self.decisions()["post"], "recheck")

    def test_full_stop_never_drops_outstanding_or_completed_effects(self):
        self.inputs.update(cohort="same", publish="same")
        self.snapshot["cancelled"] = True
        self.work["earlier"] = {"state": "committed", "needs": ["source"]}
        self.assertEqual(
            self.decisions(),
            {
                "archive": "invalidate",
                "table": "invalidate",
                "chart": "stop",
                "post": "stop",
                "mail": "reconcile",
                "earlier": "flag",
            },
        )

    def test_unknown_lineage_holds_use_but_cannot_reverse_a_dispatch(self):
        self.inputs.update(cohort="unknown", publish="same")
        self.assertEqual(
            self.decisions(),
            {"archive": "reuse", "table": "hold", "chart": "hold", "post": "hold", "mail": "reconcile"},
        )
        self.work["mail"]["state"] = "committed"
        self.inputs["publish"] = "changed"
        self.assertEqual(self.decisions()["mail"], "flag")
        self.assertEqual(self.decisions()["post"], "stop")

    def test_unfinished_work_cannot_satisfy_a_dependency(self):
        self.inputs.update(cohort="same", publish="same")
        self.work["post"]["needs"].append("chart")
        for state in ("active", "pending", "sent"):
            with self.subTest(state=state):
                self.work["chart"]["state"] = state
                self.assertEqual(self.decisions()["post"], "hold")
        self.work["chart"]["state"] = "done"
        self.assertEqual(self.decisions()["post"], "recheck")

    def test_reject_invalid_graphs(self):
        for item in (
            {},
            {"needs": [], "state": "done"},
            {"needs": ["chart"], "state": "done"},
            {"needs": ["source", "source"], "state": "done"},
            {"needs": ["unreported"], "state": "done"},
            {"needs": ["source"], "state": "assumed"},
            {"needs": ["source"], "state": ["sent"]},
            {"needs": "source", "state": "done"},
            {"needs": ["source"], "state": "done", "cancelled": True},
        ):
            with self.subTest(item=item), self.assertRaises(ValueError):
                self.work["archive"] = item
                self.decisions()

    def test_reject_ambiguous_inputs(self):
        for change in (
            {"revision": " "},
            {"revision": 3},
            {"cancelled": "false"},
            {"cancelled": 0},
            {"inputs": self.inputs | {"archive": "same"}},
            {"inputs": self.inputs | {"source": True}},
            {"inputs": {}},
            {"inputs": self.inputs | {"": "same"}},
            {"work": []},
            {"extra": True},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                replan(self.snapshot | change)

    def test_cli_round_trip_and_duplicate_rejection(self):
        def run(*args):
            return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)

        sample = run("--example")
        self.assertEqual(sample.returncode, 0, sample.stderr)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.json"
            path.write_text(sample.stdout, encoding="utf-8")
            response = run(path)
            self.assertEqual(response.returncode, 0, response.stderr)
            self.assertEqual(json.loads(response.stdout), replan(EXAMPLE))
            path.write_text('{"cancelled": true,' + sample.stdout.lstrip()[1:], encoding="utf-8")
            invalid = run(path)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stdout, "")
            self.assertIn("duplicate JSON key", invalid.stderr)
