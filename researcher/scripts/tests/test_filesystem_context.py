"""Regression checks for ownership in the bundled scratchpad example."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[3] / "skills/filesystem-context/scripts"
sys.path.insert(0, str(SCRIPTS))
try:
    from filesystem_context import ScratchPadManager
finally:
    sys.path.pop(0)


class ScratchPadTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()

    def test_demo_preserves_existing_workspace(self):
        sentinel = self.root / "demo_scratch" / "user.txt"
        sentinel.parent.mkdir()
        sentinel.write_text("unrelated")
        subprocess.run(
            [sys.executable, str(SCRIPTS / "filesystem_context.py")],
            cwd=self.root, check=True, capture_output=True, timeout=10,
        )
        self.assertEqual(sentinel.read_text(), "unrelated")
        self.assertEqual(list(sentinel.parent.iterdir()), [sentinel])

    def test_source_label_cannot_choose_storage_path(self):
        directory = self.root / "scratch"
        manager = ScratchPadManager(str(directory))
        for label in ("../other", str(self.root / "other"), "same", "same"):
            result = manager.offload("café", label)
            path = Path(result["path"]).resolve()
            self.assertEqual(path.parent, directory)
            self.assertEqual(path.read_text(encoding="utf-8"), "café")
            self.assertEqual(result["source"], label)
        self.assertEqual(len(list(directory.iterdir())), 4)

    def test_cleanup_only_releases_expired_owned_files(self):
        manager = ScratchPadManager(str(self.root))
        other = ScratchPadManager(str(self.root))
        expired = Path(manager.offload("expired", "test")["path"])
        current = Path(manager.offload("current", "test")["path"])
        peer = Path(other.offload("peer", "test")["path"])
        replaced = Path(manager.offload("obsolete", "test")["path"])
        replacement = self.root / "replacement.txt"
        replacement.write_text("replacement")
        replacement.replace(replaced)
        for path in (expired, peer, replaced):
            os.utime(path, (1, 1))
        self.assertEqual(manager.cleanup(), 1)
        self.assertFalse(expired.exists())
        self.assertEqual(current.read_text(), "current")
        self.assertEqual(peer.read_text(), "peer")
        self.assertEqual(replaced.read_text(), "replacement")
        self.assertEqual(manager.cleanup(), 0)


if __name__ == "__main__":
    unittest.main()
