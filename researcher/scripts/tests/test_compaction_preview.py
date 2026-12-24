"""Check independent limits and the conditions for a reversible mask."""

from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skills/context-optimization/scripts"))
from compaction import Observation, payload_room, preview_mask


class PreviewTests(unittest.TestCase):
    def test_limits_are_independent(self):
        counts = dict(input_limit=12000, occupied=9200, wrapper=50, reserve=150, output=2000, output_limit=4000)
        self.assertEqual(payload_room(**counts), 2600)
        self.assertEqual(payload_room(**counts, shared_limit=12000), 600)
        self.assertEqual(payload_room(**counts, shared_limit=20000), 2600)
        self.assertEqual(payload_room(**counts, shared_limit=11000), -400)
        for invalid in [dict(output=4001), dict(wrapper=-1), dict(occupied=True), dict(shared_limit=1.5)]:
            with self.assertRaises(ValueError):
                payload_room(**(counts | invalid))

    def test_mask_needs_exact_accessible_observation(self):
        original = Observation("call1", "run1/log@r1", "ok", "Session 42 at 3/10")
        finding = "Session 42 at 3/10"
        store = {original.source: original}
        def preview():
            return preview_mask(original, finding=finding, read_as_consumer=store.__getitem__)
        self.assertEqual(preview()["finding"], finding)
        for changed in [dict(call_id="call2"), dict(payload="Session 43"), dict(source="run2/log@r2")]:
            store[original.source] = replace(original, **changed)
            with self.assertRaises(ValueError):
                preview()
        store.clear()
        with self.assertRaises(KeyError):
            preview()
        def deny(source):
            raise PermissionError(source)
        with self.assertRaises(PermissionError):
            preview_mask(original, finding=finding, read_as_consumer=deny)
        with self.assertRaises(ValueError):
            preview_mask(replace(original, status="pending"), finding=finding, read_as_consumer=deny)
