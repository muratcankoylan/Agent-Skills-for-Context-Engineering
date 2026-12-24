# Router benchmark

The [fixture](prompts.jsonl) gives each request a primary owner, optional alternatives, rejected neighbors and a reason. The [prompt](routing-prompt.md) gives the model shuffled skill names and descriptions. It requires a ranking even for unrelated requests. This forced choice cannot establish whether a host would avoid invoking a skill. Test that behavior separately in the host.

See the [protocol](../PLAN.md) for paired comparisons, [SDK guide](../sdk-runner/README.md) for offline plans and cost controls, and [inventory](../../generated/corpus-summary.md) for current counts.

## Review two catalogs without an API

The [paired exercise](results-published/rc2.md) is a small comparison using fresh workers. It keeps each catalog in one session and forces one choice per request. To repeat it, point `--root` to a frozen snapshot containing `skills/*/SKILL.md`. Use the same prompts, labels and seed across revisions. Run from the repository root.

```sh
python3 researcher/scripts/check_activation_cases.py --cases researcher/benchmarks/router/prompts.jsonl --root "$snapshot" --seed 1 --packet > "$work/requests.json"
```

Give a fresh worker only `requests.json`. Ask for one JSON object containing the supplied `packet_id` and a `predictions` array of exact skill names in request order. Save the response separately. Keep the other revision, expected labels and verifier out of the worker's environment. Score both attempts against the same fixed labels.

```sh
python3 researcher/scripts/check_activation_cases.py --cases researcher/benchmarks/router/prompts.jsonl --root "$snapshot" --seed 1 --answers "$work/answers.json" --json
```

Without `--answers`, success means only that the inputs were valid. With answers, any top-choice mismatch exits 1, including acceptable secondary choices. Invalid or stale answer files exit 2. The packet digest covers only the inputs the worker sees. Record the fixture digest separately to identify label changes. A forced match is inappropriate for measuring abstention.

## Let the reviewer abstain

Use `--cases researcher/benchmarks/router/open-set.jsonl --open-set` on **both** the packet and grading commands. Give the worker one extra instruction. Return JSON `null` for a task better done directly. The mixed packet deliberately tests a subset of the catalog. It requires both positive and negative controls. The main fixture still requires primary coverage for every skill.

Report false activations over no-skill requests and misses over specialist requests. Separate secondary and wrong choices from abstentions. The packet ID binds the abstention rule. The [release comparison](results-published/rc3.md) records an example. Do not give this mixed fixture to the forced-ranking SDK runner.

## Repeated SDK sweeps

A sweep keeps its private captures in `results/`. The renderer requires the actual fixture and a complete directory with a matching summary and sweep IDs. It includes unavailable, cancelled, malformed and failed attempts in the main denominator. Conditional rates describe finished responses. Per-model bootstrap intervals resample prompts with all their repetitions together. A sparse or unrepresentative fixture limits interpretation.

For a delta use the same fixture, models, repetitions and seed. Compare old and new catalogs on shared labels. Evaluate added skills separately. Historical [published reports](results-published/) predate this record format and remain snapshots. Keep captured model responses private unless separately reviewed for publication.
