#!/usr/bin/env node
// Native Node 26 ESM shared memory (9 scopes), session runtime (6 mechanisms),
// unlimited 1:N request-brief manager, session lock TTL/stale GC, and OTel gen_ai.* span logger.

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { normalizeRel } from "../lib/policy-constants.mjs";

export const MEMORY_SCOPES = Object.freeze([
  "shared",
  "captures",
  "diagnostics",
  "handoffs",
  "facts",
]);

export const SESSION_ROLES_RBAC = Object.freeze({
  explorer: Object.freeze({ read: true, writeMemory: false, writeWorkspace: false }),
  evaluator: Object.freeze({ read: true, writeMemory: false, writeWorkspace: false }),
  implementer: Object.freeze({ read: true, writeMemory: false, writeWorkspace: true }),
  curator: Object.freeze({ read: true, writeMemory: true, writeWorkspace: true }),
});

export function ensureRuntimeLayout(root, sessionId = "default") {
  const memRoot = path.join(root, ".workspace-memory");
  for (const sub of MEMORY_SCOPES) {
    fs.mkdirSync(path.join(memRoot, sub), { recursive: true });
  }
  const identityPath = path.join(memRoot, "identity.json");
  if (!fs.existsSync(identityPath)) {
    const identity = {
      workspace_id: crypto.createHash("sha256").update(path.resolve(root)).digest("hex").slice(0, 16),
      workspace_key: "hy-home.receiver",
      generation: 1,
      contract_version: "3.0.0",
      state: "active",
      started_at: new Date().toISOString(),
    };
    fs.writeFileSync(identityPath, `${JSON.stringify(identity, null, 2)}\n`, "utf8");
  }

  const sessRoot = path.join(root, ".workspace-sessions", sanitizeId(sessionId));
  for (const sub of ["briefs", "compactions", "locks", "handoffs"]) {
    fs.mkdirSync(path.join(sessRoot, sub), { recursive: true });
  }
  return { memRoot, sessRoot };
}

export function sanitizeId(raw) {
  return String(raw || "default").replace(/[^A-Za-z0-9._-]/g, "_").slice(0, 80) || "default";
}

export function checkSessionRbac(role, action) {
  const perms = SESSION_ROLES_RBAC[role] ?? SESSION_ROLES_RBAC.explorer;
  if (action === "read") return perms.read;
  if (action === "writeMemory") return perms.writeMemory;
  if (action === "writeWorkspace") return perms.writeWorkspace;
  return false;
}

export function checkCwdBoundary(root, targetPath) {
  const resolvedRoot = path.resolve(root);
  const resolvedTarget = path.resolve(resolvedRoot, targetPath);
  const rel = path.relative(resolvedRoot, resolvedTarget);
  return !rel.startsWith("..") && !path.isAbsolute(rel);
}

export function redactSecrets(text) {
  return String(text || "")
    .replace(/\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/g, "[REDACTED_AWS_KEY]")
    .replace(/\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b/g, "[REDACTED_GH_TOKEN]")
    .replace(/\bgithub_pat_[A-Za-z0-9_]{60,}\b/g, "[REDACTED_GH_PAT]")
    .replace(/\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}\b/g, "[REDACTED_API_KEY]")
    .replace(/\bAIza[0-9A-Za-z\-_]{35}\b/g, "[REDACTED_GOOGLE_KEY]")
    .replace(/-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----/g, "[REDACTED_PRIVATE_KEY]");
}

