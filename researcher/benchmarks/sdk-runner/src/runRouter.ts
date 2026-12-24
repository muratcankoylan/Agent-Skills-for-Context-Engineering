/**
 * Stage 2: Skill router benchmark.
 *
 * Hypothesis: the activation-scenario descriptions in frontmatter let a
 * frontier model route prompts to the correct skill at high top-1 accuracy.
 *
 * Procedure (per the methodology in researcher/benchmarks/PLAN.md):
 *   1. Load ground-truth prompts from router/prompts.jsonl.
 *   2. For each (prompt, model, replication), build a routing prompt with the
 *      current skill descriptions in deterministically-shuffled order.
 *   3. Call Agent.prompt() with settingSources: [] (no skills loaded; the
 *      descriptions in the prompt are the only signal).
 *   4. Parse strict JSON ranking. Score top-1 and top-3 accuracy.
 *   5. Persist per-run JSON with final text and append a summary to history.
 *
 * Runs only execute when CURSOR_API_KEY is set AND a cost cap is provided.
 * --dry-run prints the plan and cost forecast and exits cleanly.
 */

import { createHash } from "node:crypto";
import { basename, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { tmpdir } from "node:os";
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync } from "node:fs";

import {
  RESEARCHER_DIR,
  type RunPlanItem,
  apiKeyFingerprint,
  appendHistoryEntry,
  assertBudget,
  buildRunPlan,
  fixtureSha,
  forecastCost,
  loadJsonl,
  loadSkillDescriptions,
  parseCliFlags,
  repoCommitSha,
  resolveConfig,
  resultFileName,
  runConcurrently,
  runHeader,
  shuffleSeeded,
  todayUtc,
  utcNow,
  writeJson,
} from "./common.ts";

interface RouterPrompt {
  prompt_id: string;
  prompt: string;
  expected_primary_skill: string;
  acceptable_secondary_skills?: string[];
  rejected_skills?: string[];
  reason?: string;
}

interface RouterRunRecord {
  sweep_sha: string;
  prompt_id: string;
  model_id: string;
  rep: number;
  shuffle_seed: number;
  attempts?: number;
  status: "format_failure" | "model_unavailable" | "finished" | "error" | "cancelled" | "dry_run";
  duration_ms?: number;
  predicted_primary?: string;
  predicted_top3?: string[];
  top1_correct?: boolean;
  top3_correct?: boolean;
  raw_text?: string;
  notes?: string;
}

const DEFAULT_FIXTURE = join(RESEARCHER_DIR, "benchmarks", "router", "prompts.jsonl");
const ROUTING_PROMPT_TEMPLATE = join(RESEARCHER_DIR, "benchmarks", "router", "routing-prompt.md");
const RESULTS_DIR = join(RESEARCHER_DIR, "benchmarks", "router", "results");
const HISTORY_PATH = join(RESEARCHER_DIR, "reports", "router-history.jsonl");

const ESTIMATED_TOKENS_INPUT = 4000;
const ESTIMATED_TOKENS_OUTPUT = 400;
const ESTIMATED_USD_PER_RUN = 0.012;
const MAX_FORMAT_ATTEMPTS = 2;

