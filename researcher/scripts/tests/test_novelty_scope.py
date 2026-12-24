"""A researcher's own report must not turn a proposal into prior art."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from researcher.scripts.novelty_check import corpus_documents


class NoveltyScopeTests(unittest.TestCase):
    def test_only_current_run_is_excluded(self):
        with TemporaryDirectory() as workspace:
            root = Path(workspace)
            own = "researcher/runs/paper/proposals/skill-proposal.md"
            others = [
                "researcher/runs/paper-v2/reports/pr-readiness.md",
                "researcher/runs/other/proposals/skill-proposal.md",
                "researcher/fixtures/paper.md",
                "skills/paper/SKILL.md",
            ]
            all_docs = others + [own, "researcher/runs/paper/reports/pr-readiness.md",
                                 "researcher/runs/paper/THREAD.md"]
            for name in all_docs:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("same content", encoding="utf-8")
            def documents(exclude):
                return {d["path"] for d in corpus_documents(root, exclude)}
            self.assertEqual(documents(root / own), set(others))
            self.assertEqual(documents(None), set(all_docs))
            self.assertEqual(documents(root / others[-1]), set(all_docs) - {others[-1]})

    def test_skill_content_includes_unconventional_headings_and_excludes_discovery(self):
        with TemporaryDirectory() as workspace:
            root = Path(workspace)
            skill = root / "skills/sample/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nname: sample\ndescription: routing only\n---\n"
                             "## Practical Guidance\nRead.\n## Refuse replay\n- [Check](notes.md) the account.")
            document, = corpus_documents(root)
            self.assertIn("the account", document["text"])
            self.assertIn("Read.", document["text"])
            self.assertNotIn("routing only", document["text"])
