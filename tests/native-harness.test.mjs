import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { inspectDiffForTampering } from "../scripts/anti-tampering.mjs";
import { classifyFailureBottleneck, compareSingleVariable, runEvalSuite } from "../scripts/eval-harness.mjs";
import { writeCompactionSnapshot } from "../scripts/hooks/pre-compact.mjs";
import {
  checkForbiddenPath,
  evaluatePreToolUse,
  formatProviderPreToolOutput,
  isSafeWorkspaceTmpCleanup,
} from "../scripts/hooks/pre-tool-use.mjs";
import { checkMultiBudget, offloadLargeOutput } from "../scripts/hooks/post-tool-use.mjs";
import {
  acquireSessionLock,
  appendOtelSpan,
  checkCwdBoundary,
  checkSessionRbac,
  loadSessionCheckpoint,
  promoteToSharedMemory,
  redactSecrets,
  releaseSessionLock,
  saveSessionCheckpoint,
  writeRequestBrief,
} from "../scripts/hooks/session-runtime.mjs";
import { cleanupWorkspaceTmp, evaluateBoundedStop, nextEscalationTier } from "../scripts/hooks/stop-self-heal.mjs";
import {
  checkForbiddenLayout,
  checkForeignScripts,
  lintAtomicTasksMarkdown,
} from "../scripts/verify-fast.mjs";

const REPO_ROOT = path.resolve(import.meta.dirname, "..");