async function main(): Promise<number> {
  const flags = parseCliFlags(process.argv.slice(2));
  const config = resolveConfig(flags, DEFAULT_FIXTURE);

  console.log(runHeader("Router Benchmark (Stage 2)"));
  console.log(`fixture: ${config.fixturePath}`);
  console.log(`models: ${config.models.join(", ")}`);
  console.log(`reps per (prompt, model): ${config.reps}`);
  console.log(`seed: ${config.seed}`);
  console.log(`concurrency: ${config.concurrency}`);
  console.log(`resume: ${!config.noResume}`);
  console.log(`dry-run: ${config.dryRun}`);
  if (!config.dryRun) console.log(`api key: ${apiKeyFingerprint()}`);

  const prompts = loadJsonl<RouterPrompt>(config.fixturePath);
  console.log(`prompts loaded: ${prompts.length}`);
  if (!prompts.length) {
    console.error("No prompts in fixture; aborting.");
    return 1;
  }

  const skills = loadSkillDescriptions();
  console.log(`skills available: ${skills.length}`);

  const plan = buildRunPlan(
    prompts.map((p) => p.prompt_id),
    config.models,
    config.reps,
    config.seed,
  );
  const promptTemplate = readFileSync(ROUTING_PROMPT_TEMPLATE, "utf-8");
  const revision = repoCommitSha();
  const fixture = fixtureSha(config.fixturePath);
  const sweep = prepareSweep({
    prompts, skills, plan, template: promptTemplate, revision, fixture, seed: config.seed,
  });
  const runName = `${todayUtc()}-${config.seed}-${sweep.sha}`;
  console.log(`sweep: ${runName}${config.noResume ? "-<fresh>" : ""}`);
  const forecast = forecastCost(
    plan,
    ESTIMATED_TOKENS_INPUT,
    ESTIMATED_TOKENS_OUTPUT,
    ESTIMATED_USD_PER_RUN * MAX_FORMAT_ATTEMPTS,
  );
  const worstCaseInvocations = plan.length * MAX_FORMAT_ATTEMPTS;
  console.log(`planned runs: ${forecast.totalRuns}`);
  console.log(`est. tokens per run: ${ESTIMATED_TOKENS_INPUT}in / ${ESTIMATED_TOKENS_OUTPUT}out`);
  console.log(`max attempts per run: ${MAX_FORMAT_ATTEMPTS}`);
  console.log(`max SDK invocations: ${worstCaseInvocations}`);
  console.log(`est. worst-case total cost: ${forecast.estimatedTotalUsd} USD`);

  if (worstCaseInvocations > config.maxRuns) {
    throw new Error(
      `Worst-case SDK invocations ${worstCaseInvocations} exceeds --max-runs ${config.maxRuns}. ` +
        "Increase --max-runs or lower the plan size.",
    );
  }
  assertBudget(plan, forecast, config);

  if (config.dryRun) {
    console.log("Dry-run: no SDK calls made.");
    if (plan[0]) {
      const sample = prompts.find((p) => p.prompt_id === plan[0].promptId)!;
      const shuffled = shuffleSeeded(skills.map((s) => s.name), plan[0].shuffleSeed);
      console.log("sample plan item:", plan[0]);
      console.log("sample skill order:", shuffled);
      console.log("sample prompt:", sample.prompt);
    }
    return 0;
  }

  if (!process.env.CURSOR_API_KEY) {
    console.error("CURSOR_API_KEY is not set. Refusing to run.");
    return 1;
  }

  let cursorSdk: typeof import("@cursor/sdk") | null = null;
  try {
    cursorSdk = await import("@cursor/sdk");
  } catch {
    console.error(
      "@cursor/sdk is not installed. Run `npm install` inside researcher/benchmarks/sdk-runner before executing.",
    );
    return 1;
  }
  const { Agent, CursorAgentError } = cursorSdk;

  const runDir = createRunDirectory(RESULTS_DIR, runName, config.noResume);
  const existingResults = loadExistingResults(runDir, sweep);
  const remaining = plan.filter((item) => !existingResults.has(resultFileName(item.promptId, item.modelId, item.rep)));
  if (existingResults.size) {
    console.log(`resume: ${existingResults.size} prior results found, ${remaining.length} runs remaining`);
  }

  const totalToExecute = remaining.length;
  const startedAt = Date.now();
  let completed = 0;
  const newResults: RouterRunRecord[] = [];
  const printLock = { value: Promise.resolve() };

  await runConcurrently(remaining, config.concurrency, async (item, _index) => {
    const prompt = sweep.byId.get(item.promptId)!;
    const shuffledSkills = shuffleSeeded(skills, item.shuffleSeed);
    const filled = renderPrompt(promptTemplate, shuffledSkills, prompt.prompt);

    const record: RouterRunRecord = {
      sweep_sha: sweep.sha,
      prompt_id: item.promptId,
      model_id: item.modelId,
      rep: item.rep,
      shuffle_seed: item.shuffleSeed,
      attempts: 0,
      status: "error",
    };
    const started = Date.now();
    try {
      for (let attempt = 1; attempt <= MAX_FORMAT_ATTEMPTS; attempt++) {
        record.attempts = attempt;
        const result = await withEmptyWorkspace(cwd => Agent.prompt(filled, {
          apiKey: process.env.CURSOR_API_KEY!,
          model: { id: item.modelId },
          local: { cwd, settingSources: [] },
        }));
        record.status = result.status;
        record.raw_text = result.result ?? "";
        if (record.status !== "finished") break;
        const score = gradeRanking(record.raw_text, prompt.expected_primary_skill, sweep.skillNames);
        if (score) {
          Object.assign(record, score);
          break;
        }
        record.status = "format_failure";
        if (attempt === MAX_FORMAT_ATTEMPTS) record.notes = "format failure after retry";
      }
    } catch (error) {
      record.status = "error";
      if (CursorAgentError && error instanceof CursorAgentError) {
        record.status = "model_unavailable";
        record.notes = error.message;
      } else {
        record.notes = (error as Error).message;
      }
    }
    record.duration_ms = Date.now() - started;
    writeJson(join(runDir, resultFileName(item.promptId, item.modelId, item.rep)), record);
    newResults.push(record);

    completed++;
    const elapsedMs = Date.now() - startedAt;
    const avgMs = elapsedMs / completed;
    const remainingMs = Math.round(avgMs * (totalToExecute - completed));
    const top1 = record.top1_correct === true ? "T1" : record.top1_correct === false ? "  " : "??";
    const padded = String(completed).padStart(4, " ");
    const total = String(totalToExecute).padStart(4, " ");
    const line = `[${padded}/${total}] ${item.modelId.padEnd(20)} ${item.promptId} rep=${item.rep} ${record.status.padEnd(18)} ${(record.duration_ms ?? 0)
      .toString()
      .padStart(5, " ")}ms ${top1} ETA=${formatDuration(remainingMs)}`;
    // Serialize console writes so concurrent workers do not interleave lines.
    printLock.value = printLock.value.then(() => {
      console.log(line);
    });
  });

  const results: RouterRunRecord[] = [...existingResults.values(), ...newResults];

  const summary = summarize(results, prompts);
  const metadata = {
    timestamp: utcNow(),
    repo_sha: revision,
    fixture_sha: fixture,
    sweep_sha: sweep.sha,
    run_dir: basename(runDir),
    skills: skills.length,
    seed: config.seed,
    models: config.models,
    reps: config.reps,
    prompts: prompts.length,
  };
  writeJson(join(runDir, "summary.json"), { ...metadata, summary });
  appendHistoryEntry(HISTORY_PATH, { ...metadata, summary });

  console.log("summary:", summary);
  console.log(`raw results in ${runDir}`);
  return 0;
}

