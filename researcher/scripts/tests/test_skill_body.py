"""Negative cases for installed skill packages, independent of model behaviour."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare_skill_revisions import compare
from skill_body import parse_body, resource_issues
from validate_repo import Validator


class ClaimLocationTests(unittest.TestCase):
    def test_every_claim_has_an_owner_and_a_real_heading(self):
        from markdown_it import MarkdownIt

        root = Path(__file__).resolve().parents[3]
        index = json.loads((root / "researcher/corpus/index.json").read_text(encoding="utf-8"))
        claims_by_skill = {item["name"]: set(item["claim_ids"]) for item in index["skills"]}
        records = (root / "researcher/claims/index.jsonl").read_text(encoding="utf-8").splitlines()
        headings = {}
        for record in map(json.loads, records):
            with self.subTest(claim=record["claim_id"]):
                owner = record["owning_skill"]
                self.assertIn(record["claim_id"], claims_by_skill[owner])
                relative, heading = record["section"].split(" / ", 1)
                directory = (root / "skills" / owner).resolve()
                path = (directory / relative).resolve()
                self.assertTrue(path.is_relative_to(directory))
                if path not in headings:
                    tokens = MarkdownIt().parse(path.read_text(encoding="utf-8"))
                    headings[path] = {tokens[i+1].content for i, token in enumerate(tokens)
                                      if token.type == "heading_open" and token.level == 0}
                self.assertIn(heading, headings[path])


class SkillPackageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "skills" / "sample"
        self.skill.mkdir(parents=True)

    def test_template_and_standalone_examples_obey_the_same_body_contract(self):
        root = Path(__file__).resolve().parents[3]
        for path in [root / "template/SKILL.md", *root.glob("examples/*/SKILL.md"),
                     *root.glob("examples/*/generated_skills/*/SKILL.md")]:
            with self.subTest(example=path):
                self.assertFalse(parse_body(path.read_text(encoding="utf-8")).issues())

    def test_heading_and_links_inside_fences_are_inert(self):
        body = parse_body("~~~md\n## Examples\n[no](missing)\n~~~\n## Gotchas\n\n## References\nExample")
        self.assertEqual(body.headings, ["Gotchas", "References"])
        self.assertEqual([], body.local_links)
        self.assertEqual([], body.issues())

    def test_discovery_is_separate_from_execution(self):
        for text in ("Read the receipt.", "## Check dispatch\n\nCheck the destination.",
                     "~~~md\n## When to Activate\n~~~\nUse the preceding example."):
            self.assertEqual([], parse_body(text).issues())
        for text in ("", "# Only a title", "<!-- comment -->", "~~~\nexample\n~~~",
                     "## When to **Activate**\n\nUse for dispatch.",
                     "WHEN TO ACTIVATE\n----------------\nTry it."):
            self.assertTrue(parse_body(text).issues(), text)

    def test_relative_links_resolve_in_an_individual_install(self):
        script = self.skill / "scripts" / "demo.py"
        script.parent.mkdir()
        script.touch()
        outside = self.root / "private.md"
        outside.touch()
        (self.skill / "linked.md").symlink_to(outside)
        body = parse_body("[run][1] [outside](../../private.md) [broken](missing) [link](linked.md)\n\n"
                          "[1]: ./scripts/demo.py#start")
        self.assertEqual((["../../private.md", "missing", "linked.md"], []),
                         resource_issues(self.skill, body.local_links))
        self.assertEqual(([], ["scripts/demo.py"]), resource_issues(self.skill, []))

    def test_formatting_does_not_decide_a_revision(self):
        a, b = self.skill / "a", self.skill / "b"
        a.write_text("## Gotchas\n1. A\n2. B\n3. C\n")
        b.write_text("## Gotchas\nA\n")
        self.assertEqual("human_review", compare(a, b)["deterministic_recommendation"])

    def test_claude_identity_and_marketplace_conflict(self):
        for package in (".claude-plugin", ".plugin"):
            (self.root / package).mkdir()
        identity = {"name": "context-engineering", "version": "3.0.0"}
        (self.root / ".plugin/plugin.json").write_text(json.dumps({**identity, "skills": "./skills/"}))
        (self.root / ".claude-plugin/plugin.json").write_text(json.dumps({**identity, "name": "wrong"}))
        (self.root / ".claude-plugin/marketplace.json").write_text(json.dumps({
            "metadata": {"version": identity["version"]},
            "plugins": [{**identity, "strict": False, "source": "./", "skills": ["./skills/sample"]}]
        }))
        (self.skill / "SKILL.md").touch()
        validator = Validator(self.root)
        validator.validate_manifests(["sample"])
        errors = [finding.message for finding in validator.findings]
        self.assertTrue(any("strict false" in msg for msg in errors))
        self.assertTrue(any("name must match" in msg for msg in errors))
