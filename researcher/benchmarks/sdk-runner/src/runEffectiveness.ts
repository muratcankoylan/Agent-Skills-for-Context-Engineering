/**
 * Stage 3: Skill effectiveness benchmark.
 *
 * Hypothesis: loading a relevant skill improves outcome quality or token
 * efficiency on tasks the skill claims to address. Irrelevant skills should
 * have no effect (negative control).
 *
 * This is a planner only. Grade captured outputs with the offline verifiers
 * in ../effectiveness/tasks. There is no agent executor in this command.
 */

import { join } from "node:path";
import { existsSync, readdirSync, statSync, readFileSync } from "node:fs";

import {
  RESEARCHER_DIR,
  assertBudget,
  buildRunPlan,
  forecastCost,
  parseCliFlags,
  resolveConfig,
  runHeader,
} from "./common.ts";

interface EffectivenessTaskMetadata {
  id: string;
  slug: string;
  target_skill: string;
  irrelevant_skill: string;
  category: string;
  difficulty: "easy" | "medium" | "hard";
  notes?: string;
}

const TASKS_DIR = join(RESEARCHER_DIR, "benchmarks", "effectiveness", "tasks");
const CONDITIONS = ["control", "target", "negative", "full", "target_plus_one", "target_plus_unrelated"] as const;

const ESTIMATED_TOKENS_INPUT = 20_000;
const ESTIMATED_TOKENS_OUTPUT = 4_000;
const ESTIMATED_USD_PER_RUN = 0.18;

async function main(): Promise<number> {
  const flags = parseCliFlags(process.argv.slice(2));
  if (!flags.dryRun) {
    console.error("Stage 3 supports --dry-run only. See researcher/benchmarks/effectiveness/README.md for offline grading.");
    return 1;
  }
  const config = resolveConfig(flags, TASKS_DIR);

  console.log(runHeader("Effectiveness Benchmark (Stage 3)"));
  console.log(`tasks dir: ${config.fixturePath}`);
  console.log(`models: ${config.models.join(", ")}`);
  console.log(`reps per (task, condition, model): ${config.reps}`);
  console.log(`seed: ${config.seed}`);
  console.log(`dry-run: ${config.dryRun}`);
  const tasks = discoverTasks(config.fixturePath);
  console.log(`tasks discovered: ${tasks.length}`);

  if (tasks.length === 0) {
    console.error("No tasks present yet. Add at least one task under researcher/benchmarks/effectiveness/tasks/.");
    return 1;
  }

  const planIds: string[] = [];
  for (const task of tasks) {
    for (const condition of CONDITIONS) {
      planIds.push(`${task.id}|${condition}`);
    }
  }
  const plan = buildRunPlan(planIds, config.models, config.reps, config.seed);
  const forecast = forecastCost(plan, ESTIMATED_TOKENS_INPUT, ESTIMATED_TOKENS_OUTPUT, ESTIMATED_USD_PER_RUN);
  console.log(`planned runs: ${forecast.totalRuns}`);
  console.log(`conditions per task: ${CONDITIONS.length}`);
  console.log(`est. tokens per run: ${ESTIMATED_TOKENS_INPUT}in / ${ESTIMATED_TOKENS_OUTPUT}out`);
  console.log(`est. total cost: ${forecast.estimatedTotalUsd} USD`);

  assertBudget(plan, forecast, config);

  console.log("Dry-run: no SDK calls made.");
  for (const task of tasks) {
    console.log(`  - ${task.id} target=${task.target_skill} difficulty=${task.difficulty}`);
  }
  return 0;
}

function discoverTasks(root: string): EffectivenessTaskMetadata[] {
  const tasks: EffectivenessTaskMetadata[] = [];
  for (const entry of readdirSync(root).sort()) {
    const dir = join(root, entry);
    if (!statSync(dir).isDirectory()) continue;
    const metaPath = join(dir, "metadata.json");
    const meta = JSON.parse(readFileSync(metaPath, "utf-8"));
    if (!meta || ![meta.id, meta.slug, meta.target_skill, meta.irrelevant_skill, meta.category].every(
      value => typeof value === "string" && value.trim().length > 0,
    ) || !["easy", "medium", "hard"].includes(meta.difficulty)
      || entry !== `${meta.id}-${meta.slug}` || tasks.some(task => task.id === meta.id)) {
      throw new Error(`Invalid or duplicate task metadata: ${metaPath}`);
    }
    for (const required of ["task.md", "starting", "verify.sh"]) {
      if (!existsSync(join(dir, required))) throw new Error(`Missing ${required} for ${entry}`);
    }
    tasks.push(meta);
  }
  return tasks;
}

main()
  .then((code) => process.exit(code))
  .catch((error) => {
    console.error(error);
    process.exit(2);
  });
