#!/usr/bin/env node
// Unified 3-provider native Node 26 ESM Bounded Stop Self-Healing & Temp-Cleanup Hook.
// Enforces:
// 1. Infinite-loop guard (stop_hook_active / continuationActive -> allow immediately)
// 2. Max 2 bounded self-healing retries
// 3. Identical failure SHA-256 fingerprint oscillation abort + next-tier dynamic escalation (#17)
// 4. Reward-hacking AST/diff tampering block via inspectDiffForTampering (#17)
// 5. Bounded <=15s changed-scope verify-fast execution
// 6. Complete deletion of canonical .workspace-tmp/{session-id}/ (and empty .workspace-tmp/) on stop (#13).

import { execFileSync, spawnSync } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { inspectDiffForTampering } from "../anti-tampering.mjs";
import { atomicWriteFileSync, resolveCanonicalRoot } from "../lib/runtime-root.mjs";
import { appendOtelSpan, ensureRuntimeLayout, sanitizeId } from "./session-runtime.mjs";

const MAX_RETRIES = 2;
const VERIFY_TIMEOUT_MS = 15000;
const TIER_ORDER = ["fast", "implementation", "planning", "frontier"];

export function cleanupWorkspaceTmp(root, sessionId = null) {
  const canonicalRoot = resolveCanonicalRoot(root);
  const tmpRoot = path.join(canonicalRoot, ".workspace-tmp");
  if (!fs.existsSync(tmpRoot)) return { removed: false, remaining: false };
  if (sessionId) {
    const sessTmp = path.join(tmpRoot, sanitizeId(sessionId));
    if (fs.existsSync(sessTmp)) fs.rmSync(sessTmp, { recursive: true, force: true });
    const left = fs.readdirSync(tmpRoot);
    if (left.length === 0) fs.rmSync(tmpRoot, { recursive: true, force: true });
  } else {
    fs.rmSync(tmpRoot, { recursive: true, force: true });
  }
  return { removed: true, remaining: fs.existsSync(tmpRoot) };
}

export function nextEscalationTier(currentTier = "implementation") {
  const idx = TIER_ORDER.indexOf(currentTier);
  if (idx === -1 || idx >= TIER_ORDER.length - 1) return "frontier";
  return TIER_ORDER[idx + 1];
}

function readWorkingTreeDiff(root) {
  try {
    return execFileSync("git", ["-c", "safe.directory=*", "diff", "--unified=0", "HEAD"], {
      cwd: root,
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
      timeout: 5000,
      maxBuffer: 16 * 1024 * 1024,
    });
  } catch {
    return "";
  }
}

