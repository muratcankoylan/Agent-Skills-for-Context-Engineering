"""Probes use verified exact answers. Free-form rationales need independent review."""

import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    from compression_evaluator import Probe, ProbeType, evaluate_compression_quality
finally:
    sys.path.pop(0)


class CompressionEvaluatorTests(unittest.TestCase):
    def test_artifact_requires_exact_answer(self):
        question = "Which file changed? Return just its path."
        probe = Probe(ProbeType.ARTIFACT, question, "src/app.py")
        for answer, verdict in [
            ("src/app.py", "match"),
            ("src/app.py.old", "mismatch"),
            ("src/app.py was never changed. " + "See README.md. " * 50, "mismatch"),
        ]:
            with self.subTest(answer=answer):
                results = evaluate_compression_quality([probe], {question: answer})
                self.assertEqual(results["by_question"][question], verdict)

    def test_missing_and_ungraded_probes_stay_visible(self):
        probes = [
            Probe(ProbeType.RECALL, "Error code?", "401"),
            Probe(ProbeType.CONTINUATION, "Next operation ID?", "check-17"),
            Probe(ProbeType.DECISION, "Why was the timeout increase reverted?"),
        ]
        summary = evaluate_compression_quality(probes, {
            "Next operation ID?": "",
            "Why was the timeout increase reverted?": "It masked the duplicate.",
        })
        self.assertEqual(summary["total_evaluations"], 3)
        self.assertEqual(list(summary["by_question"].values()), ["missing", "blank", "review"])


if __name__ == "__main__":
    unittest.main()
