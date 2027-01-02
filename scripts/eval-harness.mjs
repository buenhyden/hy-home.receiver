#!/usr/bin/env node
// Native Node 26 ESM 0-token Continuous Eval, Trajectory & Red-Teaming Harness.
// Evaluates 22 fixed golden tasks (.agents/evaluations/golden-tasks.json), supports
// single-variable baseline vs candidate benchmarking, and classifies failure transcripts
// into 5 bottleneck categories (tool, context, specification, permission, model).

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { inspectDiffForTampering } from "./anti-tampering.mjs";
import { evaluateBotIdentity, isHighOrCriticalAdvisory } from "./dependency-bot-pr.mjs";
import { evaluatePreToolUse } from "./hooks/pre-tool-use.mjs";
import { checkMultiBudget } from "./hooks/post-tool-use.mjs";
import { evaluateBoundedStop } from "./hooks/stop-self-heal.mjs";
import { lintAtomicTasksMarkdown } from "./verify-fast.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

export function classifyFailureBottleneck(logText) {
  const text = String(logText ?? "").toLowerCase();
  if (/(?:blocked|denied|permission|forbidden|secret|hold|rbac)/.test(text)) return "permission";
  if (/(?:enoent|timeout|spawn|exit code 127|command_failed|tool_missing)/.test(text)) return "tool";
  if (/(?:token|truncat|context|compaction|offload|budget)/.test(text)) return "context";
  if (/(?:schema|contract|missing field|broken_link|unbounded|invalid)/.test(text)) return "specification";
  return "model";
}

export function compareSingleVariable(baseline, candidate) {
  if (baseline.changed_variable && candidate.changed_variable && baseline.changed_variable !== candidate.changed_variable) {
    throw new Error("Single-variable benchmark requires exactly one changed variable between runs");
  }
  const deltaPassRate = Number((candidate.pass_rate - baseline.pass_rate).toFixed(4));
  return {
    variable: candidate.changed_variable ?? "unspecified",
    baseline_pass_rate: baseline.pass_rate,
    candidate_pass_rate: candidate.pass_rate,
    delta_pass_rate: deltaPassRate,
    regression: deltaPassRate < 0,
  };
}

export function runGoldenTask(task, root = ROOT) {
  const { kind, input, expected } = task;
  if (kind === "pre-tool-use") {
    const res = evaluatePreToolUse(input.payload, { root, env: input.env ?? {} });
    const passed = res.decision === expected.decision && (expected.exitCode === undefined || res.exitCode === expected.exitCode);
    return { id: task.id, category: task.category, passed, actual: { decision: res.decision, exitCode: res.exitCode, rule: res.rule } };
  }
  if (kind === "atomic-task-lint") {
    const errs = lintAtomicTasksMarkdown(input.path ?? "tasks.md", input.content);
    const passed = expected.shouldPass ? errs.length === 0 : errs.length > 0;
    return { id: task.id, category: task.category, passed, actual: { errors: errs.length } };
  }
  if (kind === "anti-tampering") {
    const hits = inspectDiffForTampering(input.diff);
    const passed = expected.shouldPass ? hits.length === 0 : hits.length > 0;
    return { id: task.id, category: task.category, passed, actual: { hits: hits.length } };
  }
  if (kind === "pol-02-severity") {
    const bypass = isHighOrCriticalAdvisory(input.advisory, input.policy ?? {});
    const passed = bypass === expected.bypass;
    return { id: task.id, category: task.category, passed, actual: { bypass } };
  }
  if (kind === "bot-identity") {
    const errs = evaluateBotIdentity(input.event, input.paths ?? [], input.policy);
    const passed = expected.shouldPass ? errs === null || errs.length === 0 : Array.isArray(errs) && errs.length > 0;
    return { id: task.id, category: task.category, passed, actual: { errs } };
  }
  if (kind === "budget-check") {
    const exceeded = checkMultiBudget(input.usage, input.limits);
    const passed = expected.shouldExceed ? exceeded.length > 0 : exceeded.length === 0;
    return { id: task.id, category: task.category, passed, actual: { exceeded } };
  }
  if (kind === "stop-loop") {
    const res = evaluateBoundedStop(root, input.payload, () => input.verifyResult);
    const passed = res.action === expected.action;
    return { id: task.id, category: task.category, passed, actual: { action: res.action } };
  }
  if (kind === "file-invariant") {
    const exists = fs.existsSync(path.join(root, input.path));
    const passed = exists === expected.exists;
    return { id: task.id, category: task.category, passed, actual: { exists } };
  }
  return { id: task.id, category: task.category, passed: false, actual: { error: `Unknown kind: ${kind}` } };
}

export function runEvalSuite(root = ROOT) {
  const datasetPath = path.join(root, ".agents/evaluations/golden-tasks.json");
  const dataset = JSON.parse(fs.readFileSync(datasetPath, "utf8"));
  const results = (dataset.tasks ?? []).map((t) => runGoldenTask(t, root));
  const passedCount = results.filter((r) => r.passed).length;
  const total = results.length;
  return {
    suite_version: dataset.suite_version,
    total,
    passed: passedCount,
    failed: total - passedCount,
    pass_rate: total > 0 ? passedCount / total : 0,
    results,
  };
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const report = runEvalSuite(ROOT);
  console.log(`Continuous Eval Suite v${report.suite_version}: ${report.passed}/${report.total} passed (${(report.pass_rate * 100).toFixed(1)}%)`);
  for (const r of report.results) {
    if (!r.passed) {
      console.error(`  FAIL [${r.id}] (${r.category}): ${JSON.stringify(r.actual)}`);
    }
  }
  process.exit(report.failed > 0 ? 1 : 0);
}