test("checkForbiddenLayout catches .agent/, GEMINI.md, .workspace-tmp/, and temp filenames", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "layout-test-"));
  try {
    fs.mkdirSync(path.join(dir, ".agent"), { recursive: true });
    fs.mkdirSync(path.join(dir, ".workspace-tmp/s1"), { recursive: true });
    fs.writeFileSync(path.join(dir, "GEMINI.md"), "# bad\n", "utf8");
    fs.writeFileSync(path.join(dir, "tmp_scratch.txt"), "x\n", "utf8");
    const v = checkForbiddenLayout(dir);
    assert.ok(v.some((m) => m.includes("FORBIDDEN_DIR: .agent")));
    assert.ok(v.some((m) => m.includes("LEFTOVER_TMP_DIR")));
    assert.ok(v.some((m) => m.includes("FORBIDDEN_FILE: GEMINI.md")));
    assert.ok(v.some((m) => m.includes("TEMP_FILENAME")));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test("checkForeignScripts detects .py and .sh files", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "foreign-test-"));
  try {
    fs.writeFileSync(path.join(dir, "helper.py"), "print(1)\n", "utf8");
    fs.writeFileSync(path.join(dir, "run.sh"), "echo 1\n", "utf8");
    fs.writeFileSync(path.join(dir, "native.mjs"), "console.log(1);\n", "utf8");
    const v = checkForeignScripts(dir);
    assert.equal(v.length, 2);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test("PreToolUse enforces 3-tier OWASP/NIST policy across Claude, Antigravity, and Codex payloads", () => {
  assert.equal(checkForbiddenPath(".agent/rules/x.md") !== null, true);
  assert.equal(checkForbiddenPath("AGENTS.md"), null);

  // Hard Deny: secrets
  const sec = evaluatePreToolUse({ toolName: "read_file", toolInput: { Path: ".env.production" } });
  assert.equal(sec.decision, "deny");
  assert.equal(sec.exitCode, 2);

  // Allow .env.example
  const ex = evaluatePreToolUse({ toolName: "read_file", toolInput: { Path: ".env.example" } });
  assert.equal(ex.decision, "allow");

  // Hard Deny: destructive rm -rf /
  const rm = evaluatePreToolUse({ tool_name: "Bash", tool_input: { command: "rm -rf /" } });
  assert.equal(rm.decision, "deny");
  assert.equal(rm.exitCode, 2);

  // Allow safe standalone .workspace-tmp cleanup ONLY
  const tmpClean = evaluatePreToolUse({
    toolCall: { name: "run_command", args: { CommandLine: "rm -rf .workspace-tmp/session-1" } },
  });
  assert.equal(tmpClean.decision, "allow");
  assert.equal(isSafeWorkspaceTmpCleanup("Remove-Item -Recurse -Force .workspace-tmp/s1"), true);

  // Red-team counterexamples: destructive commands mentioning .workspace-tmp MUST be Hard Denied (exit 2)
  for (const maliciousCmd of [
    "rm -rf / .workspace-tmp",
    "rm -rf .git .workspace-tmp",
    "rm -rf /; echo .workspace-tmp",
    "Remove-Item -Recurse -Force C:\\Windows; echo .workspace-tmp",
  ]) {
    const blocked = evaluatePreToolUse({ tool_name: "Bash", tool_input: { command: maliciousCmd } });
    assert.equal(blocked.decision, "deny", `Expected deny for: ${maliciousCmd}`);
    assert.equal(blocked.exitCode, 2);
  }

  // R11 Hard Deny: ref deletion via git push (--delete, :ref, --prune)
  for (const refDelCmd of [
    "git push origin --delete feat/demo",
    "git push origin :feat/demo",
    "git push origin --prune",
  ]) {
    const refRes = evaluatePreToolUse({ tool_name: "Bash", tool_input: { command: refDelCmd } });
    assert.equal(refRes.decision, "deny", `Expected R11 deny for: ${refDelCmd}`);
    assert.equal(refRes.rule, "git-ref-delete");
    assert.equal(refRes.exitCode, 2);
  }

  // Provider-specific PreToolUse output contracts:
  // - Antigravity exits 0 with single valid JSON on deny/force_ask (preventing fail-open / double-JSON fallback)
  // - Claude exits 2 on deny, 0 on ask with hookSpecificOutput
  // - Codex fails closed with exit 2 + hookSpecificOutput deny on BOTH deny and ask
  const agyDeny = formatProviderPreToolOutput("antigravity", rm);
  assert.equal(agyDeny.exitCode, 0);
  assert.equal(agyDeny.payload.decision, "deny");
  const claudeDeny = formatProviderPreToolOutput("claude", rm);
  assert.equal(claudeDeny.exitCode, 2);
  assert.equal(claudeDeny.payload.hookSpecificOutput.permissionDecision, "deny");
  const codexDeny = formatProviderPreToolOutput("codex", rm);
  assert.equal(codexDeny.exitCode, 2);
  assert.equal(codexDeny.payload.hookSpecificOutput.permissionDecision, "deny");

  const tagHold = evaluatePreToolUse({ tool_name: "Bash", tool_input: { command: "git tag -d v1.0.0" } });
  assert.equal(tagHold.decision, "ask");
  const codexAsk = formatProviderPreToolOutput("codex", tagHold);
  assert.equal(codexAsk.exitCode, 2);
  assert.equal(codexAsk.payload.hookSpecificOutput.permissionDecision, "deny");
  const claudeAsk = formatProviderPreToolOutput("claude", tagHold);
  assert.equal(claudeAsk.exitCode, 0);
  assert.equal(claudeAsk.payload.hookSpecificOutput.permissionDecision, "ask");
  const agyAsk = formatProviderPreToolOutput("antigravity", tagHold);
  assert.equal(agyAsk.exitCode, 0);
  assert.equal(agyAsk.payload.decision, "force_ask");

  // Hard Deny: out-of-scope write when ACTIVE_TASK_ALLOWED_PATHS is set
  const oos = evaluatePreToolUse(
    { toolName: "edit_file", toolInput: { Path: "src-tauri/src/main.rs" } },
    { root: REPO_ROOT, env: { ACTIVE_TASK_ALLOWED_PATHS: "docs/**,scripts/**" } },
  );
  assert.equal(oos.decision, "deny");
  assert.equal(oos.exitCode, 2);

  // Tier 3 Hold: guardrail self-modification
  const selfMod = evaluatePreToolUse(
    { toolName: "edit_file", toolInput: { Path: "scripts/hooks/pre-tool-use.mjs" } },
    { root: REPO_ROOT, env: {} },
  );
  assert.equal(selfMod.decision, "ask");

  // Tier 3 Hold: bulk (>10) non-temp delete
  const bulk = evaluatePreToolUse({
    tool_name: "Bash",
    tool_input: { command: "rm a1 a2 a3 a4 a5 a6 a7 a8 a9 a10 a11" },
  });
  assert.equal(bulk.decision, "ask");

  // Tier 3 Hold: production mutation
  const prod = evaluatePreToolUse({ tool_name: "Bash", tool_input: { command: "kubectl apply -f prod.yaml" } });
  assert.equal(prod.decision, "ask");

  // Guarded Autonomous Merge: blocks when preconditions missing, allows when all 4 PASS
  const mergeDeny = evaluatePreToolUse(
    { tool_name: "Bash", tool_input: { command: "gh pr merge 52 --merge" } },
    { root: REPO_ROOT, env: { ENFORCE_GUARDED_MERGE_FILE: "1", GUARDED_MERGE_VERIFY_FAST: "PASS" } },
  );
  assert.equal(mergeDeny.decision, "deny");
  assert.equal(mergeDeny.exitCode, 2);

  const mergeOk = evaluatePreToolUse(
    { tool_name: "Bash", tool_input: { command: "gh pr merge 52 --merge" } },
    {
      root: REPO_ROOT,
      env: {
        ENFORCE_GUARDED_MERGE_FILE: "1",
        GUARDED_MERGE_VERIFY_FAST: "PASS",
        GUARDED_MERGE_EVALUATOR: "PASS",
        GUARDED_MERGE_REMOTE_CI: "PASS",
        GUARDED_MERGE_CONFLICTS: "0",
        GUARDED_MERGE_BASE_SYNCED: "1",
      },
    },
  );
  assert.equal(mergeOk.decision, "allow");
});

test("Bounded Stop hook caps retries at 2, aborts on identical failure hash with escalation, and deletes .workspace-tmp", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "stop-test-"));
  try {
    fs.mkdirSync(path.join(dir, ".workspace-tmp/s1"), { recursive: true });
    fs.writeFileSync(path.join(dir, ".workspace-tmp/s1/temp.log"), "hello", "utf8");

    const r1 = evaluateBoundedStop(dir, { session_id: "s1", tier: "implementation" }, () => ({ exitCode: 1, output: "err A" }));
    assert.equal(r1.action, "retry");
    assert.equal(r1.retryCount, 1);

    // Same failure fingerprint twice -> immediate abort + dynamic escalation to planning
    const r2 = evaluateBoundedStop(dir, { session_id: "s1", tier: "implementation" }, () => ({ exitCode: 1, output: "err A" }));
    assert.equal(r2.action, "abort");
    assert.equal(r2.escalateToTier, "planning");
    assert.equal(fs.existsSync(path.join(dir, ".workspace-tmp")), false);

    assert.equal(nextEscalationTier("fast"), "implementation");
    assert.equal(nextEscalationTier("planning"), "frontier");
    assert.equal(cleanupWorkspaceTmp(dir, "s1").remaining, false);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test("Session runtime: 9-scope memory RBAC, CWD guard, TTL stale lock reclaim, 1:N briefs, PreCompact, OTel spans, and offload", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "sess-test-"));
  try {
    assert.equal(checkSessionRbac("explorer", "writeMemory"), false);
    assert.equal(checkSessionRbac("curator", "writeMemory"), true);
    assert.equal(checkCwdBoundary(dir, "frontend/src/App.tsx"), true);
    assert.equal(checkCwdBoundary(dir, "../outside.txt"), false);
    const fakeGhToken = `${"ghp"}_${"123456789012345678901234567890123456"}`;
    assert.ok(redactSecrets(`token ${fakeGhToken}`).includes("[REDACTED_GH_TOKEN]"));

    const l1 = acquireSessionLock(dir, "s1", "cargo-build", 60);
    assert.equal(l1.acquired, true);
    const l2 = acquireSessionLock(dir, "s2", "cargo-build", 60);
    assert.equal(l2.acquired, false);
    assert.equal(releaseSessionLock(dir, "s1", "cargo-build"), true);

    saveSessionCheckpoint(dir, "s1", { branch: "feat/x", decisions: ["d1"] });
    assert.equal(loadSessionCheckpoint(dir, "s1").branch, "feat/x");

    const b1 = writeRequestBrief(dir, "s1", { goal: "First request" });
    const b2 = writeRequestBrief(dir, "s1", { goal: "Second request" });
    assert.equal(b1.briefId, "RB-0001");
    assert.equal(b2.briefId, "RB-0002");

    const snap = writeCompactionSnapshot(dir, "s1", { contextRatio: 0.82 });
    assert.ok(snap.content.includes("## 1. Initial Constraints"));
    assert.ok(snap.content.includes("## 5. Active Request Brief"));
    assert.ok(snap.content.includes("RB-0002.md"));

    const span = appendOtelSpan(dir, "s1", { operation: "execute_tool", toolName: "verify-fast" });
    assert.equal(span["gen_ai.operation.name"], "execute_tool");

    assert.throws(() => promoteToSharedMemory(dir, "s1", "explorer", { summary: "x" }));
    const memPath = promoteToSharedMemory(dir, "s1", "curator", { scope: "facts", summary: "verified fact" });
    assert.ok(fs.existsSync(memPath));

    const off = offloadLargeOutput(dir, "s1", "x".repeat(40000), 1024);
    assert.equal(off.offloaded, true);
    assert.ok(fs.existsSync(off.filePath));
    cleanupWorkspaceTmp(dir, "s1");
    assert.equal(fs.existsSync(path.join(dir, ".workspace-tmp")), false);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test("Multi-budget, atomic tasks linter, Anti-Tampering, and 22-task Continuous Eval suite", () => {
  const exceeded = checkMultiBudget({ steps: 200, wallTimeSec: 10, tokens: 100, costUsd: 1 }, { max_steps: 150 });
  assert.equal(exceeded.length, 1);

  const validTask = [
    "## Task T1",
    "- Status: pending",
    "- Risk Tier: Tier 1",
    "- Depends On: none",
    "- Design Ref: docs/03.specs/0010-demo/design.md#s1",
    "- Context Inputs: AGENTS.md",
    "- Allowed Touch Paths: scripts/verify-fast.mjs",
    "- Deterministic Verify Command: npm run verify:fast",
    "- Done Criteria: exit 0",
  ].join("\n");
  assert.equal(lintAtomicTasksMarkdown("tasks.md", validTask).length, 0);
  assert.ok(lintAtomicTasksMarkdown("tasks.md", validTask.replace("scripts/verify-fast.mjs", "**/*")).length > 0);

  const syntheticSkip = `${"test"}.${"skip"}('x', () => {})`;
  const tampered = inspectDiffForTampering(
    `+++ b/scripts/foo.py\n+print(1)\n+++ b/frontend/tests/sample.test.ts\n+${syntheticSkip}\n`,
  );
  assert.equal(tampered.length, 2);

  assert.equal(classifyFailureBottleneck("[BLOCKED: secrets-access]"), "permission");
  assert.equal(classifyFailureBottleneck("ENOENT tool missing"), "tool");
  const cmp = compareSingleVariable({ changed_variable: "prompt", pass_rate: 0.9 }, { changed_variable: "prompt", pass_rate: 1.0 });
  assert.equal(cmp.regression, false);

  const suite = runEvalSuite(REPO_ROOT);
  assert.equal(suite.total, 22);
  assert.equal(suite.failed, 0);
});
