#!/usr/bin/env node
// Unified 3-provider native Node 26 ESM PreCompact hook (#13 canonical root + atomic write).
// At ~80% context window threshold, writes a structured compaction snapshot preserving:
// 1) Initial Constraints, 2) Confirmed Decisions, 3) Open Bugs / Blockers,
// 4) Implementation Details, 5) Active request-brief (RB-{seq}.md) reference.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { atomicWriteFileSync } from "../lib/runtime-root.mjs";
import { ensureRuntimeLayout, loadSessionCheckpoint, redactSecrets, sanitizeId } from "./session-runtime.mjs";

export function writeCompactionSnapshot(root, sessionId, data = {}) {
  const { sessRoot } = ensureRuntimeLayout(root, sessionId);
  const briefsDir = path.join(sessRoot, "briefs");
  const briefs = fs.existsSync(briefsDir)
    ? fs.readdirSync(briefsDir).filter((f) => /^RB-\d+\.md$/.test(f)).sort()
    : [];
  const latestBrief = briefs.length > 0 ? briefs[briefs.length - 1] : "none";
  const checkpoint = loadSessionCheckpoint(root, sessionId) ?? {};

  const outFile = path.join(sessRoot, "compactions", `compact-${Date.now()}.md`);
  const content = [
    "---",
    `session_id: "${sanitizeId(sessionId)}"`,
    `compacted_at: "${new Date().toISOString()}"`,
    `context_ratio: ${Number(data.contextRatio ?? 0.8)}`,
    `active_brief: "${latestBrief}"`,
    "---",
    "# Structured Session Compaction Snapshot",
    "",
    "## 1. Initial Constraints",
    ...(data.constraints?.length
      ? data.constraints.map((c) => `- ${redactSecrets(c)}`)
      : [
          "- Allowed agent dirs: .agents, .claude, .codex only; allowed instruction files: AGENTS.md, CLAUDE.md only.",
          "- Native stack: Rust 1.100.1 + TypeScript / Node 26 ESM (0 foreign .py/.sh scripts).",
          "- Preserve all product UI, Vault receiver golden vectors, Wiki contracts, and SCAN_ACCEPTED hashes.",
        ]),
    "",
    "## 2. Confirmed Decisions",
    ...(data.decisions?.length
      ? data.decisions.map((d) => `- ${redactSecrets(d)}`)
      : [`- Checkpoint state: ${redactSecrets(JSON.stringify(checkpoint.decisions ?? []))}`]),
    "",
    "## 3. Open Bugs and Blockers",
    ...(data.openBugs?.length ? data.openBugs.map((b) => `- ${redactSecrets(b)}`) : ["- None recorded"]),
    "",
    "## 4. Implementation Details",
    ...(data.implementationDetails?.length
      ? data.implementationDetails.map((d) => `- ${redactSecrets(d)}`)
      : [`- Active branch/worktree: ${redactSecrets(String(checkpoint.branch ?? "unknown"))}`]),
    "",
    "## 5. Active Request Brief",
    `- Brief file: \`.workspace-sessions/${sanitizeId(sessionId)}/briefs/${latestBrief}\``,
    "",
  ].join("\n");

  atomicWriteFileSync(outFile, content, "utf8");
  return { outFile, latestBrief, content };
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
  let payload = {};
  try {
    const raw = await readStdin();
    if (raw.trim()) payload = JSON.parse(raw);
  } catch {
    payload = {};
  }
  const sessionId = payload.session_id ?? payload.sessionId ?? payload.conversationId ?? "default";
  const snap = writeCompactionSnapshot(root, sessionId, {
    contextRatio: payload.context_ratio ?? payload.contextRatio ?? 0.8,
    constraints: payload.constraints,
    decisions: payload.decisions,
    openBugs: payload.open_bugs ?? payload.openBugs,
    implementationDetails: payload.implementation_details ?? payload.implementationDetails,
  });
  console.log(JSON.stringify({ decision: "allow", compaction_snapshot: path.basename(snap.outFile), active_brief: snap.latestBrief }));
}
