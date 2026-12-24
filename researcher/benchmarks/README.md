# Researcher benchmarks

Use [the evaluation plan](PLAN.md) to distinguish package checks, routing, effectiveness and composition. The [SDK runner](sdk-runner/README.md) supports offline plans and authorized live routing. The [effectiveness suite](effectiveness/README.md) grades independently captured answers.

Install the [development requirements](../../requirements-dev.txt) first. From the repository root, run `python3 researcher/scripts/run_benchmarks.py --json` to check repository structure, routing fixture integrity and the adversarial fixtures. Use `--record` only to append an operational result to local benchmark history. Automated checks can challenge a scoring decision given a recorded judgment. Whether that judgment is justified still needs review.
