#!/usr/bin/env python3
"""Render a Stage 2 report from a complete, sweep-tagged router results directory.

Use --results DIR --fixture prompts.jsonl --output report.md, optionally with
--baseline DIR and --baseline-label TEXT. Raw artifacts stay local.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


Row = dict[str, Any]
STATUSES = ("finished", "format_failure", "model_unavailable", "error", "cancelled")


def parse_object(text: str) -> Row:
    def unique_keys(pairs: list[tuple[str, Any]]) -> Row:
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON key")
        return result

    value = json.loads(text, object_pairs_hook=unique_keys)
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    return value


def load_fixture(path: Path) -> tuple[dict[str, str], str]:
    data = path.read_bytes()
    targets: dict[str, str] = {}
    for number, line in enumerate(data.decode("utf-8").split("\n"), 1):
        if not line.strip():
            continue
        row = parse_object(line)
        if not all(isinstance(row.get(k), str) and row[k].strip()
                   for k in ("prompt_id", "prompt", "expected_primary_skill")):
            raise ValueError(f"{path}:{number} invalid router prompt")
        if row["prompt_id"] in targets:
            raise ValueError(f"{path}:{number} duplicate prompt ID")
        targets[row["prompt_id"]] = row["expected_primary_skill"]
    if not targets:
        raise ValueError("empty router fixture")
    return targets, hashlib.sha256(data).hexdigest()[:16]


def validate_record(row: Row, expected: str) -> None:
    if row.get("status") not in STATUSES:
        raise ValueError("unsupported run status")
    if type(row.get("duration_ms")) is not int or row["duration_ms"] < 0:
        raise ValueError("invalid duration")
    if row["status"] != "finished":
        if any(key in row for key in ("predicted_primary", "predicted_top3", "top1_correct", "top3_correct")):
            raise ValueError("unfinished run carries a grade")
        return
    # The runner checks skill membership against the catalog it used. Verify
    # that its recorded grades agree with the captured ranking and this fixture.
    ranking = parse_object(row["raw_text"]).get("ranking")
    if (not isinstance(ranking, list) or not ranking
            or not all(isinstance(name, str) and name.strip() for name in ranking)
            or len(set(ranking)) != len(ranking)
            or row.get("predicted_primary") != ranking[0]
            or row.get("predicted_top3") != ranking[:3]
            or row.get("top1_correct") is not (ranking[0] == expected)
            or row.get("top3_correct") is not (expected in ranking[:3])):
        raise ValueError("inconsistent ranking or grade")


def load_sweep(directory: Path, targets: dict[str, str], fixture_sha: str) -> tuple[Row, list[Row]]:
    meta = parse_object((directory / "summary.json").read_text(encoding="utf-8"))
    if meta.get("fixture_sha") != fixture_sha or meta.get("prompts") != len(targets):
        raise ValueError(f"{directory} fixture mismatch")
    models = meta.get("models")
    if (not isinstance(models, list) or not models
            or not all(isinstance(name, str) and name.strip() for name in models)
            or len(set(models)) != len(models)
            or type(meta.get("seed")) is not int
            or any(type(meta.get(k)) is not int or meta[k] <= 0 for k in ("reps", "skills"))
            or not isinstance(meta.get("sweep_sha"), str) or not meta["sweep_sha"].strip()):
        raise ValueError(f"{directory} requires current router sweep metadata")

    seen: set[tuple[str, str, int]] = set()
    records: list[Row] = []
    for path in sorted(directory.glob("*.json")):
        if path.name == "summary.json":
            continue
        try:
            row = parse_object(path.read_text(encoding="utf-8"))
            if row.get("sweep_sha") != meta["sweep_sha"]:
                raise ValueError("sweep mismatch")
            prompt, model, rep = key = (row["prompt_id"], row["model_id"], row["rep"])
            if prompt not in targets or model not in models or type(rep) is not int or not 0 <= rep < meta["reps"]:
                raise ValueError("off-plan run")
            if key in seen:
                raise ValueError("duplicate run key")
            # Mirrors buildRunPlan and hash32 in sdk-runner/src/common.ts.
            digest = hashlib.sha256(f"{prompt}|{model}|{rep}|{meta['seed']}".encode()).digest()
            if type(row.get("shuffle_seed")) is not int or row["shuffle_seed"] != int.from_bytes(digest[:4], "big"):
                raise ValueError("shuffle seed mismatch")
            if path.name != f"{prompt}-{model}-{rep}.json":
                raise ValueError("run filename mismatch")
            validate_record(row, targets[prompt])
            seen.add(key)
            records.append(row)
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"{path} invalid result ({exc})") from exc

    planned = len(targets) * len(models) * meta["reps"]
    if len(records) != planned:
        raise ValueError(f"{directory} incomplete sweep ({len(records)}/{planned} records)")
    return meta, records


def bootstrap_ci(values: list[float], iterations: int = 2000) -> tuple[float, float] | None:
    """Sample prompt means together with all their reps. Complete sweeps are balanced."""
    if len(values) < 2:
        return None
    rng = random.Random(0)
    n = len(values)
    draws = sorted(sum(rng.choices(values, k=n)) / n for _ in range(iterations))
    return draws[int(iterations * 0.025)], draws[int(iterations * 0.975)]


def summarize_per_model(records: list[Row]) -> dict[str, Row]:
    by_model: dict[str, list[Row]] = defaultdict(list)
    for row in records:
        by_model[row["model_id"]].append(row)

    summary = {}
    for model, rows in sorted(by_model.items()):
        statuses = Counter(r["status"] for r in rows)
        finished = statuses["finished"]
        stats = {
            "total_runs": len(rows),
            "finished": finished,
            "format_failures": statuses["format_failure"],
            "model_unavailable": statuses["model_unavailable"],
            "errors": statuses["error"],
            "cancelled": statuses["cancelled"],
            "median_duration_ms": statistics.median(r["duration_ms"] for r in rows),
        }
        for metric in ("top1", "top3"):
            grouped: dict[str, list[bool]] = defaultdict(list)
            for row in rows:
                grouped[row["prompt_id"]].append(row["status"] == "finished" and row[f"{metric}_correct"])
            correct = sum(sum(reps) for reps in grouped.values())
            stats[f"{metric}_accuracy"] = correct / len(rows)
            stats[f"{metric}_accuracy_finished"] = correct / finished if finished else None
            means = [sum(grouped[key]) / len(grouped[key]) for key in sorted(grouped)]
            stats[f"{metric}_ci"] = bootstrap_ci(means)
        summary[model] = stats
    return summary


def breakdown(records: list[Row], targets: dict[str, str], *, by_skill: bool = False) -> dict[str, Row]:
    groups: dict[str, list[Row]] = defaultdict(list)
    for row in records:
        prompt = row["prompt_id"]
        groups[targets[prompt] if by_skill else prompt].append(row)
    result = {}
    for key, rows in sorted(groups.items()):
        finished = [row for row in rows if row["status"] == "finished"]
        correct = sum(row["top1_correct"] for row in finished)
        result[key] = {
            "total": len(rows),
            "finished": len(finished),
            "top1_rate": correct / len(rows),
            "predictions": Counter(row["predicted_primary"] for row in finished),
        }
    return result


def rate(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.3f}"


def interval(bounds: tuple[float, float] | None) -> str:
    return "n/a" if bounds is None else f"[{bounds[0]:.3f}, {bounds[1]:.3f}]"


def hardest(by_prompt: dict[str, Row]) -> list[str]:
    return sorted(by_prompt, key=lambda key: (by_prompt[key]["top1_rate"], key))[:10]


def render(meta: Row, records: list[Row], targets: dict[str, str], summary: dict[str, Row]) -> str:
    lines = [
        "# Router Benchmark Results", "",
        f"- Run at {meta.get('timestamp', 'unknown')} on commit `{meta.get('repo_sha') or 'unknown'}`",
        f"- Fixture SHA-256 prefix `{meta['fixture_sha']}`",
        f"- Sweep `{meta['sweep_sha']}` with seed {meta['seed']}",
        f"- {len(records)} recorded runs across {len(targets)} prompts, {len(summary)} models "
        f"and {meta['reps']} replications per prompt and model", "",
        "## Methodology", "",
        f"The router ranks {meta['skills']} skill descriptions in a seeded shuffle for each run. "
        "The runner uses `settingSources: []`. This measures description routing only. "
        "Top-1 and top-3 check whether the first or first three choices include the fixture's expected primary skill.", "",
        "Primary accuracy counts every planned run. Only finished rankings can earn credit. "
        "Secondary accuracy excludes all unfinished runs. Intervals use 2,000 percentile bootstrap draws "
        "with seed 0, resampling whole prompts within each model and keeping all replications together. "
        "They describe variation across these prompts and require at least two prompts.", "",
        "## Primary accuracy across all runs", "",
        "| Model | Finished / planned | Top-1 | 95% CI | Top-3 | 95% CI | Median ms |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for model, s in sorted(summary.items(), key=lambda item: -item[1]["top1_accuracy"]):
        lines.append(
            f"| `{model}` | {s['finished']}/{s['total_runs']} | {rate(s['top1_accuracy'])} | "
            f"{interval(s['top1_ci'])} | {rate(s['top3_accuracy'])} | {interval(s['top3_ci'])} | "
            f"{s['median_duration_ms']:g} |"
        )

    lines.extend([
        "", "## Finished-only accuracy and failure counts", "",
        "| Model | Top-1 | Top-3 | Format failures | Unavailable | Errors | Cancelled |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ])
    for model, s in summary.items():
        lines.append(
            f"| `{model}` | {rate(s['top1_accuracy_finished'])} | {rate(s['top3_accuracy_finished'])} | "
            f"{s['format_failures']} | {s['model_unavailable']} | {s['errors']} | {s['cancelled']} |"
        )

    skills = breakdown(records, targets, by_skill=True)
    predictions = sorted({p for group in skills.values() for p in group["predictions"]})
    lines.extend([
        "", "## Per-skill confusion", "",
        "Each row gives the expected skill and its top-1 accuracy across all runs. "
        "Prediction columns count finished rankings only.", "",
        "| Expected | Finished / planned | Top-1 |" + "".join(f" `{p}` |" for p in predictions),
        "| --- | --- | --- |" + " --- |" * len(predictions),
    ])
    for skill, group in skills.items():
        cells = "".join(f" {group['predictions'][p]} |" for p in predictions)
        lines.append(f"| `{skill}` | {group['finished']}/{group['total']} | {rate(group['top1_rate'])} |{cells}")

    prompts = breakdown(records, targets)
    lines.extend([
        "", "## Lowest top-1 rates across all models", "",
        "| Prompt | Expected | Finished / planned | Top-1 | Predicted primaries |",
        "| --- | --- | --- | --- | --- |",
    ])
    for key in hardest(prompts):
        group = prompts[key]
        names = ", ".join(f"`{p}`" for p in sorted(group["predictions"])) or "none"
        lines.append(f"| {key} | `{targets[key]}` | {group['finished']}/{group['total']} | {rate(group['top1_rate'])} | {names} |")

    lines.extend([
        "", "## Recomputing the report", "",
        "Run `researcher/scripts/render_router_report.py` with `--results`, `--fixture` and `--output` "
        "using the original local result directory and fixture bytes. Raw captures stay outside Git. "
        "A fresh model run can differ even with the same seed.", "",
    ])
    return "\n".join(lines)


def delta_section(
    label: str, baseline: tuple[Row, list[Row]], current: tuple[Row, list[Row]], targets: dict[str, str],
    summary: dict[str, Row],
) -> str:
    previous, before = baseline
    meta, after = current
    # Both inputs already cover every combination and bind each shuffle to the seed.
    if (set(previous["models"]) != set(meta["models"]) or previous["seed"] != meta["seed"]
            or previous["reps"] != meta["reps"]):
        raise ValueError("baseline and candidate need identical models, replications and seed")
    prior = summarize_per_model(before)
    lines = [
        "", "## Delta vs baseline", "",
        f"Baseline {label} used {previous['skills']} skills in sweep `{previous['sweep_sha']}`.", "",
        "Deltas subtract baseline accuracy from current accuracy across matching planned runs. "
        "They include changes in failures and availability. They do not isolate a cause.", "",
        "| Model | Baseline finished | New finished | Baseline top-1 | New top-1 | Delta | Baseline top-3 | New top-3 | Delta |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for model, new in summary.items():
        old = prior[model]
        line = f"| `{model}` | {old['finished']}/{old['total_runs']} | {new['finished']}/{new['total_runs']} |"
        for metric in ("top1_accuracy", "top3_accuracy"):
            line += f" {rate(old[metric])} | {rate(new[metric])} | {new[metric] - old[metric]:+.3f} |"
        lines.append(line)

    for by_skill, title in [(True, "Expected skill"), (False, "Lowest baseline prompts")]:
        old_groups = breakdown(before, targets, by_skill=by_skill)
        new_groups = breakdown(after, targets, by_skill=by_skill)
        lines.extend([
            "", f"| {title} | Baseline finished | New finished | Baseline top-1 | New top-1 | Delta |",
            "| --- | --- | --- | --- | --- | --- |",
        ])
        for key in sorted(old_groups) if by_skill else hardest(old_groups):
            old, new = old_groups[key], new_groups[key]
            lines.append(
                f"| `{key}` | {old['finished']}/{old['total']} | {new['finished']}/{new['total']} | "
                f"{rate(old['top1_rate'])} | {rate(new['top1_rate'])} | {new['top1_rate'] - old['top1_rate']:+.3f} |"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Render router benchmark report")
    parser.add_argument("--results", type=Path, required=True, help="Directory of per-run JSON files")
    parser.add_argument("--fixture", type=Path, required=True, help="Router prompts JSONL")
    parser.add_argument("--output", type=Path, required=True, help="Destination Markdown file")
    parser.add_argument("--baseline", type=Path, help="Optional baseline results directory to compute deltas against")
    parser.add_argument("--baseline-label", type=str, help="Human label for the baseline")
    args = parser.parse_args()
    try:
        targets, fixture_sha = load_fixture(args.fixture)
        meta, records = current = load_sweep(args.results, targets, fixture_sha)
        summary = summarize_per_model(records)
        rendered = render(meta, records, targets, summary)
        if args.baseline:
            baseline = load_sweep(args.baseline, targets, fixture_sha)
            rendered += delta_section(args.baseline_label or args.baseline.name, baseline, current, targets, summary)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    except (OSError, ValueError) as exc:
        print(f"Cannot render router report. {exc}", file=sys.stderr)
        return 1

    print(f"wrote {args.output}")
    print(json.dumps({
        "models": sorted(summary),
        "total_runs": len(records),
        "per_model_top1": {k: round(v["top1_accuracy"], 4) for k, v in summary.items()},
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