export function evaluateBoundedStop(root, payload, runVerify = null, getDiff = null) {
  const sessionId = sanitizeId(payload?.session_id ?? payload?.sessionId ?? payload?.conversationId ?? "default");
  const provider = payload?.provider ?? "antigravity";

  // 1. Infinite-loop guard
  if (payload?.stop_hook_active === true || payload?.continuationActive === true) {
    cleanupWorkspaceTmp(root, sessionId);
    return { action: "allow", reason: "stop_hook_active guard triggered; stopping cleanly." };
  }

  const { sessRoot } = ensureRuntimeLayout(root, sessionId);
  const stateFile = path.join(sessRoot, "stop-loop-state.json");
  let state = { retries: 0, lastFailureHash: null, currentTier: payload?.tier ?? "implementation" };
  if (fs.existsSync(stateFile)) {
    try {
      state = { ...state, ...JSON.parse(fs.readFileSync(stateFile, "utf8")) };
    } catch {
      // reset corrupt state
    }
  }

  // 2. Reward-hacking anti-tampering guard (#17)
  const diffText = typeof getDiff === "function" ? getDiff() : payload?.diffText ?? readWorkingTreeDiff(root);
  if (diffText) {
    const tamperHits = inspectDiffForTampering(diffText);
    if (tamperHits.length > 0) {
      cleanupWorkspaceTmp(root, sessionId);
      return {
        action: "abort",
        tamperingDetected: true,
        violations: tamperHits,
        escalateToTier: nextEscalationTier(state.currentTier),
        reason: `Reward-hacking detected (${tamperHits.length} tampering indicator(s): ${tamperHits.map((h) => `${h.file}[${h.rule}]`).join(", ")}); remove suppressions/skips instead of silencing checks (#17).`,
      };
    }
  }

  // 3. Run bounded <=15s changed-scope verify-fast
  const runner =
    runVerify ??
    (() => {
      const proc = spawnSync(process.execPath, [path.join(root, "scripts/verify-fast.mjs"), "--changed"], {
        cwd: root,
        encoding: "utf8",
        timeout: VERIFY_TIMEOUT_MS,
      });
      return {
        exitCode: proc.status ?? 1,
        output: `${proc.stdout ?? ""}\n${proc.stderr ?? ""}`.trim(),
      };
    });

  const started = Date.now();
  const res = runner();
  const durationMs = Date.now() - started;

  appendOtelSpan(root, sessionId, {
    operation: "execute_tool",
    provider,
    toolName: "stop-verify-fast",
    durationMs,
    exitCode: res.exitCode,
    retryCount: state.retries,
    status: res.exitCode === 0 ? "ok" : "error",
  });

  if (res.exitCode === 0) {
    if (fs.existsSync(stateFile)) fs.unlinkSync(stateFile);
    cleanupWorkspaceTmp(root, sessionId);
    return { action: "allow", reason: "Bounded verify:fast PASS; .workspace-tmp cleaned." };
  }

  const failureHash = crypto.createHash("sha256").update(res.output || `exit:${res.exitCode}`).digest("hex").slice(0, 16);

  // 4. Identical failure fingerprint oscillation abort + dynamic model escalation (#17)
  if (state.lastFailureHash && state.lastFailureHash === failureHash) {
    const escalatedTier = nextEscalationTier(state.currentTier);
    cleanupWorkspaceTmp(root, sessionId);
    return {
      action: "abort",
      oscillationDetected: true,
      escalateToTier: escalatedTier,
      failureHash,
      reason: `Identical failure fingerprint (${failureHash}) repeated twice (oscillation); aborting self-heal loop and escalating to '${escalatedTier}' tier.`,
    };
  }

  // 5. Max retry cap (2)
  if (state.retries >= MAX_RETRIES) {
    cleanupWorkspaceTmp(root, sessionId);
    return {
      action: "abort",
      escalateToTier: nextEscalationTier(state.currentTier),
      failureHash,
      reason: `Max self-heal retries (${MAX_RETRIES}) reached; stopping cleanly with failure report.`,
    };
  }

  state.retries += 1;
  state.lastFailureHash = failureHash;
  atomicWriteFileSync(stateFile, `${JSON.stringify(state, null, 2)}\n`, "utf8");
  return {
    action: "retry",
    retryCount: state.retries,
    failureHash,
    reason: `Self-heal attempt ${state.retries}/${MAX_RETRIES}: fix verify:fast failure (${failureHash}) and re-run.`,
    output: res.output.slice(0, 1500),
  };
}

async function readStdin() {
  if (process.stdin.isTTY) return "";
  const chunks = [];
  for await (const chunk of process.stdin) chunks.push(chunk);
  return Buffer.concat(chunks).toString("utf8");
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
  const args = process.argv.slice(2);
  const cleanupOnly = args.includes("--cleanup-only");
  let payload = {};
  try {
    const raw = await readStdin();
    if (raw.trim()) payload = JSON.parse(raw);
  } catch {
    payload = {};
  }
  const sessionId = payload.session_id ?? payload.sessionId ?? payload.conversationId ?? "default";
  if (cleanupOnly) {
    cleanupWorkspaceTmp(root, sessionId);
    console.log(JSON.stringify({ decision: "allow", tmp_cleaned: true }));
    process.exit(0);
  }
  const result = evaluateBoundedStop(root, payload);
  console.log(JSON.stringify(result));
}
