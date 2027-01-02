#!/usr/bin/env node
// Unified 3-provider native Node 26 ESM PostToolUse hook (#13 canonical root, #22 Fail-Safe + Stop gate):
// 1. Logs OTel gen_ai.* execute_tool span into canonical .workspace-sessions/{session-id}/traces.jsonl
// 2. Checks 4-axis multi-budget limits (steps, wall_time_sec, tokens, usd)
// 3. Offloads oversized outputs (>32KB) into canonical .workspace-tmp/{session-id}/
// 4. Runs fail-safe format advisory (or opt-in AUTO_FORMAT=1 oxfmt / cargo fmt with 3s timeout; errors warn, never crash).

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { normalizeRel } from "../lib/policy-constants.mjs";
import { resolveCanonicalRoot } from "../lib/runtime-root.mjs";
import { extractToolRequest } from "./pre-tool-use.mjs";
import { appendOtelSpan, sanitizeId } from "./session-runtime.mjs";

const FORMAT_TIMEOUT_MS = 3000;

export function checkMultiBudget(usage, limits) {
  const exceeded = [];
  if (limits.max_steps && usage.steps > limits.max_steps) exceeded.push(`steps ${usage.steps} > ${limits.max_steps}`);
  if (limits.max_wall_time_sec && usage.wallTimeSec > limits.max_wall_time_sec) {
    exceeded.push(`wall_time_sec ${usage.wallTimeSec} > ${limits.max_wall_time_sec}`);
  }
  if (limits.max_tokens && usage.tokens > limits.max_tokens) {
    exceeded.push(`tokens ${usage.tokens} > ${limits.max_tokens}`);
  }
  if (limits.max_cost_usd && usage.costUsd > limits.max_cost_usd) {
    exceeded.push(`cost_usd ${usage.costUsd} > ${limits.max_cost_usd}`);
  }
  return exceeded;
}

export function offloadLargeOutput(root, sessionId, outputText, maxBytes = 32768) {
  const buf = Buffer.from(String(outputText ?? ""), "utf8");
  if (buf.length <= maxBytes) return { offloaded: false, summary: String(outputText ?? "") };
  const canonicalRoot = resolveCanonicalRoot(root);
  const tmpDir = path.join(canonicalRoot, ".workspace-tmp", sanitizeId(sessionId));
  fs.mkdirSync(tmpDir, { recursive: true });
  const filePath = path.join(tmpDir, `offload-${Date.now()}.txt`);
  fs.writeFileSync(filePath, buf);
  const head = buf.subarray(0, 1200).toString("utf8");
  const rel = normalizeRel(path.relative(canonicalRoot, filePath));
  return {
    offloaded: true,
    filePath,
    summary: `${head}\n... [truncated ${buf.length} bytes; full output offloaded to ${rel}; auto-deleted on Stop]`,
  };
}

export function formatAdviceForPath(root, rawPath, autoFormat = false, timeoutMs = FORMAT_TIMEOUT_MS) {
  if (!rawPath) return null;
  const rel = normalizeRel(path.isAbsolute(rawPath) ? path.relative(root, rawPath) : rawPath);
  if (rel.startsWith("frontend/") && /\.(?:ts|tsx|js|mjs|json|css|html)$/i.test(rel)) {
    if (autoFormat) {
      const oxfmt = path.join(root, "frontend/node_modules/oxfmt/bin/oxfmt");
      if (fs.existsSync(oxfmt)) {
        try {
          execFileSync(process.execPath, [oxfmt, "--write", rel.slice("frontend/".length)], {
            cwd: path.join(root, "frontend"),
            stdio: "ignore",
            timeout: timeoutMs,
          });
          return `Auto-formatted ${rel} via oxfmt.`;
        } catch (err) {
          // Fail-Safe (#22): warn and defer verification to Stop gate
          return `[WARN:fail-safe-format] oxfmt failed or timed out for ${rel} (${err?.code ?? err?.message ?? "error"}); verify at Stop gate.`;
        }
      }
    }
    return `Edited ${rel}: verify formatting with \`npm --prefix frontend run format\`.`;
  }
  if (/^(?:src-tauri|modules)\/.*\.rs$/i.test(rel)) {
    if (autoFormat) {
      try {
        execFileSync("cargo", ["fmt"], { cwd: path.join(root, "src-tauri"), stdio: "ignore", timeout: timeoutMs });
        return `Auto-formatted Rust workspace via cargo fmt.`;
      } catch (err) {
        return `[WARN:fail-safe-format] cargo fmt failed or timed out (${err?.code ?? err?.message ?? "error"}); verify at Stop gate.`;
      }
    }
    return `Edited ${rel}: verify formatting with \`cargo fmt --check\` in src-tauri.`;
  }
  return null;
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
  const providerIdx = args.indexOf("--provider");
  const provider = providerIdx !== -1 ? args[providerIdx + 1] : "antigravity";

  let payload = {};
  try {
    const raw = await readStdin();
    if (raw.trim()) payload = JSON.parse(raw);
  } catch {
    payload = {};
  }

  try {
    const sessionId = payload.session_id ?? payload.sessionId ?? payload.conversationId ?? "default";
    const { toolName, targetPath } = extractToolRequest(payload);
    appendOtelSpan(root, sessionId, {
      operation: "execute_tool",
      provider,
      toolName,
      durationMs: Number(payload.duration_ms ?? payload.durationMs ?? 0),
      exitCode: Number(payload.exit_code ?? payload.exitCode ?? 0),
      status: Number(payload.exit_code ?? 0) === 0 ? "ok" : "error",
    });

    const advice = formatAdviceForPath(root, targetPath, process.env.AUTO_FORMAT === "1");
    if (advice) {
      console.log(JSON.stringify({ decision: "allow", notice: advice }));
    } else {
      console.log(JSON.stringify({ decision: "allow" }));
    }
  } catch (err) {
    // Fail-Safe (#22): convenience hooks never block tool flow; Stop gate re-verifies.
    console.log(JSON.stringify({ decision: "allow", warning: `PostToolUse fail-safe: ${err?.message ?? "unknown"}` }));
  }
}
