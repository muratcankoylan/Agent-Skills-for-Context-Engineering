# Source files and scoring history

OpenAI's assignment allows up to 64 concurrent agents. The prompt and candidate proof do not establish how many workers ran, their contributions or the elapsed time.

## Files

| File | Source URL | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `cdc_prompt.pdf` | https://cdn.openai.com/pdf/04d1d1e4-bc75-476a-97cf-49055cd98d31/cdc_prompt.pdf | 123015 | `0e48deee28caba82ee5b4191d4c5c6ec4d62e5d27890fa7f0d2c8868f8b758f3` |
| `cdc_proof.pdf` | https://cdn.openai.com/pdf/04d1d1e4-bc75-476a-97cf-49055cd98d31/cdc_proof.pdf | 325198 | `b4797f5053d9067329b3dcfcbf913f8bb40d13467453b1300f6d78d08460fc13` |

`cdc_prompt.txt` and `cdc_proof.txt` are text extractions (pypdf) kept for grep-ability and
diffing. The PDFs are the authoritative artifacts.

## Retrieval

- Retrieved: 2026-07-11 (this run), via `scripts/fetch_report.sh`.
- PDF internal `CreationDate`: `D:20260710` for both files, consistent with the documented
  2026-07-10 publication date.
- Producer: `pdfTeX-1.40.28`, `LaTeX with hyperref` (both).
- Prompt PDF: 2 pages. Proof PDF: 3 pages.

## What the source check proves

Run `python3 examples/long-horizon-prompt-lab/scripts/verify_report.py` from the repository root. It checks both archived PDFs and both saved text extractions against pinned SHA-256 digests. It also checks the two primary links in the [skill reference](../../../skills/long-horizon-prompting/references/cdc-prompt-annotated.md). A new extraction may differ with the parser version. Review the differences before changing any digest.

The reference now paraphrases the assignment. Checking the files cannot establish whether an interpretation is accurate or a proof is valid. Review claims against the original pages. No public ablation here isolates the contribution of a particular instruction.

## Rubric used for the recorded scores

The lab preserves the [review criteria at the third preview](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/ed5135f8a2d990a6ff236fc6f258bf390fb418a8/skills/long-horizon-prompting/references/task-brief-template.md#pre-launch-evaluation-rubric). These rows identify the original scale. The [current guide](../../../skills/long-horizon-prompting/references/task-brief-template.md#pre-launch-evaluation-rubric) asks for a counterexample when assigning full credit. Re-evaluate the briefs under that rule before reporting new scores.

| # | Dimension | Original full-credit criterion |
| --- | --- | --- |
| 1 | Success predicate | An adversarial reader can decide unambiguously whether an artifact satisfies it; quantifiers and scope explicit |
| 2 | Definitions | Every load-bearing term defined, degenerate cases settled |
| 3 | Non-counting outcomes | The plausible near misses for this specific problem are excluded by name |
| 4 | Auditor checklist | Enumerated, domain-specific failure modes including the circularity analogue |
| 5 | Persistence-verification pairing | Every persistence instruction has a matching verification gate |
| 6 | Return condition | An artifact check for success. Report incomplete work on a verified blocker, cancellation or budget stop |
| 7 | Diversity policy (parallel) | Early independence, idea-keyed registry, blocked-route rules, late cross-pollination |
| 8 | Reporting contract | Concrete artifacts required; claims must trace to session evidence |
| 9 | Contamination guards | Retrieval scope stated wherever result independence matters |
| 10 | Harness separation | No hard constraint lives only in the prompt; budgets and permissions enforced outside |
