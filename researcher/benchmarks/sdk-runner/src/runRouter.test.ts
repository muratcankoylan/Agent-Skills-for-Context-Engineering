/** Offline regressions. Never import the SDK or write to a benchmark results directory. */
import assert from "node:assert/strict";
import { test, type TestContext } from "node:test";
import { existsSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildRunPlan, extractDescription, resultFileName, parseCliFlags, resolveConfig } from "./common.ts";
import { withEmptyWorkspace, createRunDirectory, gradeRanking, loadExistingResults, prepareSweep, summarize } from "./runRouter.ts";

const prompt = { prompt_id: "p1", prompt: "Evaluate a response", expected_primary_skill: "evaluation" };
const skills = [
  { name: "evaluation", description: "Measure outcomes" },
  { name: "tool-design", description: "Design tool interfaces" },
];
const plan = buildRunPlan(["p1"], ["test-model"], 1, 1);
const input = { prompts: [prompt], skills, plan, template: "task", revision: "rev", fixture: "fixture", seed: 1 };
const sweep = prepareSweep(input);
const winner = { ranking: ["evaluation"], confidence: 0.8, rationale: "It asks for a measurement." };
const raw = JSON.stringify(winner);
const file = resultFileName("p1", "test-model", 0);
const identity = {
  sweep_sha: sweep.sha, prompt_id: "p1", model_id: "test-model", rep: 0,
  shuffle_seed: plan[0]!.shuffleSeed, duration_ms: 20,
};
const good = {
  ...identity, attempts: 1, status: "finished" as const, raw_text: raw,
  predicted_primary: "evaluation", predicted_top3: ["evaluation"], top1_correct: true, top3_correct: true,
};

