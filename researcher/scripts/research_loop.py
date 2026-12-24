#!/usr/bin/env python3
"""Create and manage file-based research-to-skill runs.

This runner does not call an LLM. It creates durable artifacts that autonomous
agents or humans can fill in, then runs deterministic validation.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from uuid import uuid4

from build_inventory import atomic_write_text, parse_json_text
from loop_common import queue_lock, write_json, write_jsonl
from skill_frontmatter import parse_frontmatter
from validate_run import RunValidator, VALID_CLOSE_STATUS, novelty_input_digest


ROOT = Path(__file__).resolve().parents[2]
RESEARCHER = ROOT / "researcher"
LOCKED_SURFACES = [
    "researcher/rubrics/content-curation.md",
    "researcher/rubrics/skill-change.md",
    "researcher/rubrics/harness-change.md",
    "researcher/mechanisms/registry.jsonl",
    ".claude-plugin/marketplace.json",
    ".claude-plugin/plugin.json",
    ".plugin/plugin.json",
    "researcher/scripts/validate_repo.py",
]
# A revised source or proposal starts its downstream checks again. Terminal
# runs can be inspected but never reopened through a mutating command.
STAGES = ("initialized", "retrieved", "evaluated", "proposed", "novelty_checked", "validated", "pr_ready")
PREREQUISITE = {
    "retrieve": "initialized",
    "evaluate": "retrieved",
    "propose": "evaluated",
    "novelty": "proposed",
    "validate-run": "novelty_checked",
    "pr-ready": "validated",
    "promote-mechanisms": "validated",
    "close": "initialized",
}


def slugify(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value[:64] or "research-run"


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> Any:
    return parse_json_text(path.read_text(encoding="utf-8"))


def run_relative(run_dir: Path) -> str:
    return str(run_dir.relative_to(ROOT))


def state_path(run_dir: Path) -> Path:
    return run_dir / "run-state.json"


def initial_state(run_dir: Path, title: str, source_url: str | None) -> dict[str, Any]:
    timestamp = utc_now()
    return {
        "run_id": run_dir.name,
        "title": title,
        "source_url": source_url or "",
        "current_state": "initialized",
        "close_status": None,
        "close_reason": None,
        "locked_surfaces": LOCKED_SURFACES,
        "editable_surfaces": [
            f"{run_relative(run_dir)}/sources/",
            f"{run_relative(run_dir)}/proposals/",
            f"{run_relative(run_dir)}/reports/",
            f"{run_relative(run_dir)}/logs/",
        ],
        "state_history": [
            {
                "state": "initialized",
                "timestamp": timestamp,
                "reason": "run initialized",
                "evidence": run_relative(run_dir),
            }
        ],
        "created_at": timestamp,
        "updated_at": timestamp,
    }


def load_state(run_dir: Path) -> dict[str, Any]:
    path = state_path(run_dir)
    return load_json(path)


def write_state(run_dir: Path, state: dict[str, Any]) -> None:
    state["updated_at"] = utc_now()
    write_json(state_path(run_dir), state)


def set_state(run_dir: Path, state_name: str, reason: str, evidence: str = "") -> None:
    state = load_state(run_dir)
    state["current_state"] = state_name
    state.setdefault("state_history", []).append(
        {
            "state": state_name,
            "timestamp": utc_now(),
            "reason": reason,
            "evidence": evidence,
        }
    )
    write_state(run_dir, state)
    append_thread_decision(run_dir, f"state -> {state_name}", reason, evidence, "continue run")


def append_thread_decision(run_dir: Path, decision: str, reason: str, evidence: str, next_action: str) -> None:
    thread = run_dir / "THREAD.md"
    if not thread.exists():
        return
    entry = (
        "\n```text\n"
        f"{utc_now()} decision: {decision}\n"
        f"reason: {reason}\n"
        f"evidence: {evidence}\n"
        f"next: {next_action}\n"
        "```\n"
    )
    with thread.open("a", encoding="utf-8") as handle:
        handle.write(entry)


def create_thread(run_dir: Path, title: str, source_url: str | None) -> None:
    thread = f"""# Research Thread: {run_dir.name}

## Mission

