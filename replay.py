"""Replay an interrupted run locally. The snapshot is read-only. Recorded operations never run."""

import argparse
import json
import sys
from pathlib import Path

# Both skills must also work when installed separately. Load only this package's helpers.
SKILLS = Path(__file__).resolve().parent / "skills"
sys.path[:0] = [str(SKILLS / name / "scripts") for name in ("retrieval-diagnostics", "mid-run-steering")]
try:
    from audit_retrieval import audit
    from replan import replan, unique_keys, validate
finally:
    del sys.path[:2]


def example():
    proof = ["reservation", "terms", "exception"]
    return {
        "plan": {
            "revision": "r7",
            "cancelled": False,
            "inputs": {"policy": "same", "directory": "same", "audience": "changed"},
            "work": {
                "contacts": {"state": "done", "needs": ["directory"]},
                "eligibility": {"state": "done", "needs": ["policy"]},
                "draft": {"state": "active", "needs": ["eligibility", "audience"]},
                "publish": {"state": "pending", "needs": ["draft"]},
                "notification": {"state": "sent", "needs": ["audience"]},
            },
        },
        "direct_inputs": ["audience", "directory"],
        "traces": [
            {"case": "policy", "support": [proof, ["waiver"]], "answer": "correct",
             "source": proof + ["waiver"], "eligible": proof, "indexed": proof,
             "retrieved": proof, "packed": proof[:2], "rendered": proof[:2]},
        ],
    }


def replay(record):
    if not isinstance(record, dict) or record.keys() != {"plan", "direct_inputs", "traces"}:
        raise ValueError("expected plan, direct_inputs and traces")
    plan = record["plan"]
    validate(plan)
    inputs = plan["inputs"].copy()
    if not isinstance(record["traces"], list) or not record["traces"]:
        raise ValueError("supply a retrieval trace for each evidence-backed input")
    direct = record["direct_inputs"]
    if (not isinstance(direct, list) or any(not isinstance(k, str) or k not in inputs for k in direct)
            or len(set(direct)) != len(direct)):
        raise ValueError("direct_inputs must list distinct plan input names")
    evidence = {}
    for trace in record["traces"]:
        report = audit(trace)
        name = report["case"]
        if name not in inputs or name in evidence or name in direct:
            raise ValueError("traces must identify distinct inputs outside direct_inputs")
        # Coverage can disqualify reuse. It can never certify a changed or unverified input.
        if inputs[name] == "same" and (
            report["scope"] != "within" or report["first_gap"] is not None
            or any(status != "complete" for status in report["coverage"].values())
            or report["answer"] != "correct"
        ):
            inputs[name] = "unknown"
        evidence[name] = report
    if inputs.keys() != set(direct) | evidence.keys():
        raise ValueError("every plan input must have a trace or be explicitly declared direct")
    before = replan(plan)
    after = replan({**plan, "inputs": inputs})
    revised = {key: before["decisions"][key] for key, value in after["decisions"].items()
               if before["decisions"][key] != value}
    return {**after, "evidence": evidence, "superseded_decisions": revised}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("snapshot", nargs="?", type=Path, help="JSON file, default is the reservation example")
    opts.add_argument("--example", action="store_true", help="print editable input JSON")
    parser.add_argument("--json", action="store_true", help="include stage observations and superseded decisions")
    args = parser.parse_args()
    if args.example:
        print(json.dumps(example(), indent=2))
        return
    try:
        data = (json.loads(args.snapshot.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
                if args.snapshot else example())
        result = replay(data)
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    if not args.snapshot:
        print("The customer narrowed the audience after a notification left the queue.")
    print(f"Revision {result['revision']}  |  offline review only")
    for key, row in result["evidence"].items():
        gap = row["first_gap"] or "none"
        unknown = [stage for stage, status in row["coverage"].items() if status == "unknown"]
        print(f"{key}: first loss={gap}, support={row['coverage']['rendered']}, "
              f"answer={row['answer'] or 'unknown'}, scope={row['scope']}")
        if unknown:
            print("  Unverified stages: " + ", ".join(unknown))
    for job, decision in result["decisions"].items():
        previous = result["superseded_decisions"].get(job)
        change = f" (was {previous} before checking the evidence)" if previous else ""
        print(f"  {job:<20} {decision}{change}")
    if not args.snapshot:
        print("Recover the exception before reusing eligibility. Check delivery before any retry.")


if __name__ == "__main__":
    main()
