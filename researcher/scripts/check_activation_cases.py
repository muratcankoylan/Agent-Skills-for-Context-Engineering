#!/usr/bin/env python3
"""Validate discovery inputs. Only score routing when given independent predictions."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from skill_frontmatter import parse_frontmatter

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CASES = ROOT / "researcher/fixtures/activation-cases.jsonl"


def catalog(root: Path) -> dict[str, str]:
    descriptions = {}
    for path in sorted((root / "skills").glob("*/SKILL.md")):
        data, issues = parse_frontmatter(path.read_text(encoding="utf-8"))
        if issues or data.get("name") != path.parent.name:
            raise ValueError(f"{path}: {issues or 'name differs from directory'}")
        descriptions[path.parent.name] = data["description"].strip()
    return descriptions


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{n}: expected a JSON object")
        cases.append(row)
    return cases


def validate_cases(skills: dict[str, str], cases: list[dict[str, Any]], *, open_set: bool = False) -> list[str]:
    """An ambiguous label or missing owner invalidates the comparison itself."""
    errors = []
    if not cases or not skills:
        errors.append("both a catalog and cases are required")
    duplicates = Counter(" ".join(s.casefold().split()) for s in skills.values())
    for name, description in skills.items():
        if duplicates[" ".join(description.casefold().split())] > 1:
            errors.append(f"{name}: duplicate description")
    seen_ids, seen_prompts, owners = set(), {}, set()
    for n, case in enumerate(cases, 1):
        identifier = case.get("case_id", case.get("prompt_id"))
        if not isinstance(identifier, str) or not identifier.strip() or identifier in seen_ids:
            errors.append(f"row {n}: missing or duplicate ID")
            continue
        seen_ids.add(identifier)
        prompt, reason = case.get("prompt"), case.get("reason")
        if not isinstance(prompt, str) or not prompt.strip() or not isinstance(reason, str) or not reason.strip():
            errors.append(f"{identifier}: need a prompt and reason")
            continue
        key = " ".join(prompt.split())
        if key in seen_prompts:
            errors.append(f"{identifier}: repeats request {seen_prompts[key]}")
        seen_prompts[key] = identifier
        owner = case.get("expected_primary_skill")
        if open_set and owner is None and "expected_primary_skill" in case:
            if case.get("acceptable_secondary_skills") != []:
                errors.append(f"{identifier}: no-skill control cannot have acceptable skills")
        elif not isinstance(owner, str) or owner not in skills:
            errors.append(f"{identifier}: unknown primary skill")
            continue
        owners.add(owner)
        assigned = {owner}
        for field in ("acceptable_secondary_skills", "rejected_skills"):
            labels = case.get(field)
            if not isinstance(labels, list) or any(not isinstance(s, str) or s not in skills for s in labels):
                errors.append(f"{identifier}: {field} must list known skills")
                continue
            if len(set(labels)) != len(labels) or assigned.intersection(labels):
                errors.append(f"{identifier}: duplicate or conflicting labels in {field}")
            assigned.update(labels)
    if open_set and (None not in owners or len(owners) < 2):
        errors.append("open-set evaluation needs both specialist and no-skill cases")
    if not open_set:
        for name in sorted(set(skills) - owners):
            errors.append(f"{name}: no primary case")
    return errors


def packet(skills: dict[str, str], cases: list[dict[str, Any]], seed: int, *, open_set: bool = False) -> dict:
    """Do not expose fixture IDs. Some contain the name of the expected answer."""
    rng = random.Random(seed)
    names = sorted(skills)
    rng.shuffle(names)
    tasks = [row["prompt"] for row in cases]
    rng.shuffle(tasks)
    inputs = {"catalog": [[name, skills[name]] for name in names], "tasks": tasks}
    if open_set:
        inputs["allow_no_skill"] = True
    digest = hashlib.sha256(json.dumps(inputs, ensure_ascii=False).encode()).hexdigest()
    return {"packet_id": digest, **inputs}


def grade(inputs: dict, cases: list[dict], answers: dict) -> list[dict]:
    if not isinstance(answers, dict) or answers.get("packet_id") != inputs["packet_id"]:
        raise ValueError("predictions do not match the catalog, requests and order")
    predictions = answers.get("predictions")
    if not isinstance(predictions, list) or len(predictions) != len(cases):
        raise ValueError("expected one prediction per request")
    by_prompt = {row["prompt"]: row for row in cases}
    names = {name for name, _ in inputs["catalog"]}
    results = []
    for question, choice in zip(inputs["tasks"], predictions, strict=True):
        abstain = choice is None and inputs.get("allow_no_skill") is True
        if not abstain and (not isinstance(choice, str) or choice not in names):
            raise ValueError(f"unknown prediction {choice!r}")
        case = by_prompt[question]
        owner = case["expected_primary_skill"]
        if choice == owner:
            outcome = "abstained" if abstain else "primary"
        elif owner is None:
            outcome = "false_activation"
        elif abstain:
            outcome = "missed"
        else:
            outcome = "secondary" if choice in case["acceptable_secondary_skills"] else "wrong_owner"
        results.append({"id": case.get("case_id", case.get("prompt_id")), "expected": owner, "outcome": outcome,
                        "predicted": choice, "correct": choice == owner,
                        "rejected": choice in case["rejected_skills"]})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--open-set", action="store_true",
                        help="test a mixed subset with JSON null for requests needing no skill")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--packet", action="store_true", help="print shuffled, unlabeled requests and metadata")
    mode.add_argument("--answers", type=Path, help="grade a packet_id and ordered predictions array")
    args = parser.parse_args()
    try:
        skills, cases = catalog(args.root), load_cases(args.cases)
        errors = validate_cases(skills, cases, open_set=args.open_set)
        report = {"inputs_valid": not errors, "errors": errors, "cases": len(cases), "skills": len(skills)}
        if not errors and (args.packet or args.answers):
            inputs = packet(skills, cases, args.seed, open_set=args.open_set)
            if args.packet:
                print(json.dumps(inputs, ensure_ascii=False))
                return 0
            results = grade(inputs, cases, json.loads(args.answers.read_text(encoding="utf-8")))
            report.update(results=results, outcomes=Counter(row["outcome"] for row in results),
                          exact_match=all(row["correct"] for row in results),
                          correct=sum(row["correct"] for row in results),
                          rejected=sum(row["rejected"] for row in results))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2))
    elif errors:
        print("\n".join(errors))
    elif args.answers:
        print(f"Top-1 matches {report['correct']}/{len(cases)}, rejected choices {report['rejected']}")
        if args.open_set:
            print(json.dumps(report["outcomes"], sort_keys=True))
    else:
        print(f"Validated {len(cases)} labeled cases across {len(skills)} skills. No predictions scored.")
    return int(bool(errors) or report.get("exact_match") is False)


if __name__ == "__main__":
    raise SystemExit(main())
