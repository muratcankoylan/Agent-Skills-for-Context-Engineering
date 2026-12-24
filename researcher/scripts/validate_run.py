#!/usr/bin/env python3
"""Validate publish readiness for a single research run.

This complements validate_repo.py. Repo validation answers whether the corpus is
structurally healthy; run validation answers whether one run is ready to produce
reviewable corpus changes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from build_inventory import parse_json_text
from novelty_check import structured_proposal_text
from validate_repo import REQUIRED_SOURCE_EVAL_KEYS, Validator


ROOT = Path(__file__).resolve().parents[2]
VALID_STATES = {
    "initialized",
    "retrieved",
    "evaluated",
    "proposed",
    "novelty_checked",
    "validated",
    "pr_ready",
    "closed",
}
VALID_CLOSE_STATUS = {"accepted", "rejected", "reference-only", "abandoned"}
PLACEHOLDER_PATTERNS = [
    r"\[Short Title\]",
    r"Describe the implementable mechanism",
    r"State one of:",
    r'path: ""',
    r'section: ""',
    r'summary: ""',
    r"Verdict: pending",
]


def novelty_input_digest(proposal: Path) -> str:
    # The result fields are filled in after the check. Bind only the same
    # proposal sections that the novelty checker compares.
    text = structured_proposal_text(proposal.read_text(encoding="utf-8").strip())
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class Finding:
    severity: str
    path: str
    message: str


class RunValidator:
    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir.resolve()
        self.root = ROOT.resolve()
        self.findings: list[Finding] = []

    def rel(self, path: Path | str) -> str:
        p = Path(path)
        try:
            return str(p.relative_to(self.root))
        except ValueError:
            return str(p)

    def error(self, path: Path | str, message: str) -> None:
        self.findings.append(Finding("error", self.rel(path), message))

    def warn(self, path: Path | str, message: str) -> None:
        self.findings.append(Finding("warning", self.rel(path), message))

    def run(self) -> dict[str, Any]:
        if not self.run_dir.exists():
            self.error(self.run_dir, "run directory missing")
        else:
            state_data = self.validate_state() or {}
            current_state = state_data.get("current_state")
            if current_state == "closed":
                self.validate_closure(state_data)
            # A rejected or reference-only run can stop before retrieval.
            if current_state != "closed" or state_data.get("close_status") == "accepted":
                if current_state not in ("novelty_checked", "validated", "pr_ready", "closed"):
                    self.error("run-state.json", "complete the novelty check before validation")
                source_url = state_data.get("source_url")
                self.validate_queue(state_data)
                source_status = self.validate_source_evaluation(source_url)
                self.validate_proposal(source_status, source_url)
                self.validate_novelty()
                if current_state in ("pr_ready", "closed"):
                    self.validate_pr_readiness()

        errors = sum(1 for finding in self.findings if finding.severity == "error")
        warnings = sum(1 for finding in self.findings if finding.severity == "warning")
        return {
            "ok": errors == 0,
            "run_dir": self.rel(self.run_dir),
            "summary": {"errors": errors, "warnings": warnings},
            "findings": [asdict(finding) for finding in self.findings],
        }

    def validate_state(self) -> dict[str, Any] | None:
        path = self.run_dir / "run-state.json"
        data = self.load_json(path)
        if not isinstance(data, dict):
            return None
        current = data.get("current_state")
        if not isinstance(current, str) or current not in VALID_STATES:
            self.error(path, f"current_state must be one of {sorted(VALID_STATES)}")
        if not isinstance(data.get("state_history"), list) or not data["state_history"]:
            self.error(path, "state_history must be a non-empty list")
        elif not isinstance(data["state_history"][-1], dict) or data["state_history"][-1].get("state") != current:
            self.error(path, "latest transition disagrees with current_state")
        locked = data.get("locked_surfaces")
        if not isinstance(locked, list):
            self.error(path, "locked_surfaces must be a list")
            return data
        for required in [
            "researcher/rubrics/content-curation.md",
            "researcher/mechanisms/registry.jsonl",
            ".claude-plugin/marketplace.json",
            ".plugin/plugin.json",
        ]:
            if required not in locked:
                self.error(path, f"locked surface missing: {required}")
        return data

    def validate_queue(self, state: dict[str, Any]) -> None:
        queue = self.run_dir / "sources" / "queue.jsonl"
        if not queue.is_file():
            self.error(queue, "source queue missing")
            return
        try:
            records = [parse_json_text(line) for line in queue.read_text(encoding="utf-8").splitlines() if line.strip()]
        except ValueError as exc:
            self.error(queue, f"invalid source queue: {exc}")
            return
        if len(records) != 1 or not isinstance(records[0], dict):
            self.error(queue, "expected one source record per run")
            return
        record = records[0]
        source_url = state.get("source_url")
        if not record.get("id") or not record.get("title") or record.get("url") != source_url:
            self.error(queue, "queue must identify the run's source")
        if record.get("retrieval_status") != "retrieved" or not record.get("retrieved_at"):
            self.error(queue, "missing completed retrieval")
        raw = record.get("raw_evidence")
        if not isinstance(raw, list) or not all(isinstance(name, str) and name for name in raw):
            self.error(queue, "raw_evidence must list evidence paths")
            return
        base = self.run_dir / "sources" / "evidence" / "raw"
        history = state.get("state_history")
        if isinstance(history, list):
            receipt = next((step.get("evidence") for step in reversed(history)
                            if isinstance(step, dict) and step.get("state") == "retrieved"), None)
            if receipt != (", ".join(raw) or "manual retrieval recorded"):
                self.error(queue, "queue disagrees with the last retrieval")
        if not raw:
            notes = record.get("retrieval_notes")
            # Prior daemons sometimes discarded their queue paths on the
            # second write. Do not relabel those receipts as manual reviews.
            if (not source_url or not isinstance(notes, str) or not notes.strip()
                    or (base.parent / "retrieval.md").exists()):
                self.error(queue, "missing evidence files or manual retrieval notes")
            else:
                self.warn(queue, "manual source review without a retained copy")
        for name in raw:
            path = self.root / name
            if (Path(name).is_absolute() or path.parent != base or path.resolve() != path
                    or not path.is_file() or not path.stat().st_size):
                self.error(queue, "raw evidence must be a nonempty file in this run's evidence directory")

    def validate_source_evaluation(self, source_url: str | None = None) -> str | None:
        eval_dir = self.run_dir / "sources" / "evaluations"
        if not eval_dir.exists():
            self.error(eval_dir, "source evaluations directory missing")
            return None
        completed = sorted(path for path in eval_dir.glob("*.json") if "draft" not in path.stem)
        drafts = sorted(eval_dir.glob("*draft*.json"))
        if drafts and not completed:
            self.error(eval_dir, "run has only draft source evaluations")
            return None
        if len(completed) != 1:
            self.error(eval_dir, "expected one completed source evaluation")
            return None

        data = self.load_json(completed[0])
        if not isinstance(data, dict):
            return None
        if (not REQUIRED_SOURCE_EVAL_KEYS.issubset(data)
                or any(not isinstance(data[key], dict) for key in ("source", "decision", "gatekeeper", "scoring", "extraction"))):
            self.error(completed[0], "incomplete source evaluation")
            return None
        if source_url is not None and data["source"].get("url") != source_url:
            self.error(completed[0], "evaluation does not match the queued source")
        checker = Validator(self.root)
        try:
            checker.validate_source_eval_shape(completed[0], data)
        except (AttributeError, TypeError, ValueError):
            self.error(completed[0], "invalid rubric structure")
        for finding in checker.findings:
            self.error(completed[0], finding.message)
        status = data["source"].get("retrieval_status")
        if status != "retrieved":
            self.error(completed[0], "publish-ready run requires retrieved source evaluation")
        if data.get("decision", {}).get("verdict") == "REJECT":
            self.error(completed[0], "rejected source cannot produce publish-ready changes")
        return str(status) if status else None

    def validate_proposal(self, source_status: str | None, source_url: str | None = None) -> None:
        path = self.run_dir / "proposals" / "skill-proposal.md"
        if not path.exists():
            self.error(path, "skill proposal missing")
            return
        text = path.read_text(encoding="utf-8")
        for pattern in PLACEHOLDER_PATTERNS:
            if re.search(pattern, text):
                self.error(path, f"proposal still contains placeholder: {pattern}")
        required_prefixes = [
            "- URL:",
            "- Title:",
            "- Author or organization:",
            "- Source type:",
            "- Retrieval status:",
            "- Evaluation file:",
            "- Decision:",
            "- Target path:",
            "- Activation scenario:",
            "- Command:",
            "- Verdict:",
            "- Max mechanism overlap:",
            "- Top mechanism overlaps:",
            "- Evidence limitations:",
            "- Possible duplication:",
            "- Required human review:",
        ]
        lines = text.splitlines()
        for prefix in required_prefixes:
            values = [line[len(prefix):].strip() for line in lines if line.startswith(prefix)]
            if len(values) != 1 or not values[0]:
                self.error(path, f"proposal requires one value for {prefix}")
            elif prefix == "- URL:" and source_url and values[0] != source_url:
                self.error(path, "proposal names a different source")
            elif prefix == "- Retrieval status:" and values[0] != "retrieved":
                self.error(path, "proposal requires a retrieved source")
        in_evidence = False
        has_evidence_row = False
        for line in lines:
            if line.startswith("## "):
                in_evidence = line.strip() == "## Evidence"
            if not in_evidence or not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) == 3 and all(cells) and cells[0] != "Claim" and set(cells[0]) != {"-"}:
                has_evidence_row = True
                break
        if not has_evidence_row:
            self.error(path, "proposal requires a claim, supporting evidence and source")
        if source_status != "retrieved" and has_evidence_row:
            self.error(path, "proposal cites evidence from a source that is not fully retrieved")

    def validate_novelty(self) -> None:
        path = self.run_dir / "reports" / "novelty-result.json"
        data = self.load_json(path)
        if not isinstance(data, dict):
            return
        proposal = self.run_dir / "proposals" / "skill-proposal.md"
        if ("proposal_sha256" in data and proposal.is_file()
                and data["proposal_sha256"] != novelty_input_digest(proposal)):
            self.error(path, "proposal changed after the novelty check")
        verdict = data.get("verdict")
        if verdict not in ("pass", "human_review", "likely_duplicate") or data.get("error"):
            self.error(path, "novelty verdict is invalid")
        rationale = data.get("human_review_rationale")
        if verdict != "pass" and not (isinstance(rationale, str) and rationale.strip()):
            self.error(path, "non-pass novelty verdict requires human_review_rationale")

    def validate_pr_readiness(self) -> None:
        path = self.run_dir / "reports" / "pr-readiness.md"
        if not path.exists():
            self.error(path, "PR readiness notes missing")
            return
        text = path.read_text(encoding="utf-8")
        for required in ["## Summary", "## Test Plan", "## Risks", "human approval"]:
            if required not in text:
                self.error(path, f"PR readiness notes missing {required}")

    def validate_closure(self, state: dict[str, Any]) -> None:
        path = self.run_dir / "reports" / "closure.json"
        data = self.load_json(path)
        if not isinstance(data, dict):
            return
        if not isinstance(data.get("status"), str) or data["status"] not in VALID_CLOSE_STATUS:
            self.error(path, f"closure status must be one of {sorted(VALID_CLOSE_STATUS)}")
        if not isinstance(data.get("reason"), str) or not data["reason"].strip():
            self.error(path, "closure reason is required")
        if data.get("status") != state.get("close_status") or data.get("reason") != state.get("close_reason"):
            self.error(path, "closure disagrees with run state")
        reviewer = data.get("reviewed_by")
        if data.get("status") == "accepted" and not (isinstance(reviewer, str) and reviewer.strip()):
            self.error(path, "acceptance requires a reviewer")

    def load_json(self, path: Path) -> Any:
        if not path.exists():
            self.error(path, "JSON file missing")
            return None
        try:
            data = parse_json_text(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                self.error(path, "expected a JSON object")
                return None
            return data
        except (OSError, ValueError) as exc:
            self.error(path, f"invalid JSON: {exc}")
            return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate publish readiness for a research run")
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    result = RunValidator(args.run_dir).run()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        summary = result["summary"]
        print(
            f"Run validation {'passed' if result['ok'] else 'failed'}: "
            f"{summary['errors']} errors, {summary['warnings']} warnings"
        )
        for finding in result["findings"]:
            print(f"[{finding['severity']}] {finding['path']}: {finding['message']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
