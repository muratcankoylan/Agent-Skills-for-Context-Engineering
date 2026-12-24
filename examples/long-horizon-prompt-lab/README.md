# Compare task briefs for long-running agents

Open the lab and choose one of the four tasks. Read the original brief, predict what a worker could leave ambiguous, then compare the revision against the [original scoring rubric](report/PROVENANCE.md#rubric-used-for-the-recorded-scores). Each revision uses the [long-horizon prompting skill](../../skills/long-horizon-prompting/SKILL.md).

The scores describe the briefs. To test execution, give the same starting state to independent workers and inspect what each actually delivers. The [provenance notes](report/PROVENANCE.md) explain the examples.

![Aggregate before/after](screenshots/shot-hero.png)

## Install one skill

Run `bash examples/long-horizon-prompt-lab/scripts/install_skill.sh /path/to/project` from the repository root. The installer and the website's copy command require an unused destination. Back up existing edits outside the discovery path before [upgrading](../../INSTALL.md#upgrade-or-roll-back).

## Website

This is a **Long-Horizon Prompting** project site hosted from this monorepo. The on-page brand
is Long-Horizon Prompting; GitHub Pages serves it under the repository path:

`https://muratcankoylan.github.io/Agent-Skills-for-Context-Engineering/`

Pages:

- `index.html`: topic overview, brief anatomy, system boundaries, and routes into the site
- `guide.html`: eight-step method, prompt/harness split, copyable template, checklist, and gotchas
- `lab.html`: complete prompt comparisons, downloads, copy controls, rubric, and residual risks
- `references.html`: research, vendor guidance, CDC case notes, evidence labels, and caveats

Website prompts expand fully. The screenshot renderer adds a capture-only body class so release
PNGs remain bounded without changing the site.

### Publish from this repository

1. In this monorepo: **Settings → Pages → Build and deployment → Source = GitHub Actions**.
2. Merge to `main` (or run **Deploy long-horizon prompt lab** via workflow_dispatch).
3. Open `https://muratcankoylan.github.io/Agent-Skills-for-Context-Engineering/`

Deployment is defined in `.github/workflows/deploy-prompt-lab.yml`. The deploy job runs only on
`main`.


## What is here

```
report/            CDC case-study artifacts, fetched local with provenance
  cdc_prompt.pdf     OpenAI's published GPT-5.6 Sol Ultra Cycle Double Cover prompt
  cdc_proof.pdf      The candidate proof (unreviewed; see caveats)
  cdc_prompt.txt     Text extraction (for grep/diff)
  cdc_proof.txt
  PROVENANCE.md      Source URLs, SHA-256, retrieval date, caveats
scripts/
  fetch_report.sh    Re-fetch the report PDFs and re-extract text
  verify_report.py   Check archived sources and the links from the skill
  install_skill.sh   Install the skill into .cursor/skills and validate it
  build_lab.py       Source of truth: prompt pairs + rubric scores -> data/ and ui/data.js
  validate_site.py   Deterministic pages, metadata, link, reference, sitemap, and prompt checks
  capture.mjs        Render the UI and capture the release screenshots
data/prompt-pairs.json  Machine-readable pairs and scores
ui/                Static multi-page site and generated prompt downloads
screenshots/       Generated PNGs for sharing
```

## The four use cases

Each "before" is a genuine prompt-engineered launch prompt (expert persona, task context,
chain-of-thought, explicit output format, persistence). None is a strawman. Each "after" is a
complete, copy-ready prompt that applies the pseudo-formal task-brief method; it is not a template
or an outline.

| Use case | Domain | Topology | Failure the brief pre-blocks |
| --- | --- | --- | --- |
| Autonomous model-improvement run | ML training | Single agent | "Beat the number" invites train-on-eval and single-seed noise wins |
| Parallel approximation-ratio proof | Algorithms / theory | Up to 64 workers | Compare independent attempts with early sharing |
| Long-horizon distributed-systems RCA | Concurrency | Multi-session single agent | "Find the root cause" has no checkable success predicate |
| Autonomous security audit / red-team | AppSec | Parallel workers | Persistence + checklist inflates unconfirmed findings |

The dominant edit differs by case (contamination guards for ML, diversity policy for the proof,
a reproduction predicate for RCA, non-counting outcomes for the audit), which is the point: the
skill is a checklist of independent failure modes, not one trick.

## Reproduce

From the repository root, use Python to verify the local source files and rebuild the site. These checks work offline.

```sh
python3 examples/long-horizon-prompt-lab/scripts/verify_report.py
python3 examples/long-horizon-prompt-lab/scripts/build_lab.py
python3 examples/long-horizon-prompt-lab/scripts/validate_site.py
```

For browser checks, install the Node dependencies with `npm ci` from this example directory. With Chrome available, run `npm test`. To browse the result, run `npm run serve` and open `http://localhost:8000/`. The [installation guide](../../INSTALL.md) covers installing a skill separately.

## How to read the scorecard

The [original criteria](report/PROVENANCE.md#rubric-used-for-the-recorded-scores) score each applicable dimension from zero to two. A missing condition receives zero, a condition with an obvious loophole receives one and a condition that meets the recorded standard receives two. Inapplicable dimensions stay out of the denominator.

These are historical ratings of the written briefs. The [current review guide](../../skills/long-horizon-prompting/references/task-brief-template.md#pre-launch-evaluation-rubric) asks the reviewer to try a counterexample. The original scores have not been reassigned. Each example includes a residual risk that needs a runtime check or an independent assessment. See the [source notes](report/PROVENANCE.md) for exactly what the local files establish.
