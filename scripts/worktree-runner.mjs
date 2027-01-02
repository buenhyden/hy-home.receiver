#!/usr/bin/env node
// Cross-OS (Windows + Linux) native Node 26 ESM isolated git worktree manager.
// Enforces max_parallel_agents (#1.2), cold-start bootstrap (#11), canonical root binding (#13),
// serialized merge-queue / base-branch freshness check (#16), and post-merge cleanup.

import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveCanonicalRoot } from "./lib/runtime-root.mjs";
import { cleanupWorkspaceTmp } from "./hooks/stop-self-heal.mjs";

const ROOT = resolveCanonicalRoot(path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."));

export function loadMaxParallelAgents(root = ROOT) {
  const routingPath = path.join(root, ".agents/config/harness-routing.json");
  const limitsPath = path.join(root, ".agents/config/runtime-limits.json");
  for (const cfgPath of [limitsPath, routingPath]) {
    if (!fs.existsSync(cfgPath)) continue;
    try {
      const val = JSON.parse(fs.readFileSync(cfgPath, "utf8")).max_parallel_agents;
      if (val !== undefined) return Math.max(1, Number(val));
    } catch {
      // fall through
    }
  }
  return 2;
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

export function bootstrapWorktree(worktreePath, canonicalRoot = ROOT) {
  const nvmrc = fs.existsSync(path.join(worktreePath, ".nvmrc"))
    ? fs.readFileSync(path.join(worktreePath, ".nvmrc"), "utf8").trim()
    : "unknown";
  const rustToolchain = fs.existsSync(path.join(worktreePath, "rust-toolchain.toml"));
  const resolved = resolveCanonicalRoot(worktreePath);
  const boundToCanonical = path.resolve(resolved).toLowerCase() === path.resolve(canonicalRoot).toLowerCase();

  // Cold-start link of frontend/node_modules from canonical root if present (#11)
  let linkedFrontendModules = false;
  const srcModules = path.join(canonicalRoot, "frontend", "node_modules");
  const dstModules = path.join(worktreePath, "frontend", "node_modules");
  if (fs.existsSync(srcModules) && !fs.existsSync(dstModules)) {
    try {
      fs.symlinkSync(srcModules, dstModules, process.platform === "win32" ? "junction" : "dir");
      linkedFrontendModules = true;
    } catch {
      linkedFrontendModules = false;
    }
  } else if (fs.existsSync(dstModules)) {
    linkedFrontendModules = true;
  }

  return {
    worktree: worktreePath,
    canonical_root: resolved,
    bound_to_canonical_runtime: boundToCanonical,
    linked_frontend_node_modules: linkedFrontendModules,
    node_pinned: nvmrc,
    rust_toolchain_pinned: rustToolchain,
  };
}

export function checkBaseBranchFreshness(worktreePath, baseRef = "main") {
  try {
    const behind = execFileSync(
      "git",
      ["-c", "safe.directory=*", "rev-list", "--count", `HEAD..${baseRef}`],
      { cwd: worktreePath, encoding: "utf8" },
    ).trim();
    const count = Number.parseInt(behind, 10) || 0;
    return { base: baseRef, behind_commits: count, synced: count === 0 };
  } catch (err) {
    return { base: baseRef, behind_commits: -1, synced: false, error: err?.message ?? "unknown" };
  }
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const [cmd, slug, branch] = process.argv.slice(2);
  const maxParallel = loadMaxParallelAgents(ROOT);
  if (cmd === "status") {
    const linked = countLinkedWorktrees(ROOT);
    console.log(
      JSON.stringify(
        {
          canonical_root: ROOT,
          linked_worktrees: linked,
          max_parallel_agents: maxParallel,
          can_spawn: linked < maxParallel,
        },
        null,
        2,
      ),
    );
    process.exit(0);
  }
  if (cmd === "create" && slug && branch) {
    const linked = countLinkedWorktrees(ROOT);
    if (linked >= maxParallel) {
      console.error(`[BLOCKED: max-parallel-agents] Active linked worktrees (${linked}) reached cap (${maxParallel}).`);
      process.exit(2);
    }
    const target = path.join(ROOT, ".worktrees", slug);
    const proc = spawnSync("git", ["-c", "safe.directory=*", "worktree", "add", "-b", branch, target, "main"], {
      cwd: ROOT,
      stdio: "inherit",
    });
    if ((proc.status ?? 1) !== 0) process.exit(proc.status ?? 1);
    const boot = bootstrapWorktree(target, ROOT);
    console.log(JSON.stringify(boot, null, 2));
    process.exit(0);
  }
  if (cmd === "bootstrap" && slug) {
    const target = path.join(ROOT, ".worktrees", slug);
    console.log(JSON.stringify(bootstrapWorktree(target, ROOT), null, 2));
    process.exit(0);
  }
  if (cmd === "verify-integration" && slug) {
    const target = path.join(ROOT, ".worktrees", slug);
    const proc = spawnSync(process.execPath, [path.join(target, "scripts/verify-fast.mjs"), "--all"], {
      cwd: target,
      stdio: "inherit",
    });
    process.exit(proc.status ?? 1);
  }
  if (cmd === "merge-check" && slug) {
    const target = path.join(ROOT, ".worktrees", slug);
    const freshness = checkBaseBranchFreshness(target, "main");
    console.log(JSON.stringify(freshness, null, 2));
    process.exit(freshness.synced ? 0 : 1);
  }
  if (cmd === "cleanup" && slug) {
    const target = path.join(ROOT, ".worktrees", slug);
    const rmProc = spawnSync("git", ["-c", "safe.directory=*", "worktree", "remove", target], {
      cwd: ROOT,
      stdio: "inherit",
    });
    spawnSync("git", ["-c", "safe.directory=*", "worktree", "prune"], { cwd: ROOT, stdio: "inherit" });
    cleanupWorkspaceTmp(ROOT);
    process.exit(rmProc.status ?? 0);
  }
  console.error(
    "Usage: node scripts/worktree-runner.mjs <status | create <slug> <branch> | bootstrap <slug> | verify-integration <slug> | merge-check <slug> | cleanup <slug>>",
  );
  process.exit(2);
}