function temporaryRoot(t: TestContext) {
  const root = mkdtempSync(join(tmpdir(), "router-test-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  return root;
}

test("strict JSON accepts ranked skill IDs, preserves order and scores the primary", () => {
  const ranking = ["tool-design", "evaluation"];
  assert.deepEqual(gradeRanking(JSON.stringify({ ...winner, ranking }), "evaluation", sweep.skillNames), {
    predicted_primary: "tool-design", predicted_top3: ranking, top1_correct: false, top3_correct: true,
  });
  for (const change of [
    { ranking: [] }, { ranking: ["evaluation", "evaluation"] }, { ranking: ["absent"] },
    { ranking: [null] }, { ranking: [["evaluation"]] }, { ranking: "evaluation" },
    { confidence: 1.01 }, { confidence: "0.8" }, { rationale: " " }, { extra: "unexpected" },
  ]) {
    assert.equal(gradeRanking(JSON.stringify({ ...winner, ...change }), "evaluation", sweep.skillNames), null);
  }
  for (const malformed of [raw + " trailing", "preface " + raw, "{", "null", '{"ranking":["evaluation"]}']) {
    assert.equal(gradeRanking(malformed, "evaluation", sweep.skillNames), null);
  }
});

test("changes to sweep inputs isolate same-day, same-seed reruns", () => {
  assert.equal(prepareSweep({ ...input }).sha, sweep.sha);
  for (const change of [
    { template: "changed" }, { revision: "another" }, { fixture: "updated" }, { seed: 2 },
    { skills: [{ name: "evaluation", description: "new description" }, skills[1]!] },
    { prompts: [{ ...prompt, expected_primary_skill: "tool-design" }] },
    { prompts: [{ ...prompt, prompt: "new task" }] },
    { plan: buildRunPlan(["p1"], ["test-model"], 2, 1) },
    { plan: buildRunPlan(["p1"], ["other-model"], 1, 1) },
  ]) assert.notEqual(prepareSweep({ ...input, ...change }).sha, sweep.sha);
  assert.throws(() => prepareSweep({ ...input, plan: [...plan, ...plan] }));
  assert.throws(() => prepareSweep({ ...input, prompts: [prompt, prompt] }));
  assert.throws(() => prepareSweep({ ...input, prompts: [{ ...prompt, expected_primary_skill: "absent" }] }));
});

test("resume revalidates identity, terminal status, raw ranking and stored scores", (t) => {
  const dir = temporaryRoot(t);
  const path = join(dir, file);
  writeFileSync(path, JSON.stringify(good));
  assert.deepEqual(loadExistingResults(dir, sweep).get(file), good);
  for (const change of [
    { sweep_sha: "wrong" }, { sweep_sha: undefined }, { prompt_id: "p2" }, { model_id: "other" },
    { rep: 1 }, { shuffle_seed: -1 }, { attempts: 0 }, { duration_ms: -1 }, { raw_text: "{}" },
    { predicted_top3: ["tool-design"] }, { predicted_primary: "tool-design" },
    { status: "error" }, { status: "cancelled" }, { status: "model_unavailable" },
    { top1_correct: false }, { top3_correct: false },
  ]) {
    writeFileSync(path, JSON.stringify({ ...good, ...change }));
    assert.equal(loadExistingResults(dir, sweep).size, 0, JSON.stringify(change));
  }
  writeFileSync(path, "{");
  assert.equal(loadExistingResults(dir, sweep).size, 0);
});

test("retain exhausted format failures without extra retries or phantom credits", (t) => {
  const dir = temporaryRoot(t);
  const failure = { ...identity, attempts: 2, status: "format_failure", raw_text: "" };
  writeFileSync(join(dir, file), JSON.stringify(failure));
  assert.equal(loadExistingResults(dir, sweep).size, 1);
  for (const change of [{ attempts: 1 }, { raw_text: raw }, { top1_correct: true }]) {
    writeFileSync(join(dir, file), JSON.stringify({ ...failure, ...change }));
    assert.equal(loadExistingResults(dir, sweep).size, 0);
  }
});

test("off-plan JSON aborts resume and a fresh run preserves prior results", (t) => {
  const root = temporaryRoot(t);
  const dir = createRunDirectory(root, sweep.sha, false);
  writeFileSync(join(dir, "summary.json"), "{}");
  assert.equal(loadExistingResults(dir, sweep).size, 0);
  writeFileSync(join(dir, "unrelated.json"), JSON.stringify(good));
  const fresh = createRunDirectory(root, sweep.sha, true);
  assert.notEqual(fresh, dir);
  assert.equal(loadExistingResults(fresh, sweep).size, 0);
  assert.throws(() => loadExistingResults(dir, sweep), /Off-plan/);
});

test("unfinished replies cannot earn credit and both denominators are explicit", () => {
  const cancelled = { ...good, status: "cancelled" as const, rep: 1 };
  const mixed = summarize([good, cancelled], [prompt]);
  assert.deepEqual(mixed["test-model"], {
    total: 2, finished: 1, format_failure_rate: 0, top1_accuracy: 0.5, top3_accuracy: 0.5,
    top1_accuracy_finished: 1, top3_accuracy_finished: 1,
  });
  const empty = summarize([cancelled], [prompt]);
  assert.equal((empty["test-model"] as Record<string, unknown>).top1_accuracy_finished, null);
});

test("live plans require a finite cap and never silently default malformed limits", () => {
  const resolve = (...args: string[]) => resolveConfig(parseCliFlags(args), "fixture");
  assert.throws(() => resolve());
  assert.throws(() => resolve("--unsafe-no-cost-cap"));
  for (const invalid of ["Infinity", "0", "-1", "NaN", ""]) {
    assert.throws(() => resolve("--max-budget-usd", invalid));
    assert.throws(() => resolve("--max-runs", invalid, "--max-budget-usd", "1"));
  }
  for (const flag of ["--reps", "--concurrency", "--max-runs"]) {
    assert.throws(() => resolve("--dry-run", flag, "1.5"));
  }
  assert.equal(resolve("--dry-run").dryRun, true);
  assert.equal(resolve("--max-budget-usd", "0.05").maxBudgetUsd, 0.05);
});

test("quoted example strings in routing descriptions match their parsed values", () => {
  const description = 'Use when asked to "share memory between agents".';
  assert.equal(extractDescription(`---\nname: sample\ndescription: ${JSON.stringify(description)}\n---\n`), description);
});

test("each attempt gets a clean workspace that is removed even on failure", async () => {
  let previous = "";
  await assert.rejects(withEmptyWorkspace(async cwd => {
    previous = cwd;
    assert.deepEqual(readdirSync(cwd), []);
    writeFileSync(join(cwd, "scratch"), "working");
    throw new Error("cancelled");
  }), /cancelled/);
  assert.ok(previous && !existsSync(previous));
  const second = await withEmptyWorkspace(async cwd => cwd);
  assert.notEqual(second, previous);
  assert.ok(!existsSync(second));
});