export function acquireSessionLock(root, sessionId, resource, ttlSeconds = 300) {
  const { sessRoot } = ensureRuntimeLayout(root, sessionId);
  const lockDir = path.join(root, ".workspace-sessions", "locks");
  fs.mkdirSync(lockDir, { recursive: true });
  const lockFile = path.join(lockDir, `${sanitizeId(resource)}.lock.json`);
  const now = Date.now();

  if (fs.existsSync(lockFile)) {
    try {
      const existing = JSON.parse(fs.readFileSync(lockFile, "utf8"));
      const expiresAt = Number(existing.expires_at_ms ?? 0);
      if (expiresAt > now && existing.session_id !== sanitizeId(sessionId)) {
        return { acquired: false, owner: existing.session_id, expiresAt };
      }
      // Stale lock GC: expired lock is safely reclaimed
    } catch {
      // Corrupt lock file reclaimed
    }
  }

  const payload = {
    resource,
    session_id: sanitizeId(sessionId),
    pid: process.pid,
    acquired_at: new Date(now).toISOString(),
    heartbeat_at: new Date(now).toISOString(),
    expires_at_ms: now + ttlSeconds * 1000,
    sess_root: normalizeRel(path.relative(root, sessRoot)),
  };
  fs.writeFileSync(lockFile, `${JSON.stringify(payload, null, 2)}\n`, "utf8");
  return { acquired: true, lockFile, expiresAt: payload.expires_at_ms };
}

export function releaseSessionLock(root, sessionId, resource) {
  const lockFile = path.join(root, ".workspace-sessions", "locks", `${sanitizeId(resource)}.lock.json`);
  if (!fs.existsSync(lockFile)) return false;
  try {
    const existing = JSON.parse(fs.readFileSync(lockFile, "utf8"));
    if (existing.session_id === sanitizeId(sessionId) || Number(existing.expires_at_ms ?? 0) <= Date.now()) {
      fs.unlinkSync(lockFile);
      return true;
    }
  } catch {
    fs.unlinkSync(lockFile);
    return true;
  }
  return false;
}

export function saveSessionCheckpoint(root, sessionId, state) {
  const { sessRoot } = ensureRuntimeLayout(root, sessionId);
  const statePath = path.join(sessRoot, "state.json");
  const record = {
    session_id: sanitizeId(sessionId),
    updated_at: new Date().toISOString(),
    ...state,
  };
  fs.writeFileSync(statePath, `${JSON.stringify(record, null, 2)}\n`, "utf8");
  return statePath;
}

export function loadSessionCheckpoint(root, sessionId) {
  const statePath = path.join(root, ".workspace-sessions", sanitizeId(sessionId), "state.json");
  if (!fs.existsSync(statePath)) return null;
  try {
    return JSON.parse(fs.readFileSync(statePath, "utf8"));
  } catch {
    return null;
  }
}

export function writeRequestBrief(root, sessionId, options) {
  const { sessRoot } = ensureRuntimeLayout(root, sessionId);
  const briefsDir = path.join(sessRoot, "briefs");
  const existing = fs
    .readdirSync(briefsDir)
    .filter((f) => /^RB-\d+\.md$/.test(f))
    .sort();
  const seq = options.requestSeq ?? existing.length + 1;
  const seqStr = String(seq).padStart(4, "0");
  const filePath = path.join(briefsDir, `RB-${seqStr}.md`);
  const budget = options.budget ?? {
    max_steps: 150,
    max_wall_time_sec: 3600,
    max_tokens: 300000,
    max_cost_usd: 10.0,
  };
  const content = [
    "---",
    `brief_id: "RB-${seqStr}"`,
    `session_id: "${sanitizeId(sessionId)}"`,
    `request_seq: ${seq}`,
    `provider: "${options.provider ?? "antigravity"}"`,
    `native_stack: "desktop-app (Rust 1.100.1 + Node 26 ESM)"`,
    `risk_tier: "${options.riskTier ?? "Tier 1"}"`,
    `autonomy_mode: "${options.autonomyMode ?? "high-autonomy-guarded"}"`,
    "budget:",
    `  max_steps: ${budget.max_steps}`,
    `  max_wall_time_sec: ${budget.max_wall_time_sec}`,
    `  max_tokens: ${budget.max_tokens}`,
    `  max_cost_usd: ${budget.max_cost_usd}`,
    `created_at: "${new Date().toISOString()}"`,
    "---",
    `# Request Brief RB-${seqStr}`,
    "",
    "## Clarification Log & Goal/Non-Goals",
    `- Goal: ${redactSecrets(options.goal ?? "Scoped task execution")}`,
    `- Non-Goals: ${options.nonGoals ?? "No out-of-scope mutations"}`,
    "",
    "## Context & Confirmed Features",
    `- Context: ${redactSecrets(options.context ?? "hy-home.receiver desktop-app")}`,
    "",
    "## Scope (Allowed/Forbidden Paths) & Deliverables",
    `- Allowed Paths: ${(options.allowedPaths ?? ["scoped files"]).join(", ")}`,
    `- Forbidden Paths: ${options.forbiddenPaths ?? ".env*, secrets/**, .agent/, GEMINI.md"}`,
    "",
    "## Deterministic Done Criteria & Acceptance Criteria",
    `- Verify: ${options.verifyCmd ?? "npm run verify:fast"}`,
    "",
    "## Periodic/Immediate Codification Candidate",
    `- Candidate: ${options.codificationCandidate ?? "none"}`,
    "",
  ].join("\n");
  fs.writeFileSync(filePath, content, "utf8");
  return { filePath, seq, briefId: `RB-${seqStr}` };
}

