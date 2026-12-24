"""Single-writer, in-process example of scoped facts with two time axes.

Use synthetic data and a scope already authorized by the caller. No disk,
network, credentials, access control or semantic search. Only explicit changes
to a single-valued property are supported. Timestamps must be UTC.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


def _require_text(*fields: str) -> None:
    if not all(isinstance(field, str) and field.strip() for field in fields):
        raise ValueError("expected nonblank text")


def _require_utc(*times: datetime) -> None:
    if not all(isinstance(t, datetime) and t.utcoffset() == timedelta(0) for t in times):
        raise ValueError("expected UTC timestamps")


@dataclass(frozen=True)
class Fact:
    scope: str
    subject: str
    field: str
    value: str
    record_id: str
    source: str
    effective_from: datetime
    recorded_at: datetime
    supersedes: str | None = None

    def __post_init__(self) -> None:
        _require_text(self.scope, self.subject, self.field, self.value, self.record_id, self.source)
        if self.supersedes is not None:
            _require_text(self.supersedes)
        _require_utc(self.effective_from, self.recorded_at)


class FactStore:
    """Exact lookup with explicit predecessor checks and scoped record IDs."""

    def __init__(self) -> None:
        self._records: dict[tuple[str, str], Fact] = {}

    def _history(self, scope: str, subject: str, field: str):
        return (fact for fact in self._records.values()
                if (fact.scope, fact.subject, fact.field) == (scope, subject, field))

    def record(self, fact: Fact) -> None:
        """Accept an identical replay. Reject ambiguous or out-of-order changes."""
        key = (fact.scope, fact.record_id)
        if key in self._records:
            if self._records[key] != fact:
                raise ValueError("record ID already used for different content")
            return

        history = self._history(fact.scope, fact.subject, fact.field)
        previous = max(history, key=lambda f: f.recorded_at, default=None)
        if fact.supersedes != (previous.record_id if previous else None):
            raise ValueError("expected the current predecessor in this scope")
        if previous and (fact.recorded_at <= previous.recorded_at
                         or fact.effective_from < previous.effective_from):
            raise ValueError("change would reorder history")
        self._records[key] = fact

    def read_at(
        self, scope: str, subject: str, field: str, *, effective_at: datetime, known_at: datetime,
    ) -> Fact | None:
        """Return the version applicable at effective_at and visible by known_at."""
        _require_text(scope, subject, field)
        _require_utc(effective_at, known_at)
        eligible = (f for f in self._history(scope, subject, field)
                    if f.recorded_at <= known_at and f.effective_from <= effective_at)
        return max(eligible, key=lambda f: f.recorded_at, default=None)

    def forget(self, scope: str, subject: str) -> int:
        """Drop all versions and fields for this subject from this store only."""
        _require_text(scope, subject)
        keys = [key for key, fact in self._records.items()
                if fact.scope == scope and fact.subject == subject]
        for key in keys:
            del self._records[key]
        return len(keys)


if __name__ == "__main__":
    store = FactStore()
    friday, monday, tuesday, wednesday = (
        datetime(2026, 5, day, tzinfo=timezone.utc) for day in (1, 4, 5, 6)
    )
    store.record(Fact("blue", "team-7", "region", "west", "A", "policy A", friday, friday))
    store.record(Fact("blue", "team-7", "region", "east", "B", "change B", monday, wednesday, "A"))
    for cutoff in (tuesday, wednesday):
        result = store.read_at("blue", "team-7", "region", effective_at=tuesday, known_at=cutoff)
        print("Tuesday region as known on", cutoff.date(), result.value, "from", result.source)
    print("Records forgotten", store.forget("blue", "team-7"))