- Objective: {title}
- Scope: Evaluate candidate sources and produce reviewable skill proposals.
- Started: {utc_now()}
- Owner: autonomous-research-loop
- Current status: active

## Locked Surfaces

- `researcher/rubrics/content-curation.md`
- `researcher/rubrics/skill-change.md`
- `researcher/rubrics/harness-change.md`
- `researcher/mechanisms/registry.jsonl`
- `.claude-plugin/marketplace.json`
- `.claude-plugin/plugin.json`
- `.plugin/plugin.json`
- `researcher/scripts/validate_repo.py`
- Branches, commits, PRs, pushes and merges each require explicit approval.

## Editable Surfaces

- `{run_dir.relative_to(ROOT)}/sources/`
- `{run_dir.relative_to(ROOT)}/proposals/`
- `{run_dir.relative_to(ROOT)}/reports/`

## Source Queue

| ID | Source | Status | Next Action |
| --- | --- | --- | --- |
| S001 | {source_url or 'TBD'} | discovered | evaluate |

## Decisions

```text
T+00:00 decision: run initialized
reason: file-based research loop created durable state
evidence: {run_dir.relative_to(ROOT)}
next: fill source evaluation and skill proposal
```

## Experiments And Evaluations

| ID | Artifact | Rubric | Result | Notes |
| --- | --- | --- | --- | --- |

## Open Questions

- None recorded.

## Handover Summary

