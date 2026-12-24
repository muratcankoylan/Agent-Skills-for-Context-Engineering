"""Release checks run against the projected plugin with no test tree or private inputs."""

import io
import json
import shutil
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import package_skills as package
finally:
    sys.path.pop(0)


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for filename in (*package.MANIFESTS, "INSTALL.md", "LICENSE", "replay.py", "REPLAY.md"):
            path = self.root / filename
            path.parent.mkdir(exist_ok=True)
            shutil.copyfile(package.ROOT / filename, path)
        (self.root / "INSTALL.md").write_text("Read the [map](SKILL.md).")
        (self.root / "REPLAY.md").write_text("Run the collection replay.")
        self.skill = self.root / "skills" / "sample"
        (self.skill / "references").mkdir(parents=True)
        (self.skill / "tests").mkdir()
        (self.skill / "tests" / "example.py").write_text("pass")
        path = self.root / ".claude-plugin/marketplace.json"
        market = json.loads(path.read_text())
        market["plugins"][0]["skills"] = ["./skills/sample"]
        path.write_text(json.dumps(market))
        version = market["metadata"]["version"]
        (self.root / "SKILL.md").write_text(f"[Sample](skills/sample/SKILL.md)\n\n**Version**: {version}\n")
        (self.skill / "SKILL.md").write_text(
            "---\nname: sample\ndescription: Verify a receipt against a transaction.\n---\n\n"
            "Work from this [record](references/record.md)."
        )
        self.record = self.skill / "references" / "record.md"
        self.record.write_text("Compare the receipt.")

    def test_output_is_repeatable_and_excludes_test_material(self):
        name, archive = package.build(self.root)
        self.assertEqual((name, archive), package.build(self.root))
        with ZipFile(io.BytesIO(archive)) as z:
            self.assertFalse(any("/tests/" in path for path in z.namelist()))

    def test_installation_guide_ships_with_all_its_dependencies(self):
        name, data = package.build(self.root)
        with ZipFile(io.BytesIO(data)) as archive:
            self.assertEqual(archive.read(f"{Path(name).stem}/INSTALL.md"),
                             (self.root / "INSTALL.md").read_bytes())
        (self.root / "INSTALL.md").write_text("[Setup](CONTRIBUTING.md)")
        with self.assertRaisesRegex(ValueError, "broken installed links"):
            package.build(self.root)

    def test_replay_guide_links_must_work_in_extracted_package(self):
        (self.root / "INSTALL.md").write_text("Read the [map](SKILL.md).")
        (self.root / "REPLAY.md").write_text("[Missing](skills/absent/SKILL.md)")
        with self.assertRaisesRegex(ValueError, "broken installed links"):
            package.build(self.root)

    def test_links_to_files_left_behind_fail_the_build(self):
        self.record.write_text("Run the [demo](../tests/example.py).")
        with self.assertRaisesRegex(ValueError, "broken installed links"):
            package.build(self.root)

    def test_installed_manifest_and_skill_identity_must_match(self):
        path = self.skill / "SKILL.md"
        original = path.read_text()
        path.write_text(original.replace("name: sample", "name: missing"))
        with self.assertRaisesRegex(ValueError, "does not match directory"):
            package.build(self.root)
        path.write_text(original)
        market = self.root / ".claude-plugin/marketplace.json"
        market.write_text(market.read_text().replace("./skills/sample", "./skills/absent"))
        with self.assertRaisesRegex(ValueError, "manifest skills differ"):
            package.build(self.root)

    def test_symlinks_are_not_published(self):
        (self.skill / "references" / "leak.md").symlink_to(self.root / "LICENSE")
        with self.assertRaisesRegex(ValueError, "linked package file"):
            package.build(self.root)
