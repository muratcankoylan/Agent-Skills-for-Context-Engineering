"""Plan a request and preview a reversible replacement for a resolved tool result.

All counts must use the same tokenizer and serialized form. Supply trusted
observations and an authorized reader of immutable, versioned records. This
helper neither mutates a request nor persists or deletes evidence.
"""

from collections.abc import Callable
from dataclasses import dataclass


def payload_room(*, input_limit: int, occupied: int, wrapper: int, reserve: int,
                 output: int, output_limit: int, shared_limit: int | None = None) -> int:
    """Return available input units. Negative room means even an empty result overflows."""
    counts = [input_limit, occupied, wrapper, reserve, output, output_limit]
    if shared_limit is not None:
        counts.append(shared_limit)
    if any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("counts must be nonnegative integers")
    if output > output_limit:
        raise ValueError("requested completion exceeds its own cap")
    cap = input_limit if shared_limit is None else min(input_limit, shared_limit - output)
    return cap - occupied - wrapper - reserve


@dataclass(frozen=True)
class Observation:
    call_id: str
    source: str
    status: str
    payload: str

    def __post_init__(self) -> None:
        for field in (self.call_id, self.source, self.status, self.payload):
            if not isinstance(field, str) or not field.strip():
                raise ValueError("supply call identity, versioned source, status and original text")


def preview_mask(observation: Observation, *, finding: str,
                 read_as_consumer: Callable[[str], Observation]) -> dict[str, str]:
    """Return a candidate payload only after the intended reader verifies the full record.

    Propagate lookup and permission errors. Keep the original active on failure.
    The caller must separately check fidelity, lifetime and fit after serialization.
    """
    if observation.status != "ok":
        raise ValueError("keep unresolved results visible")
    if not isinstance(finding, str) or not finding.strip():
        raise ValueError("supply the verified finding explicitly")
    if read_as_consumer(observation.source) != observation:
        raise ValueError("stored record differs from the active observation")
    return {
        "call_id": observation.call_id,
        "source": observation.source,
        "status": observation.status,
        "finding": finding,
        "omitted": "full tool payload",
    }


if __name__ == "__main__":
    print("Available payload units", payload_room(
        input_limit=12000, shared_limit=12000, occupied=9200, wrapper=50,
        reserve=150, output=2000, output_limit=4000,
    ))
    result = Observation("build-27", "build-27/deps@r7", "ok", "module A=3.1\nmodule B=4.0")
    archive = {result.source: result}
    print(preview_mask(result, finding="module A=3.1", read_as_consumer=archive.__getitem__))