- Best current candidate: none yet
- Rejected candidates: none yet
- Unresolved risks: source evaluation is a draft until rubric fields are completed
- Files to read first: `THREAD.md`, `sources/evaluations/source-evaluation-draft.json`, `proposals/skill-proposal.md`
- Next concrete action: retrieve the source and complete content curation
"""
    (run_dir / "THREAD.md").write_text(thread, encoding="utf-8")


def create_source_evaluation(
    run_dir: Path,
    title: str,
    source_url: str,
    author_or_org: str,
    source_type: str,
) -> None:
    template = load_json(RESEARCHER / "templates" / "source-evaluation.json")
    template["evaluation_id"] = str(uuid4())
    template["timestamp"] = utc_now()
    template["source"].update(
        {
            "url": source_url,
            "title": title,
            "author_or_org": author_or_org,
            "published_at": "",
            "source_type": source_type,
            "retrieval_status": "partial" if source_url else "failed",
            "primary_or_secondary": "primary",
        }
    )
    template["decision"].update(
        {
            "verdict": "HUMAN_REVIEW",
            "override_triggered": "null",
            "confidence": "low",
            "justification": "Draft scaffold. Complete gates and scoring after retrieval.",
        }
    )
    write_json(run_dir / "sources" / "evaluations" / "source-evaluation-draft.json", template)


def create_skill_proposal(run_dir: Path, title: str, source_url: str) -> None:
    proposal = (RESEARCHER / "templates" / "skill-proposal.md").read_text(encoding="utf-8")
    proposal = proposal.replace("# Skill Proposal: [Short Title]", f"# Skill Proposal: {title}")
    proposal = proposal.replace("- URL:", f"- URL: {source_url}")
    proposal = proposal.replace("- Title:", f"- Title: {title}")
    proposal = proposal.replace("- Retrieval status:", "- Retrieval status: partial")
    proposal = proposal.replace("- Decision: APPROVE / HUMAN_REVIEW / REJECT", "- Decision: HUMAN_REVIEW")
    (run_dir / "proposals" / "skill-proposal.md").write_text(proposal, encoding="utf-8")
    (run_dir / "proposals" / "mechanism-proposal.jsonl").write_text(
        (RESEARCHER / "templates" / "mechanism-proposal.jsonl").read_text(encoding="utf-8"),
        encoding="utf-8",
    )


def update_queue(run_dir: Path, **updates: Any) -> None:
    queue = run_dir / "sources" / "queue.jsonl"
    if not queue.exists():
        raise FileNotFoundError(f"source queue missing: {queue}")
    records = load_jsonl(queue)
    if len(records) != 1 or not isinstance(records[0], dict):
        raise ValueError("expected one source record per run")
    records[0].update(updates)
    write_jsonl(queue, records)


def completed_evaluation(run_dir: Path) -> Path:
    eval_dir = run_dir / "sources" / "evaluations"
    completed = sorted(path for path in eval_dir.glob("*.json") if "draft" not in path.stem)
    if len(completed) != 1:
        raise ValueError("expected exactly one completed source evaluation")
    return completed[0]


def proposal_file(run_dir: Path) -> Path:
    path = run_dir / "proposals" / "skill-proposal.md"
    if not path.exists():
        raise FileNotFoundError(f"skill proposal missing: {path}")
    return path


def retrieve_source(args: argparse.Namespace) -> int:
    run_dir = args.run_dir.resolve()
    if args.if_initialized and load_state(run_dir)["current_state"] != "initialized":
        return 78
    raw_dir = run_dir / "sources" / "evidence" / "raw"
    files = args.file or []
    if not files and not (args.notes.strip() and load_state(run_dir).get("source_url")):
        raise ValueError("provide an evidence file or a source URL with manual retrieval notes")
    if len({source.name for source in files}) != len(files):
        raise ValueError("evidence filenames must be unique")
    if any(not source.is_file() or not source.stat().st_size for source in files):
        raise ValueError("evidence files must be nonempty regular files")
    raw_dir.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for source in files:
        target = raw_dir / source.name
        # A failed copy must never replace the bytes of earlier evidence.
        with tempfile.TemporaryDirectory(dir=raw_dir) as stage:
            staged = Path(stage) / source.name
            shutil.copyfile(source, staged)
            if not staged.stat().st_size:
                raise ValueError("empty evidence")
            os.replace(staged, target)
        copied.append(str(target.relative_to(ROOT)))
    update_queue(
        run_dir,
        retrieval_status="retrieved",
        retrieved_at=utc_now(),
        raw_evidence=copied,
        retrieval_notes=args.notes,
    )
    set_state(
        run_dir,
        "retrieved",
        "source evidence retrieved",
        ", ".join(copied) if copied else "manual retrieval recorded",
    )
    return 0


def mark_evaluated(args: argparse.Namespace) -> int:
    run_dir = args.run_dir.resolve()
    eval_path = completed_evaluation(run_dir)
    # Assessment may not rewrite the retrieval record. Readiness checks both.
    data = load_json(eval_path)
    if not isinstance(data, dict) or not isinstance(data.get("decision"), dict):
        raise ValueError("source evaluation requires a decision")
    set_state(run_dir, "evaluated", "completed source evaluation recorded", str(eval_path.relative_to(ROOT)))
    return 0


def mark_proposed(args: argparse.Namespace) -> int:
    run_dir = args.run_dir.resolve()
    path = proposal_file(run_dir)
    set_state(run_dir, "proposed", "skill proposal recorded", str(path.relative_to(ROOT)))
    return 0


def run_novelty(args: argparse.Namespace) -> int:
    run_dir = args.run_dir.resolve()
    path = proposal_file(run_dir)
    result_path = run_dir / "reports" / "novelty-result.json"
    digest = novelty_input_digest(path)
    cmd = [
        sys.executable,
        str(RESEARCHER / "scripts" / "novelty_check.py"),
        "--file",
        str(path),
        "--json",
    ]
    completed = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    if completed.returncode not in (0, 2) or not completed.stdout:
        raise ValueError(completed.stderr or "novelty check failed")
    result = json.loads(completed.stdout)
    if not isinstance(result, dict) or result.get("verdict") not in ("pass", "human_review", "likely_duplicate"):
        raise ValueError("novelty check returned no verdict")
    if digest != novelty_input_digest(path):
        raise ValueError("proposal changed during the novelty check")
    result["proposal_sha256"] = digest
    if args.human_review_rationale:
        result["human_review_rationale"] = args.human_review_rationale
    write_json(result_path, result)
    set_state(run_dir, "novelty_checked", "novelty result recorded", str(result_path.relative_to(ROOT)))
    return completed.returncode


def run_run_validator(run_dir: Path) -> int:
    report_json = run_dir / "reports" / "run-readiness.json"
    report_md = run_dir / "reports" / "run-readiness.md"
    data = RunValidator(run_dir).run()
    write_json(report_json, data)
    summary = data["summary"]
    atomic_write_text(report_md, (
        "# Run Readiness Report\n\n"
        f"Run validation {'passed' if data['ok'] else 'failed'}: "
        f"{summary['errors']} errors, {summary['warnings']} warnings.\n"
    ))
    if not data["ok"]:
        print(f"Run failed readiness checks. See {report_json}", file=sys.stderr)
        return 1
    if load_state(run_dir)["current_state"] != "pr_ready":
        set_state(run_dir, "validated", "run readiness validation passed", str(report_json.relative_to(ROOT)))
    return 0


def run_validator(run_dir: Path) -> int:
    report_json = run_dir / "reports" / "validation-report.json"
    report_md = run_dir / "reports" / "validation-report.md"
    cmd = [
        sys.executable,
        str(RESEARCHER / "scripts" / "validate_repo.py"),
        "--strict",
        "--root",
        str(ROOT),
        "--json",
    ]
    completed = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    if completed.stdout:
        report_json.write_text(completed.stdout, encoding="utf-8")
    else:
        report_json.write_text(
            json.dumps(
                {
                    "ok": False,
                    "summary": {"errors": 1, "warnings": 0, "skill_count": 0},
                    "findings": [
                        {
                            "severity": "error",
                            "path": "researcher/scripts/validate_repo.py",
                            "message": completed.stderr or "validator produced no output",
                        }
                    ],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    summary = "Validation command exited with code " + str(completed.returncode)
    if completed.stdout:
        try:
            data = json.loads(completed.stdout)
            summary = (
                f"Validation {'passed' if data.get('ok') else 'failed'}: "
                f"{data.get('summary', {}).get('errors', 0)} errors, "
                f"{data.get('summary', {}).get('warnings', 0)} warnings."
            )
        except json.JSONDecodeError:
            pass
    report_md.write_text(f"# Validation Report\n\n{summary}\n", encoding="utf-8")
    return completed.returncode


def write_pr_readiness(args: argparse.Namespace) -> int:
    run_dir = args.run_dir.resolve()
    if not all(value.strip() for value in (args.summary, args.test_plan, args.risks)):
        raise ValueError("summary, test plan and risks must be nonempty")
    if not run_readiness_ok(run_dir):
        raise ValueError("run readiness has changed, repeat validate-run before recording PR notes")
    path = run_dir / "reports" / "pr-readiness.md"
    text = f"""# PR Readiness Notes

