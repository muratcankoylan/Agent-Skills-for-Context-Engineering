"""Offline checks for reviewed summary updates and exact-answer probes.

Supply verified updates in chronological order. No text extraction, model call
or similarity score is used. Passing a literal probe cannot certify a handoff.
"""

from dataclasses import dataclass
from enum import Enum
import json


class StructuredSummarizer:
    """Merge reviewed records by section and stable identity.

    Use a distinct identity per scope. A correction replaces the active value
    for that identity. Include the reason for a reversal in its new value and
    retain the original evidence separately. Omitted records stay unchanged.
    """

    def __init__(self) -> None:
        self.sections: dict[str, dict[str, str]] = {}

    def update_from_span(self, updates: dict[str, dict[str, str]]) -> str:
        """Accept an explicit delta, never an unreviewed transcript."""
        if not isinstance(updates, dict) or not updates:
            raise ValueError("supply a nonempty mapping of sections to reviewed records")
        for section, records in updates.items():
            if not isinstance(section, str) or not section.strip() or not isinstance(records, dict) or not records:
                raise ValueError("each named section needs reviewed records")
            for identity, text in records.items():
                if not all(isinstance(value, str) and value.strip() for value in (identity, text)):
                    raise ValueError("record identities and values must be nonempty strings")

        # Validate the entire delta before changing any section.
        for section, records in updates.items():
            self.sections.setdefault(section, {}).update(records)
        return json.dumps(self.sections, ensure_ascii=False, indent=2)


class ProbeType(Enum):
    RECALL = "recall"
    ARTIFACT = "artifact"
    CONTINUATION = "continuation"
    DECISION = "decision"


@dataclass(frozen=True)
class Probe:
    """Use an independently verified literal answer or leave ground_truth unset for review."""
    probe_type: ProbeType
    question: str
    ground_truth: str | None = None
    context_reference: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.probe_type, ProbeType) or not isinstance(self.question, str) or not self.question.strip():
            raise ValueError("each probe requires a type and question")
        if self.ground_truth is not None and (
            not isinstance(self.ground_truth, str) or not self.ground_truth.strip()
        ):
            raise ValueError("supply a nonblank exact answer or leave it unset")


@dataclass(frozen=True)
class EvaluationResult:
    probe: Probe
    verdict: str


class CompressionEvaluator:
    """Record one captured response per probe. Keep missing and review cases visible."""

    def __init__(self) -> None:
        self.results: dict[str, EvaluationResult] = {}

    def evaluate(self, probe: Probe, response: str | None) -> EvaluationResult:
        if probe.question in self.results:
            raise ValueError("duplicate probe question")
        if response is None:
            verdict = "missing"
        elif not isinstance(response, str):
            raise ValueError("expected a text response")
        elif not response.strip():
            verdict = "blank"
        elif probe.ground_truth is None:
            verdict = "review"
        elif response == probe.ground_truth:
            verdict = "match"
        else:
            verdict = "mismatch"
        result = EvaluationResult(probe, verdict)
        self.results[probe.question] = result
        return result

    def get_summary(self) -> dict:
        if not self.results:
            raise ValueError("no probes evaluated")
        return {
            "total_evaluations": len(self.results),
            "by_question": {question: result.verdict for question, result in self.results.items()},
        }


def evaluate_compression_quality(probes: list[Probe], captures: dict[str, str]) -> dict:
    """Compare a frozen set of probes with independently captured answers, keyed by question."""
    if captures.keys() - {probe.question for probe in probes}:
        raise ValueError("capture contains an unknown question")
    if any(not isinstance(value, str) for value in captures.values()):
        raise ValueError("captures must contain text")
    evaluator = CompressionEvaluator()
    for probe in probes:
        evaluator.evaluate(probe, captures.get(probe.question))
    return evaluator.get_summary()


if __name__ == "__main__":
    # Show a merge using synthetic, explicitly reviewed records. No worker was tested.
    summary = StructuredSummarizer()
    summary.update_from_span({
        "artifacts": {"src/client.py": "Raised timeout at r16"},
        "goal": {"request": "Prevent duplicate requests without changing the timeout"},
    })
    print(summary.update_from_span({
        "artifacts": {"src/client.py": "Timeout change reverted. Retry policy edited at r17."},
        "checks": {"r17": "Timed out. Check recorded request IDs before retrying."},
    }))
