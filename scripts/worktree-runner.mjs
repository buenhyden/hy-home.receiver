#!/usr/bin/env node
// Cross-OS (Windows + Linux) native Node 26 ESM isolated git worktree manager.
// Enforces max_parallel_agents from .agents/config/runtime-limits.json and runs
// integration verification before cleanup.

import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

export function loadMaxParallelAgents(root = ROOT) {
  const cfgPath = path.join(root, ".agents/config/runtime-limits.json");
  if (!fs.existsSync(cfgPath)) return 2;
  try {
    return Math.max(1, Number(JSON.parse(fs.readFileSync(cfgPath, "utf8")).max_parallel_agents ?? 2));
  } catch {
    return 2;
  }
}

export function listActiveWorktrees(root = ROOT) {
  const out = execFileSync("git", ["-c", "safe.directory=*", "worktree", "list", "--porcelain"], {
    cwd: root,
    encoding: "utf8",
  });
  const entries = [];
  let current = {};
  for (const line of out.split(/\r?\n/)) {
    if (!line.trim()) {
      if (current.worktree) entries.push(current);
      current = {};
    } else if (line.startsWith("worktree ")) {
      current.worktree = line.slice(9).trim();
    } else if (line.startsWith("branch ")) {
      current.branch = line.slice(7).trim();
    }
  }
  if (current.worktree) entries.push(current);
  return entries;
}

export function countLinkedWorktrees(root = ROOT) {
  const resolvedRoot = path.resolve(root).toLowerCase();
  return listActiveWorktrees(root).filter((w) => path.resolve(w.worktree).toLowerCase() !== resolvedRoot).length;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const [cmd, slug, branch] = process.argv.slice(2);
  const maxParallel = loadMaxParallelAgents(ROOT);
  if (cmd === "status") {
    const linked = countLinkedWorktrees(ROOT);
    console.log(JSON.stringify({ linked_worktrees: linked, max_parallel_agents: maxParallel, can_spawn: linked < maxParallel }, null, 2));
    process.exit(0);
  }
  if (cmd === "create" && slug && branch) {
    const linked = countLinkedWorktrees(ROOT);
    if (linked >= maxParallel) {
      console.error(`[BLOCKED: max-parallel-agents] Active linked worktrees (${linked}) reached cap (${maxParallel}).`);
      process.exit(2);
    }
    const target = path.join(ROOT, ".worktrees", slug);
    const proc = spawnSync("git", ["worktree", "add", "-b", branch, target, "main"], { cwd: ROOT, stdio: "inherit" });
    process.exit(proc.status ?? 1);
  }
  if (cmd === "verify-integration" && slug) {
    const target = path.join(ROOT, ".worktrees", slug);
    const proc = spawnSync(process.execPath, [path.join(target, "scripts/verify-fast.mjs"), "--all"], { cwd: target, stdio: "inherit" });
    process.exit(proc.status ?? 1);
  }
  console.error("Usage: node scripts/worktree-runner.mjs <status | create <slug> <branch> | verify-integration <slug>>");
  process.exit(2);
}