## Summary

{args.summary}

## Test Plan

{args.test_plan}

## Risks

{args.risks}

Merge and push require explicit human approval.
"""
    atomic_write_text(path, text)
    set_state(run_dir, "pr_ready", "PR readiness notes recorded", str(path.relative_to(ROOT)))
    return 0


def close_run(args: argparse.Namespace) -> int:
    if args.status not in VALID_CLOSE_STATUS:
        raise ValueError(f"status must be one of {sorted(VALID_CLOSE_STATUS)}")
    run_dir = args.run_dir.resolve()
    if not args.reason.strip():
        raise ValueError("closure requires a reason")
    if args.status == "accepted" and (
        not args.reviewed_by.strip() or load_state(run_dir)["current_state"] != "pr_ready"
        or not run_readiness_ok(run_dir)
    ):
        raise ValueError("acceptance requires PR readiness and a recorded reviewer")
    closure = {
        "status": args.status,
        "reason": args.reason,
        "closed_at": utc_now(),
        "reviewed_by": args.reviewed_by,
    }
    path = run_dir / "reports" / "closure.json"
    write_json(path, closure)
    state = load_state(run_dir)
    state["current_state"] = "closed"
    state["close_status"] = args.status
    state["close_reason"] = args.reason
    state.setdefault("state_history", []).append(
        {
            "state": "closed",
            "timestamp": utc_now(),
            "reason": args.reason,
            "evidence": str(path.relative_to(ROOT)),
        }
    )
    write_state(run_dir, state)
    append_thread_decision(run_dir, f"closed as {args.status}", args.reason, str(path.relative_to(ROOT)), "stop run")
    return 0


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"JSONL file missing: {path}")
    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = parse_json_text(line)
            if not isinstance(record, dict):
                raise ValueError("expected a JSON object")
            records.append(record)
        except ValueError as exc:
            raise ValueError(f"{path}:{line_number} invalid JSONL: {exc}") from exc
    return records


def run_readiness_ok(run_dir: Path) -> bool:
    return load_state(run_dir)["current_state"] in {"validated", "pr_ready"} and RunValidator(run_dir).run()["ok"]


def _git(*args: str) -> bytes:
    result = subprocess.run(["git", "--literal-pathspecs", *args], cwd=ROOT, capture_output=True)
    if result.returncode:
        raise ValueError(f"git {args[0]} failed while checking promotion provenance")
    return result.stdout


def _committed_file(commit: str, relative: str) -> bytes:
    from schema_contract import validate_tree_path

    validate_tree_path(relative)
    path = ROOT / relative
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"missing or linked source: {relative}")
    tree = _git("ls-tree", "-z", "--full-tree", commit, "--", relative)
    attributes, _, name = tree.partition(b"\t")
    if name != relative.encode() + b"\0" or not attributes.startswith((b"100644 blob ", b"100755 blob ")):
        raise ValueError(f"expected a regular file committed at HEAD: {relative}")
    data = _git("cat-file", "blob", f"{commit}:{relative}")
    if path.read_bytes() != data:
        raise ValueError(f"source differs from committed bytes: {relative}")
    return data


def _append_batch(updates: dict[Path, list[dict[str, Any]]]) -> None:
    # The CLI holds the research-run lock across validation and publication.
    # Preserve historical bytes, including JSON formatting and line endings.
    originals = {}
    replacements = {}
    for path, rows in updates.items():
        if not rows:
            continue
        if path.resolve() != path:
            raise ValueError(f"refusing to replace a linked file: {path}")
        original = path.read_bytes().decode("utf-8")
        originals[path] = original
        separator = "\n" if original and not original.endswith("\n") else ""
        additions = "".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n" for row in rows)
        replacements[path] = original + separator + additions
    try:
        for path, text in replacements.items():
            atomic_write_text(path, text)
    except OSError:
        # Each rename is atomic. Roll back a partial batch on a reported I/O
        # failure, including a failure flushing the directory after rename.
        for path, old in originals.items():
            if path.read_bytes() != old.encode("utf-8"):
                atomic_write_text(path, old)
        raise


def promote_mechanisms(args: argparse.Namespace) -> int:
    reviewer = args.reviewed_by.strip()
    if not reviewer:
        raise ValueError("--reviewed-by is required for mechanism promotion")
    run_dir = args.run_dir.resolve()
    proposal_path = run_dir / "proposals" / "mechanism-proposal.jsonl"
    proposals = load_jsonl(proposal_path)
    if not proposals:
        raise ValueError("mechanism proposal file is empty")
    if any(p.get("status_recommendation") not in ("accepted", "rejected") for p in proposals):
        raise ValueError("only reviewed accepted or rejected decisions can be recorded, keep candidates local")

    registry_path = RESEARCHER / "mechanisms" / "registry.jsonl"
    accepted_ledger = RESEARCHER / "mechanisms" / "ledgers" / "accepted.jsonl"
    rejected_ledger = RESEARCHER / "mechanisms" / "ledgers" / "rejected.jsonl"
    known_ids = {row["mechanism_id"] for row in load_jsonl(registry_path)}
    known_events = {
        row.get("event_id") for ledger in (accepted_ledger, rejected_ledger) for row in load_jsonl(ledger)
    }
    updates = {registry_path: [], accepted_ledger: [], rejected_ledger: []}
    if any(p["status_recommendation"] == "accepted" for p in proposals):
        if not run_readiness_ok(run_dir):
            raise ValueError("run readiness must pass before promoting an accepted mechanism")
        # Keep schema dependencies out of the scheduler's retrieval path.
        from schema_contract import SchemaRegistry

        schemas = SchemaRegistry.load()
        schemas.resolve_for_write("LegacyMechanism", "1.0.0")
        claims = {row["claim_id"] for row in load_jsonl(RESEARCHER / "claims" / "index.jsonl")}
        commit = _git("rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
        targets = [
            line.removeprefix("- Target path:").strip().strip("`")
            for line in proposal_file(run_dir).read_text(encoding="utf-8").splitlines()
            if line.startswith("- Target path:")
        ]
        if len(targets) != 1:
            raise ValueError("expected a single skill target in the reviewed proposal")
        target = targets[0]

    for proposal in proposals:
        status = proposal["status_recommendation"]
        mechanism_id = proposal.get("mechanism_id")
        if (not isinstance(mechanism_id, str) or mechanism_id == "kebab-case-id"
                or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", mechanism_id)):
            raise ValueError("invalid mechanism_id")
        if mechanism_id in known_ids:
            raise ValueError(f"duplicate mechanism: {mechanism_id}")
        known_ids.add(mechanism_id)
        rationale = proposal.get("review_rationale")
        if not isinstance(rationale, str) or not rationale.strip():
            raise ValueError(f"{mechanism_id} requires a review rationale")
        accepted = status == "accepted"
        event_id = ("promote-" if accepted else "reject-") + mechanism_id
        if event_id in known_events:
            raise ValueError(f"duplicate ledger event: {event_id}")
        event = {
            "event_id": event_id,
            "event_type": "promotion" if accepted else "rejection",
            "mechanism_id": mechanism_id,
            "status": status,
            "reviewed_by": reviewer,
            "rationale": rationale.strip(),
            "recorded_at": utc_now(),
        }
        if not accepted:
            updates[rejected_ledger].append(event)
            continue

        owner = proposal.get("owning_skill")
        entry = {
            "mechanism_id": mechanism_id,
            "owning_skill": owner,
            "status": status,
            "activation_scenario": proposal.get("activation_scenario"),
            "behavior_change": proposal.get("behavior_change"),
            "evidence": proposal.get("evidence_claim_ids"),
            "failure_modes": proposal.get("failure_modes"),
        }
        schemas.validate(entry, kind="LegacyMechanism", version="1.0.0")
        fields = [entry["activation_scenario"], entry["behavior_change"], *entry["evidence"], *entry["failure_modes"]]
        if not all(field.strip() for field in fields):
            raise ValueError(f"{mechanism_id} has blank mechanism fields")
        source = f"skills/{owner}/SKILL.md"
        if not target.startswith(f"skills/{owner}/"):
            raise ValueError(f"reviewed target does not belong to {owner}")
        metadata, issues = parse_frontmatter(_committed_file(commit, source).decode("utf-8"))
        if issues or metadata.get("name") != owner:
            raise ValueError(f"committed skill metadata does not identify {owner}")
        if target != source:
            _committed_file(commit, target)
        for evidence in entry["evidence"]:
            if evidence in claims:
                continue
            if evidence.startswith(("http://", "https://")):
                if not urlsplit(evidence).hostname:
                    raise ValueError("evidence URL requires a host")
            else:
                _committed_file(commit, evidence)
        event.update(source_commit=commit, source_path=target)
        updates[registry_path].append(entry)
        updates[accepted_ledger].append(event)

    _append_batch(updates)
    promoted, rejected = len(updates[accepted_ledger]), len(updates[rejected_ledger])
    reason = f"mechanism promotion complete: {promoted} promoted, {rejected} rejected"
    if not promoted:
        return close_run(argparse.Namespace(
            run_dir=run_dir, status="rejected", reason=reason, reviewed_by=args.reviewed_by,
        ))
    next_step = "Map the accepted IDs in researcher/corpus/index.json, then regenerate schemas and inventory."
    append_thread_decision(run_dir, "mechanisms reviewed", reason, str(proposal_path.relative_to(ROOT)), next_step)
    print(next_step)
    return 0


def create_run(args: argparse.Namespace) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    run_dir = RESEARCHER / "runs" / f"{timestamp}-{slugify(args.title)}"
    for child in [
        run_dir / "sources" / "evaluations",
        run_dir / "proposals",
        run_dir / "reports",
        run_dir / "logs",
        run_dir / "sources" / "evidence" / "raw",
    ]:
        child.mkdir(parents=True, exist_ok=False)

    source_record = {
        "id": "S001",
        "url": args.url,
        "title": args.title,
        "author_or_org": args.author_or_org,
        "source_type": args.source_type,
        "retrieval_status": "partial" if args.url else "failed",
        "candidate_reason": args.reason,
        "created_at": utc_now(),
    }
    write_jsonl(run_dir / "sources" / "queue.jsonl", [source_record])
    create_thread(run_dir, args.title, args.url)
    create_source_evaluation(run_dir, args.title, args.url, args.author_or_org, args.source_type)
    create_skill_proposal(run_dir, args.title, args.url)
    write_state(run_dir, initial_state(run_dir, args.title, args.url))
    run_validator(run_dir)
    return run_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Create durable research-to-skill run artifacts")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="initialize a research run")
    init.add_argument("--title", required=True, help="candidate source or run title")
    init.add_argument("--url", default="", help="candidate source URL")
    init.add_argument("--author-or-org", default="", help="source author or organization")
    init.add_argument(
        "--source-type",
        default="other",
        choices=["paper", "engineering_blog", "documentation", "benchmark", "code", "talk", "other"],
    )
    init.add_argument("--reason", default="", help="why this source/run matters")

    validate = sub.add_parser("validate", help="run deterministic repo validation")
    validate.add_argument("--run-dir", type=Path, help="optional run directory to store report")

    retrieve = sub.add_parser("retrieve", help="record retrieved source evidence for a run")
    retrieve.add_argument("--run-dir", type=Path, required=True)
    retrieve.add_argument("--file", type=Path, action="append", help="raw evidence file to copy into the run")
    retrieve.add_argument("--notes", default="", help="retrieval notes")
    retrieve.add_argument("--if-initialized", action="store_true", help="skip a stale daemon fetch")

    evaluate = sub.add_parser("evaluate", help="mark a run as source-evaluated")
    evaluate.add_argument("--run-dir", type=Path, required=True)

    propose = sub.add_parser("propose", help="mark a run as having a proposal")
    propose.add_argument("--run-dir", type=Path, required=True)

    novelty = sub.add_parser("novelty", help="run novelty check and persist result")
    novelty.add_argument("--run-dir", type=Path, required=True)
    novelty.add_argument("--human-review-rationale", default="")

    validate_run = sub.add_parser("validate-run", help="validate run publish readiness")
    validate_run.add_argument("--run-dir", type=Path, required=True)

    pr_ready = sub.add_parser("pr-ready", help="write PR readiness notes")
    pr_ready.add_argument("--run-dir", type=Path, required=True)
    pr_ready.add_argument("--summary", required=True)
    pr_ready.add_argument("--test-plan", required=True)
    pr_ready.add_argument("--risks", required=True)

    close = sub.add_parser("close", help="close a run with rationale")
    close.add_argument("--run-dir", type=Path, required=True)
    close.add_argument("--status", required=True, choices=sorted(VALID_CLOSE_STATUS))
    close.add_argument("--reason", required=True)
    close.add_argument("--reviewed-by", default="")

    promote = sub.add_parser("promote-mechanisms", help="promote reviewed mechanism proposals")
    promote.add_argument("--run-dir", type=Path, required=True)
    promote.add_argument("--reviewed-by", required=True)

    args = parser.parse_args()
    if args.command == "init":
        run_dir = create_run(args)
        print(run_dir.relative_to(ROOT))
        return 0
    if args.command == "validate":
        if args.run_dir:
            (args.run_dir / "reports").mkdir(parents=True, exist_ok=True)
            return run_validator(args.run_dir)
        cmd = [sys.executable, str(RESEARCHER / "scripts" / "validate_repo.py"), "--strict"]
        return subprocess.run(cmd, cwd=ROOT, check=False).returncode
    run_dir = args.run_dir.resolve()
    if run_dir.parent != RESEARCHER / "runs":
        parser.error("select a research run under researcher/runs")
    # Serialize the prerequisite check together with mutations. Each action
    # checks fresh state after taking the lock, including after a daemon fetch.
    try:
        with queue_lock("research-run"):
            current = load_state(run_dir)["current_state"]
            required = PREREQUISITE[args.command]
            if current not in STAGES or STAGES.index(current) < STAGES.index(required):
                parser.error(f"cannot {args.command} from {current} (requires {required} or later open stage)")
            if args.command == "validate-run":
                return run_run_validator(run_dir)
            return {
                "retrieve": retrieve_source, "evaluate": mark_evaluated,
                "propose": mark_proposed, "novelty": run_novelty,
                "pr-ready": write_pr_readiness, "close": close_run,
                "promote-mechanisms": promote_mechanisms,
            }[args.command](args)
    except (KeyError, ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
