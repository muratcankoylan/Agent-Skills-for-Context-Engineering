"""Check both time axes, scope and deletion in the offline memory example."""

import sys
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skills/memory-systems/scripts"))
try:
    from memory_store import Fact, FactStore
finally:
    sys.path.pop(0)


class FactStoreTests(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 5, 1, tzinfo=timezone.utc)
        self.effective = self.start + timedelta(days=3)
        self.recorded = self.effective + timedelta(days=2)
        self.first = Fact("blue", "team-7", "region", "west", "A", "policy@v1", self.start, self.start)
        self.new = Fact("blue", "team-7", "region", "east", "B", "change@v2",
                        self.effective, self.recorded, "A")
        self.store = FactStore()
        self.store.record(self.first)
        self.store.record(self.new)

    def read(self, effective_at, known_at, scope="blue", subject="team-7"):
        return self.store.read_at(scope, subject, "region", effective_at=effective_at, known_at=known_at)

    def test_late_record_reconstructs_what_was_known_and_returns_provenance(self):
        tick = timedelta(microseconds=1)
        self.assertIsNone(self.read(self.start - tick, self.recorded))
        self.assertIsNone(self.read(self.start, self.start - tick))
        self.assertEqual(self.read(self.effective - tick, self.recorded), self.first)
        self.assertEqual(self.read(self.effective, self.recorded - tick), self.first)
        self.assertEqual(self.read(self.effective, self.recorded), self.new)
        self.assertEqual(self.read(self.recorded, self.recorded).source, "change@v2")

    def test_idempotency_and_stale_writes(self):
        self.store.record(self.first)
        self.store.record(self.new)
        later = self.recorded + timedelta(days=1)
        change = replace(self.new, record_id="C", recorded_at=later, supersedes="B", value="central")
        for invalid in [
            replace(self.new, value="different"), replace(change, supersedes="A"),
            replace(change, scope="red"), replace(change, recorded_at=self.recorded),
            replace(change, effective_from=self.start),
        ]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.store.record(invalid)
        self.store.record(change)
        self.assertEqual(self.read(self.effective, self.recorded), self.new)
        self.assertEqual(self.read(self.effective, later), change)
        self.assertEqual(self.store.forget("blue", "team-7"), 3)

    def test_forgetting_erases_history_without_crossing_subject_or_scope(self):
        other_scope = replace(self.first, scope="red", value="south")
        other_subject = replace(self.first, subject="team-8", record_id="C")
        for fact in (other_scope, other_subject, replace(self.first, field="colour", record_id="D")):
            self.store.record(fact)
        self.assertEqual(self.store.forget("blue", "team-7"), 3)
        self.assertEqual(self.store.forget("blue", "team-7"), 0)
        self.assertIsNone(self.read(self.start, self.start))
        self.assertIsNone(self.read(self.recorded, self.recorded))
        self.assertEqual(self.read(self.recorded, self.recorded, scope="red"), other_scope)
        self.assertEqual(self.read(self.recorded, self.recorded, subject="team-8"), other_subject)

    def test_empty_scope_missing_source_and_ambiguous_time_fail(self):
        for change in [{"scope": " "}, {"source": ""}, {"recorded_at": self.start.replace(tzinfo=None)}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                replace(self.first, **change)
        with self.assertRaises(ValueError):
            self.read(self.effective, self.recorded.replace(tzinfo=None))
        with self.assertRaises(ValueError):
            self.store.forget("", "team-7")


if __name__ == "__main__":
    unittest.main()
