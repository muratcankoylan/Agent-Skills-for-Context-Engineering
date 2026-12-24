"""Exercise promotion against temporary records and an in-memory Git tree."""

import argparse
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from researcher.scripts import schema_contract
from researcher.scripts.build_inventory import InventoryBuilder

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import research_loop as loop
finally:
    sys.path.pop(0)


COMMIT = "d" * 40
SOURCE = "skills/recovery/SKILL.md"
ACCEPT = {
    "mechanism_id": "check-receipt", "owning_skill": "recovery", "status_recommendation": "accepted",
    "activation_scenario": "A worker resumes after a lost reply.",
    "behavior_change": "Read the receipt before retrying.",
    "failure_modes": ["Duplicate write"], "evidence_claim_ids": ["claim-receipt"],
    "review_rationale": "Receipt identifies the operation.",
}
REJECT = {
    "mechanism_id": "repeat-operation", "status_recommendation": "rejected",
    "review_rationale": "Repeating may cause a duplicate.",
}


class PromotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schemas = schema_contract.SchemaRegistry.load()

    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        researcher = self.root / "researcher"
        run = researcher / "runs/review"
        self.args = argparse.Namespace(run_dir=run, reviewed_by="test-reviewer")
        self.proposals = run / "proposals/mechanism-proposal.jsonl"
        self.proposals.parent.mkdir(parents=True)
        self.target = self.proposals.with_name("skill-proposal.md")
        self.target.write_text(f"- Target path: {SOURCE}\n")
        self.registry = researcher / "mechanisms/registry.jsonl"
        self.accepted = researcher / "mechanisms/ledgers/accepted.jsonl"
        self.rejected = researcher / "mechanisms/ledgers/rejected.jsonl"
        self.accepted.parent.mkdir(parents=True)
        self.registry.touch()
        self.accepted.touch()
        self.prefix = b'{ "mechanism_id":"earlier", "rationale":"historical" }\r\n'
        self.rejected.write_bytes(self.prefix)
        claims = researcher / "claims/index.jsonl"
        claims.parent.mkdir()
        claims.write_text('{"claim_id":"claim-receipt"}\n')
        data = b"---\nname: recovery\ndescription: Recover after a worker loses a reply.\n---\n"
        self.tree = {SOURCE: data}
        self.mode = "100644"
        self.skill = self.root / SOURCE
        self.skill.parent.mkdir(parents=True)
        self.skill.write_bytes(data)
        self.enterContext(patch.dict(sys.modules, {"schema_contract": schema_contract}))
        self.enterContext(patch.object(schema_contract.SchemaRegistry, "load", return_value=self.schemas))
        self.enterContext(patch.multiple(loop, ROOT=self.root, RESEARCHER=researcher, _git=self.git))
        self.ready = self.enterContext(patch.object(loop, "run_readiness_ok", return_value=True))

    def git(self, *args):
        if args == ("rev-parse", "--verify", "HEAD^{commit}"):
            return (COMMIT + "\n").encode()
        if args[:-1] == ("ls-tree", "-z", "--full-tree", COMMIT, "--"):
            path = args[-1]
            return f"{self.mode} blob abc\t{path}\0".encode() if path in self.tree else b""
        self.assertEqual(args[:2], ("cat-file", "blob"))
        self.assertTrue(args[2].startswith(COMMIT + ":"))
        return self.tree[args[2].split(":", 1)[1]]

    def promote(self, *rows):
        self.proposals.write_text("".join(json.dumps(row) + "\n" for row in rows))
        return loop.promote_mechanisms(self.args)

    def snapshot(self):
        return [path.read_bytes() for path in (self.registry, self.accepted, self.rejected)]

    def assert_refused(self, *rows):
        before = self.snapshot()
        with self.assertRaises(ValueError):
            self.promote(*rows)
        self.assertEqual(before, self.snapshot())

    def test_mixed_batch_remains_resolvable_without_run_artifacts(self):
        self.promote(ACCEPT, REJECT)
        event, = loop.load_jsonl(self.accepted)
        self.assertEqual((event["event_type"], event["source_commit"], event["source_path"]),
                         ("promotion", COMMIT, SOURCE))
        self.assertEqual(event["reviewed_by"], self.args.reviewed_by)
        self.assertTrue(self.rejected.read_bytes().startswith(self.prefix))
        self.assertEqual(loop.load_jsonl(self.rejected)[-1]["event_type"], "rejection")
        for path in (self.accepted, self.rejected):
            self.assertNotIn("run_dir", path.read_text())
        entry, = loop.load_jsonl(self.registry)
        self.schemas.validate(entry, kind="LegacyMechanism", version="1.0.0")
        inventory = InventoryBuilder(self.root)
        inventory.skill_names.add("recovery")
        inventory.build_mechanisms()
        inventory.build_ledgers()
        self.assertEqual(inventory.findings, [])
        self.assert_refused(ACCEPT)
        self.assert_refused(REJECT)

    def test_entire_batch_fails_before_any_append(self):
        for mutation in ({"mechanism_id": ACCEPT["mechanism_id"]}, {"status_recommendation": "candidate"},
                         {"owning_skill": "other"}, {"activation_scenario": " "}, {"review_rationale": ""},
                         {"failure_modes": []}, {"evidence_claim_ids": ["claim-missing"]},
                         {"evidence_claim_ids": ["../private.md"]}):
            with self.subTest(mutation=mutation):
                self.assert_refused(ACCEPT, {**ACCEPT, "mechanism_id": "second", **mutation})

    def test_review_and_readiness_required(self):
        self.args.reviewed_by = "   "
        self.assert_refused(ACCEPT)
        self.args.reviewed_by = "test-reviewer"
        self.ready.return_value = False
        self.assert_refused(ACCEPT)

    def test_requires_committed_regular_source_and_identical_bytes(self):
        self.mode = "120000"
        self.assert_refused(ACCEPT)
        self.mode = "100644"
        self.skill.write_bytes(self.tree[SOURCE] + b"change")
        self.assert_refused(ACCEPT)
        self.tree[SOURCE] = self.tree[SOURCE].replace(b"recovery", b"other")
        self.skill.write_bytes(self.tree[SOURCE])
        self.assert_refused(ACCEPT)
        self.tree.clear()
        self.assert_refused(ACCEPT)

    def test_committed_reference_can_supply_the_durable_path(self):
        target = "skills/recovery/references/receipts.md"
        self.target.write_text(f"- Target path: {target}\n")
        file = self.root / target
        file.parent.mkdir()
        file.write_text("See the destination receipt.")
        self.assert_refused(ACCEPT)
        self.tree[target] = file.read_bytes()
        self.promote({**ACCEPT, "evidence_claim_ids": [target, "https://example.org/source"]})
        self.assertEqual(loop.load_jsonl(self.accepted)[0]["source_path"], target)

    def test_write_failure_restores_original_bytes(self):
        write = loop.atomic_write_text
        before = self.snapshot()

        def fail_second(path, text):
            if path == self.accepted:
                raise OSError("simulated write failure")
            write(path, text)

        with patch.object(loop, "atomic_write_text", side_effect=fail_second), self.assertRaises(OSError):
            self.promote(ACCEPT, REJECT)
        self.assertEqual(before, self.snapshot())