export function appendOtelSpan(root, sessionId, span) {
  const { sessRoot } = ensureRuntimeLayout(root, sessionId);
  const traceFile = path.join(sessRoot, "traces.jsonl");
  const entry = {
    timestamp: new Date().toISOString(),
    trace_id: span.traceId ?? crypto.randomBytes(16).toString("hex"),
    span_id: span.spanId ?? crypto.randomBytes(8).toString("hex"),
    parent_span_id: span.parentSpanId ?? null,
    "gen_ai.operation.name": span.operation ?? "execute_tool",
    "gen_ai.system": span.provider ?? "antigravity",
    "gen_ai.request.model": span.model ?? "unknown",
    "gen_ai.tool.name": span.toolName ?? null,
    "gen_ai.usage.input_tokens": Number(span.inputTokens ?? 0),
    "gen_ai.usage.output_tokens": Number(span.outputTokens ?? 0),
    duration_ms: Number(span.durationMs ?? 0),
    status: span.status ?? "ok",
    exit_code: span.exitCode ?? 0,
    retry_count: Number(span.retryCount ?? 0),
  };
  fs.appendFileSync(traceFile, `${JSON.stringify(entry)}\n`, "utf8");
  return entry;
}

export function promoteToSharedMemory(root, sessionId, role, record) {
  if (!checkSessionRbac(role, "writeMemory")) {
    throw new Error(`RBAC_DENIED: role '${role}' cannot write shared memory`);
  }
  const { memRoot } = ensureRuntimeLayout(root, sessionId);
  const scope = MEMORY_SCOPES.includes(record.scope) ? record.scope : "shared";
  const id = sanitizeId(record.id ?? `mem-${Date.now()}`);
  const outPath = path.join(memRoot, scope, `${id}.json`);
  const sanitized = {
    id,
    scope,
    source_session: sanitizeId(sessionId),
    promoted_at: new Date().toISOString(),
    summary: redactSecrets(record.summary ?? ""),
    evidence: record.evidence ?? [],
  };
  fs.writeFileSync(outPath, `${JSON.stringify(sanitized, null, 2)}\n`, "utf8");
  return outPath;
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
  const mode = args[0] ?? "hook";
  const providerIdx = args.indexOf("--provider");
  const provider = providerIdx !== -1 ? args[providerIdx + 1] : "antigravity";

  let payload = {};
  try {
    const raw = await readStdin();
    if (raw.trim()) payload = JSON.parse(raw);
  } catch {
    payload = {};
  }

  const sessionId =
    payload.session_id ?? payload.sessionId ?? payload.conversationId ?? process.env.SESSION_ID ?? "default";
  ensureRuntimeLayout(root, sessionId);

  if (mode === "brief" || payload.hook_event_name === "UserPromptSubmit" || payload.invocationNum === 0) {
    const prompt = payload.prompt ?? payload.userPrompt ?? payload.message ?? "";
    if (prompt) {
      writeRequestBrief(root, sessionId, { provider, goal: String(prompt).slice(0, 300) });
    }
  }

  appendOtelSpan(root, sessionId, {
    operation: mode === "brief" ? "plan" : "invoke_agent",
    provider,
    toolName: mode,
    status: "ok",
  });

  if (provider === "antigravity") {
    console.log(JSON.stringify({ decision: "allow" }));
  }
}