// Keep the answer key and earlier attempts out of the default working directory.
// A temp directory does not enforce process-level isolation.
export async function withEmptyWorkspace<T>(run: (cwd: string) => Promise<T>): Promise<T> {
  const cwd = mkdtempSync(join(tmpdir(), "router-attempt-"));
  try {
    return await run(cwd);
  } finally {
    rmSync(cwd, { recursive: true, force: true });
  }
}

function renderPrompt(
  template: string,
  shuffledSkills: Array<{ name: string; description: string }>,
  userPrompt: string,
): string {
  const skillBlock = shuffledSkills
    .map((skill, index) => `${index + 1}. ${skill.name}\n   ${skill.description}`)
    .join("\n\n");
  return template
    .replace("{{SKILL_BLOCK}}", skillBlock)
    .replace("{{USER_PROMPT}}", userPrompt)
    .replace("{{SKILL_COUNT}}", String(shuffledSkills.length));
}

export function gradeRanking(raw: string, expected: string, skillNames: ReadonlySet<string>) {
  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch {
    return null;
  }
  if (!parsed || typeof parsed !== "object" || Object.keys(parsed).length !== 3) return null;
  const { ranking, confidence, rationale } = parsed;
  if (
    !Array.isArray(ranking) || !ranking.length ||
    !ranking.every((name) => typeof name === "string" && skillNames.has(name)) ||
    new Set(ranking).size !== ranking.length ||
    !Number.isFinite(confidence) || confidence < 0 || confidence > 1 ||
    typeof rationale !== "string" || !rationale.trim()
  ) return null;
  return {
    predicted_primary: ranking[0] as string,
    predicted_top3: ranking.slice(0, 3) as string[],
    top1_correct: ranking[0] === expected,
    top3_correct: ranking.slice(0, 3).includes(expected),
  };
}

export function prepareSweep(input: {
  prompts: RouterPrompt[];
  skills: Array<{ name: string; description: string }>;
  plan: RunPlanItem[];
  template: string;
  revision: string | null;
  fixture: string;
  seed: number;
}) {
  const skillNames = new Set(input.skills.map(skill => skill.name));
  const byId = new Map(input.prompts.map(prompt => [prompt.prompt_id, prompt]));
  if (byId.size !== input.prompts.length || input.prompts.some(prompt =>
    typeof prompt.prompt_id !== "string" || !prompt.prompt_id.trim() ||
    typeof prompt.prompt !== "string" || !prompt.prompt.trim() || !skillNames.has(prompt.expected_primary_skill)
  )) throw new Error("Invalid router prompt, duplicate ID or unknown target skill");

  const files = new Map<string, RunPlanItem>();
  for (const item of input.plan) {
    const file = resultFileName(item.promptId, item.modelId, item.rep);
    if (!byId.has(item.promptId) || file.includes("/") || file.includes("\\") || files.has(file)) {
      throw new Error(`Invalid or duplicate router result filename: ${file}`);
    }
    files.set(file, item);
  }
  // Bind the actual in-memory prompt inputs, including uncommitted description edits.
  const sha = createHash("sha256").update(JSON.stringify({
    protocol: "router-v2", maxAttempts: MAX_FORMAT_ATTEMPTS, ...input,
  })).digest("hex");
  return { sha, skillNames, byId, files };
}

