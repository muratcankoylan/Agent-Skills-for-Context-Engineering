# Selecting a skill from the catalog

Exploratory review on 2026-12-24, based on `9f062ca`. The two release candidates each contain the same 22 skill names. Total description length fell from 8,978 to 3,897 Unicode characters. The final paired review had the same number of first-choice matches in both conditions. The sample cannot establish equivalent performance.

## Design and results

Each comparison used two fresh Codex sub-sessions, one per catalog. Each received only shuffled names, descriptions and requests, with no expected labels, fixture IDs or skill bodies in the input. Each picked one skill per request. We constrained file access by instruction. We did not measure filesystem isolation, exact model build, latency or cost.

We used Python 3.12 and seed 1 for both arms. The catalog order was constant across requests. Each session answered a batch, so errors may be correlated. This differs from the Cursor SDK study, which issues a separate request with a new permutation per item. No paid SDK calls ran. Do not compare these rates to the May sweeps.

| Comparison | [Router](../prompts.jsonl) | [Boundaries](../../../fixtures/activation-cases.jsonl) | [Transfer](rc2-transfer.jsonl) |
| --- | --- | --- | --- |
| First draft, rc.1 then draft | 65/69 to 60/69 | 37/37 to 37/37 | Unavailable |
| Second draft, rc.1 then draft | 65/69 to 64/69 | 37/37 to 36/37 | 22/22 to 22/22 |
| Final, rc.1 then rc.2 | 65/69 to 65/69 | 37/37 to 37/37 | 22/22 to 22/22 |

The first comparison used the router and then the boundary set. A separate worker wrote one transfer request per skill using only the directory names and root decision map. The second comparison evaluated those requests first, followed by the router and boundaries. The final comparison repeated that order. Transfer cases were fresh for the second comparison only. They inherit the distinctions in the map. The public sets overlap, so rates stay separate.

The first draft missed five additional primary labels. The changes that followed made weighted scoring, position tests, archive reads, model editing strategy and transfer of write ownership explicit. The second draft selected tool design for a pipeline output contract, the same request in p037 and the boundary set. The final revision clarifies how the consumer constrains a structured record. These are development observations. Repeated exposure to the fixtures and model variability prevent causal attribution.

## Final disagreements

| Request | Expected | rc.1 | rc.2 | Interpretation |
| --- | --- | --- | --- | --- |
| p045, triangle area | context-fundamentals | project-development | project-development | No specialist needed |
| p046, indentation | tool-design | project-development | project-development | No specialist needed |
| p047, translation | context-fundamentals | project-development | project-development | No specialist needed |
| p048, KV handoff ablation | advanced-evaluation | evaluation | latent-briefing | Both choices are listed alternatives |

The fixture forces a choice for three negative controls. Removing those rows descriptively leaves 65/66 for both catalogs. Retain the original labels for replication. For a new experiment, allow abstention and have reviewers settle p048 before looking at predictions. An ablation of cache retention can be graded with exact answers without a subjective judge. No session selected a route explicitly marked rejected.

### Per-skill primary matches on the original router

| Skill | rc.1 | rc.2 |
| --- | ---: | ---: |
| `advanced-evaluation` | 4/5 | 4/5 |
| `bdi-mental-states` | 2/2 | 2/2 |
| `compaction-control-profiling` | 3/3 | 3/3 |
| `context-compression` | 3/3 | 3/3 |
| `context-degradation` | 3/3 | 3/3 |
| `context-fundamentals` | 2/4 | 2/4 |
| `context-optimization` | 3/3 | 3/3 |
| `evaluation` | 3/3 | 3/3 |
| `evidence-reconciliation` | 3/3 | 3/3 |
| `filesystem-context` | 4/4 | 4/4 |
| `harness-engineering` | 3/3 | 3/3 |
| `hosted-agents` | 2/2 | 2/2 |
| `instruction-surface-security` | 1/1 | 1/1 |
| `latent-briefing` | 2/2 | 2/2 |
| `long-horizon-prompting` | 3/3 | 3/3 |
| `memory-systems` | 3/3 | 3/3 |
| `multi-agent-patterns` | 4/4 | 4/4 |
| `project-development` | 4/4 | 4/4 |
| `runtime-continuity` | 3/3 | 3/3 |
| `self-improvement-loops` | 3/3 | 3/3 |
| `self-managed-context` | 3/3 | 3/3 |
| `tool-design` | 4/5 | 4/5 |

## Replay the comparisons

The [review data](rc2-captures.json) contains the four metadata snapshots, fixture hashes and six sessions of ordered choices. It omits private traces and model prose. Run the following from the matching repository revision. The hashes identify the inputs. They cannot prove the independence of a reviewer.

```sh
PYTHONPATH=researcher/scripts python3 - <<'PYTHON'
import hashlib, json
from pathlib import Path
from check_activation_cases import grade, load_cases, packet

data = json.loads(Path("researcher/benchmarks/router/results-published/rc2-captures.json").read_text())
for session in data["sessions"]:
    name = session["catalog"]
    for key, answers in session["responses"].items():
        fixture = data["fixtures"][key]
        path = Path(fixture["path"])
        # Later catalogs appended cases. Verify the original prefix byte for byte.
        count = len(answers["predictions"])
        original = b"".join(path.read_bytes().splitlines(keepends=True)[:count])
        assert hashlib.sha256(original).hexdigest() == fixture["sha256"]
        rows = load_cases(path)[:count]
        inputs = packet(data["catalogs"][name], rows, data["seed"])
        results = grade(inputs, rows, answers)
        print(name, key, sum(row["correct"] for row in results), len(results))
        print([row for row in results if not row["correct"]])
PYTHON
```
