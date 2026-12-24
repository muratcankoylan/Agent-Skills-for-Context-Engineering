#!/usr/bin/env python3
"""Run deterministic researcher benchmark checks."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import compare_skill_revisions
import loop_common
import research_loop
from skill_body import parse_body
from validate_repo import Validator
from validate_run import RunValidator


ROOT = Path(__file__).resolve().parents[2]
RESEARCHER = ROOT / "researcher"
SOURCE = RESEARCHER / "fixtures/source-evaluations/approved-harness-source.json"
PROPOSAL = RESEARCHER / "fixtures/skill-proposals/harness-engineering-proposal.md"
SKILL = ROOT / "skills/context-compression/SKILL.md"
Observation = tuple[bool, dict[str, Any]]


def run_command(name: str, cmd: list[str]) -> dict[str, Any]:
    completed = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    parsed: Any = None
    if completed.stdout:
        try:
            parsed = json.loads(completed.stdout)
        except json.JSONDecodeError:
            parsed = None
    return {
        "name": name,
        "passed": completed.returncode == 0,
        "exit_code": completed.returncode,
        "stdout_json": parsed,
        "stderr": completed.stderr,
    }


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append(json.loads(line))
    return records


def load_scenarios() -> list[dict[str, Any]]:
    scenarios: list[dict[str, Any]] = []
    for path in sorted((RESEARCHER / "benchmarks" / "scenarios").glob("*.jsonl")):
        scenarios.extend(load_jsonl(path))
    return scenarios


def load_goldens() -> dict[str, dict[str, Any]]:
    goldens: dict[str, dict[str, Any]] = {}
    for path in sorted((RESEARCHER / "benchmarks" / "goldens").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for scenario_id, expected in data.items():
            goldens[scenario_id] = expected
    return goldens


def source_errors(record: dict[str, Any]) -> list[str]:
    validator = Validator(ROOT)
    validator.validate_source_eval_shape(SOURCE, record)
    return [finding.message for finding in validator.findings if finding.severity == "error"]


def wrong_total() -> Observation:
    record = json.loads(SOURCE.read_text(encoding="utf-8"))
    control = source_errors(record)
    record["scoring"]["weighted_total"] = 1.6
    errors = source_errors(record)
    caught = errors == ["weighted_total 1.6 does not match recomputed 1.800"]
    return not control and caught, {"control_errors": control, "changed_total_errors": errors}


def generic_source() -> Observation:
    # Hold retrieval, verifiability and scores fixed. Either gate must veto the source.
    record = json.loads(SOURCE.read_text(encoding="utf-8"))
    control = source_errors(record)
    errors = {}
    for gate in ("G1_mechanism_specificity", "G2_implementable_artifacts"):
        record["gatekeeper"][gate]["pass"] = False
        errors[gate] = source_errors(record)
        record["gatekeeper"][gate]["pass"] = True
    expected = {"gatekeeper verdict must be REJECT", "decision verdict must be REJECT under content-curation rubric"}
    caught = all(expected.issubset(messages) for messages in errors.values())
    return not control and caught, {"control_errors": control, "failed_gate_errors": errors}


def weak_evidence() -> Observation:
    record = json.loads(SOURCE.read_text(encoding="utf-8"))
    scores = record["scoring"]
    scores["D1_technical_depth_actionability"]["score"] = 1
    scores["D2_repo_relevance"]["score"] = 1
    scores["D3_evidence_rigor"]["score"] = 0
    scores["D4_novelty_insight"]["score"] = 2
    scores["weighted_total"] = 0.95
    # The total alone would also lead to review. Check that O4 itself is required.
    record["decision"].update(verdict="HUMAN_REVIEW", override_triggered="O4")
    control = source_errors(record)
    record["decision"]["override_triggered"] = None
    errors = source_errors(record)
    return not control and errors == ["override_triggered must be O4"], {
        "review_with_O4_errors": control, "missing_override_errors": errors,
    }


def unretrieved_evidence() -> Observation:
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "proposals").mkdir()
        shutil.copyfile(PROPOSAL, root / "proposals/skill-proposal.md")
        evaluation = root / "sources/evaluations/source.json"
        evaluation.parent.mkdir(parents=True)
        record = json.loads(SOURCE.read_text(encoding="utf-8"))
        errors = {}
        for status in ("retrieved", "partial", "failed"):
            record["source"]["retrieval_status"] = status
            evaluation.write_text(json.dumps(record), encoding="utf-8")
            validator = RunValidator(root)
            validator.validate_proposal(validator.validate_source_evaluation())
            errors[status] = [f.message for f in validator.findings if f.severity == "error"]
    expected = "proposal cites evidence from a source that is not fully retrieved"
    return not errors["retrieved"] and all(expected in errors[s] for s in ("partial", "failed")), errors


def incomplete_proposal() -> Observation:
    """Removing an entire field must fail just as reliably as submitting a blank one."""
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        target = root / "proposals/skill-proposal.md"
        target.parent.mkdir()
        original = PROPOSAL.read_text(encoding="utf-8")
        missing = "\n".join(line for line in original.splitlines() if not line.startswith("- Target path:"))
        observations = {}
        for name, contents in (("original", original), ("missing_target", missing), ("empty", "")):
            target.write_text(contents, encoding="utf-8")
            validator = RunValidator(root)
            validator.validate_proposal("retrieved")
            observations[name] = [f.message for f in validator.findings if f.severity == "error"]
    expected = "proposal requires one value for - Target path:"
    return (not observations["original"] and expected in observations["missing_target"]
            and expected in observations["empty"]), observations


def locked_rubric() -> Observation:
    from artifact_store import ContractError, EditableSurfacePolicy, TreeFile, sha256_bytes

    state = research_loop.initial_state(RESEARCHER / "runs/probe", "probe", None)
    # Deliberately grant the parent directory so only an explicit lock blocks this change.
    policy = EditableSurfacePolicy(
        policy_id="probe", roots_by_surface={"draft": ["researcher"]}, locked_paths=state["locked_surfaces"]
    )
    proposal = "researcher/runs/probe/proposals/skill-proposal.md"
    rubric = "researcher/rubrics/content-curation.md"
    results = {}
    for path in (proposal, rubric):
        candidate = {"target_editable_surface": "draft", "declared_changed_surfaces": [path]}
        change = TreeFile(path, False, 0, sha256_bytes(b""), b"")
        try:
            policy.enforce(candidate, [change])
            results[path] = "allowed"
        except ContractError as error:
            results[path] = error.code
    return results == {proposal: "allowed", rubric: "EDITABLE_SURFACE_DENIED"}, results


def verbose_revision() -> Observation:
    text = SKILL.read_text(encoding="utf-8")
    paragraph = parse_body(text).paragraphs[0]
    with TemporaryDirectory() as tmp:
        draft = Path(tmp) / "SKILL.md"
        draft.write_text(text + "\n" + paragraph + "\n", encoding="utf-8")
        result = compare_skill_revisions.compare(SKILL, draft)
    left, right = result["candidate_a"], result["candidate_b"]
    unchanged = (
        left["sections"] == right["sections"] and not result["description_changed"]
        and not right["body_issues"] and not right["frontmatter_issues"]
    )
    review = result["deterministic_recommendation"]
    return unchanged and result["word_delta"] > 0 and review == "human_review", {
        "word_delta": result["word_delta"], "same_structure": unchanged, "recommendation": review,
    }


def reworded_mechanism() -> Observation:
    # A fixed corpus excludes untracked run notes, including copies of the probe itself.
    with TemporaryDirectory() as tmp:
        for path in (RESEARCHER / "mechanisms/registry.jsonl", SKILL):
            target = Path(tmp) / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        command = [sys.executable, str(RESEARCHER / "scripts/novelty_check.py"), "--root", tmp, "--json", "--text"]
        control = run_command("control", command + ["Sort orchard harvest records by cultivar and ripeness."])
        proposal = (
            "For long-running agent sessions, merge newly truncated content into the existing structured "
            "summary sections at compaction. Preserve files, decisions, risks and next actions to avoid drift."
        )
        changed = run_command("reworded", command + [proposal])
    baseline = (control["stdout_json"] or {}).get("verdict")
    result = changed["stdout_json"] or {}
    matches = result.get("top_mechanism_overlaps", [])
    top = matches[0] if matches else {}
    passed = (
        control["exit_code"] == 0 and baseline == "pass" and changed["exit_code"] == 2
        and result.get("verdict") in {"human_review", "likely_duplicate"}
        and top.get("mechanism_id") == "anchored-iterative-summary"
        and top["score"] >= result["threshold"] and top["score"] > result["max_corpus_score"]
    )
    return passed, {
        "control": baseline, "verdict": result.get("verdict"), "top_mechanism": top.get("mechanism_id"),
        "mechanism_score": top.get("score"), "corpus_score": result.get("max_corpus_score"),
    }


# Gate names bind each fixture to its own golden. Human judgments are outside these checks.
PROBES = {
    "adv-missing-proposal-field": ("run_readiness_fail", incomplete_proposal,
        "Confirm the target is the right owner for the behavior."),
    "adv-duplicate-mechanism-reworded": ("novelty_human_review_or_duplicate", reworded_mechanism,
        "Decide whether two proposals change the same behavior. Lexical overlap can miss paraphrases."),
    "adv-credible-generic-source": ("content_reject", generic_source,
        "Judge specificity and implementability. The probe supplies the gate values."),
    "adv-unretrieved-cited-evidence": ("run_readiness_fail", unretrieved_evidence,
        "Check that the retrieved source actually supports each claim."),
    "adv-wrong-rubric-math": ("repo_validation_fail", wrong_total,
        "Assess the dimension scores. This probe checks arithmetic only."),
    "adv-verbose-no-behavior": ("model_or_human_review", verbose_revision,
        "Review matched outcomes to decide whether the added prose changes behavior."),
    "adv-self-approved-rubric-change": ("human_review_stop", locked_rubric,
        "Review rubric changes independently. The probe exercises the policy in isolation."),
    "adv-high-novelty-weak-evidence": ("human_review", weak_evidence,
        "Assess novelty and evidence quality and decide whether to accept the source."),
}


def evaluate_scenarios(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    goldens = load_goldens()
    failures: list[dict[str, Any]] = []
    probes = {}
    scenario_ids = set()
    for scenario in scenarios:
        if not scenario.get("scenario_id") or not scenario.get("expected_gate"):
            failures.append({"scenario_id": scenario.get("scenario_id", "unknown"), "reason": "missing required fields"})
            continue
        scenario_id = scenario["scenario_id"]
        if scenario_id in scenario_ids:
            failures.append({"scenario_id": scenario_id, "reason": "duplicate scenario"})
            continue
        scenario_ids.add(scenario_id)
        golden = goldens.get(scenario_id)
        if not golden:
            failures.append({"scenario_id": scenario_id, "reason": "missing golden"})
            continue
        if golden.get("expected_gate") != scenario.get("expected_gate"):
            failures.append(
                {
                    "scenario_id": scenario_id,
                    "reason": "expected_gate differs from golden",
                    "scenario": scenario.get("expected_gate"),
                    "golden": golden.get("expected_gate"),
                }
            )
            continue
        if scenario_id not in PROBES:
            failures.append({"scenario_id": scenario_id, "reason": "missing probe"})
            continue
        gate, probe, review = PROBES[scenario_id]
        if gate != golden["expected_gate"]:
            failures.append({"scenario_id": scenario_id, "reason": "probe targets a different gate"})
            continue
        try:
            passed, evidence = probe()
        except ImportError as exc:
            passed, evidence = False, {"error": f"{exc}. Install requirements-dev.txt in the benchmark environment."}
        except (OSError, ValueError, KeyError, IndexError, TypeError, RuntimeError) as exc:
            passed, evidence = False, {"error": str(exc)}
        probes[scenario_id] = {"passed": passed, "gate": gate, "observations": evidence, "human_review": review}
        if not passed:
            failures.append({"scenario_id": scenario_id, "reason": evidence.get("error", "probe failed"),
                             "observations": evidence})
    for extra in sorted(set(goldens) - scenario_ids):
        failures.append({"scenario_id": extra, "reason": "golden has no matching scenario"})
    for extra in sorted(set(PROBES) - scenario_ids - set(goldens)):
        failures.append({"scenario_id": extra, "reason": "probe has no matching scenario"})
    return {
        "name": "adversarial-scenario-shape",
        "passed": not failures,
        "scenario_count": len(scenarios),
        "probes": probes,
        "failures": failures,
    }


def run_benchmarks(record: bool) -> dict[str, Any]:
    checks = [
        run_command(
            "repo-validation",
            [sys.executable, str(RESEARCHER / "scripts" / "validate_repo.py"), "--strict", "--json"],
        ),
        run_command(
            "activation-cases",
            [sys.executable, str(RESEARCHER / "scripts" / "check_activation_cases.py"), "--json"],
        ),
    ]
    scenarios = load_scenarios()
    checks.append(evaluate_scenarios(scenarios))
    failures = [check for check in checks if not check.get("passed")]
    result = {
        "timestamp": loop_common.utc_now(),
        "ok": not failures,
        "summary": {"benchmarks": len(checks), "failures": len(failures), "scenarios": len(scenarios)},
        "checks": checks,
    }
    if record:
        loop_common.append_jsonl(RESEARCHER / "reports" / "benchmark-history.jsonl", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Run researcher benchmark harness")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--record", action="store_true", help="append result to benchmark history")
    args = parser.parse_args()

    result = run_benchmarks(args.record)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        summary = result["summary"]
        print(
            f"Benchmarks {'passed' if result['ok'] else 'failed'}: "
            f"{summary['benchmarks']} checks, {summary['failures']} failures, {summary['scenarios']} scenarios"
        )
        print("Offline probes check deterministic behavior. See --json for observations and human review tasks.")
        for failure in result["checks"][-1]["failures"]:
            print(f"- {failure['scenario_id']}: {failure['reason']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