export function createRunDirectory(root: string, name: string, fresh: boolean): string {
  const path = join(root, name);
  mkdirSync(root, { recursive: true });
  if (fresh) return mkdtempSync(`${path}-`);
  mkdirSync(path, { recursive: true });
  return path;
}

export function loadExistingResults(runDir: string, sweep: ReturnType<typeof prepareSweep>): Map<string, RouterRunRecord> {
  const map = new Map<string, RouterRunRecord>();
  for (const entry of readdirSync(runDir)) {
    if (entry === "summary.json" || !entry.endsWith(".json")) continue;
    const item = sweep.files.get(entry);
    // The report renderer scans all JSONs. Refuse a mixed directory before any calls.
    if (!item) throw new Error(`Off-plan result ${entry}. Use --no-resume for a fresh directory.`);
    const text = readFileSync(join(runDir, entry), "utf-8");
    let record: RouterRunRecord;
    try {
      record = JSON.parse(text);
    } catch {
      continue; // A partial file is pending work.
    }
    if (
      !record || record.sweep_sha !== sweep.sha || record.prompt_id !== item.promptId ||
      record.model_id !== item.modelId || record.rep !== item.rep || record.shuffle_seed !== item.shuffleSeed ||
      !Number.isInteger(record.attempts) || !record.attempts || record.attempts < 1 ||
      record.attempts > MAX_FORMAT_ATTEMPTS || typeof record.raw_text !== "string" ||
      !Number.isInteger(record.duration_ms) || record.duration_ms === undefined || record.duration_ms < 0
    ) continue;
    const expected = sweep.byId.get(item.promptId)!.expected_primary_skill;
    const score = gradeRanking(record.raw_text, expected, sweep.skillNames);
    if (record.status === "finished" && score &&
      record.predicted_primary === score.predicted_primary &&
      JSON.stringify(record.predicted_top3) === JSON.stringify(score.predicted_top3) &&
      record.top1_correct === score.top1_correct && record.top3_correct === score.top3_correct
    ) map.set(entry, record);
    // Keep exhausted format failures in the sample. Resuming must not select
    // for compliant output by giving these cases additional attempts.
    if (record.status === "format_failure" && !score && record.attempts === MAX_FORMAT_ATTEMPTS &&
      record.predicted_primary === undefined && record.predicted_top3 === undefined &&
      record.top1_correct === undefined && record.top3_correct === undefined
    ) map.set(entry, record);
  }
  return map;
}

function formatDuration(ms: number): string {
  if (!Number.isFinite(ms) || ms < 0) return "unknown";
  const totalSec = Math.round(ms / 1000);
  const h = Math.floor(totalSec / 3600);
  const m = Math.floor((totalSec % 3600) / 60);
  const s = totalSec % 60;
  if (h > 0) return `${h}h${m.toString().padStart(2, "0")}m`;
  if (m > 0) return `${m}m${s.toString().padStart(2, "0")}s`;
  return `${s}s`;
}

export function summarize(results: RouterRunRecord[], prompts: RouterPrompt[]): Record<string, unknown> {
  const perModel: Record<string, { total: number; finished: number; format_failures: number; top1: number; top3: number }> = Object.create(null);
  for (const r of results) {
    const bucket = perModel[r.model_id] ?? { total: 0, finished: 0, format_failures: 0, top1: 0, top3: 0 };
    bucket.total += 1;
    if (r.status === "format_failure") bucket.format_failures += 1;
    if (r.status === "finished") {
      bucket.finished += 1;
      if (r.top1_correct) bucket.top1 += 1;
      if (r.top3_correct) bucket.top3 += 1;
    }
    perModel[r.model_id] = bucket;
  }
  const summary: Record<string, unknown> = Object.create(null);
  for (const [model, b] of Object.entries(perModel)) {
    summary[model] = {
      total: b.total,
      finished: b.finished,
      format_failure_rate: Number((b.format_failures / b.total).toFixed(4)),
      top1_accuracy: Number((b.top1 / b.total).toFixed(4)),
      top3_accuracy: Number((b.top3 / b.total).toFixed(4)),
      top1_accuracy_finished: b.finished ? Number((b.top1 / b.finished).toFixed(4)) : null,
      top3_accuracy_finished: b.finished ? Number((b.top3 / b.finished).toFixed(4)) : null,
    };
  }
  summary["promptCount"] = prompts.length;
  return summary;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  main()
    .then((code) => process.exit(code))
    .catch((error) => {
      console.error(error);
      process.exit(2);
    });
}
