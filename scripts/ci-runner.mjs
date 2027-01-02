#!/usr/bin/env node
// Native Node 26 ESM CI & Hook Runner (replaces scripts/project/checks.py).
// Commands: install | run | format | triage | commit-msg | secret-scan | design-isolation

import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { checkDesignIsolation } from "./lib/design-isolation.mjs";
import { RUNNER_CONTROL_PATHS, matchesImpact, normalizeRel } from "./lib/policy-constants.mjs";
import { scanPushedCommits, scanWorkspace, validateSecretScanAllowlist } from "./lib/secret-scan.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BINDING_PATH = path.join(ROOT, ".agents/config/stack-profile-bindings.json");
const SECRET_SCAN_STAGES = new Set(["commit", "pr", "merge"]);
const CHECK_INSTALL_DEPENDENCIES = Object.freeze({
  "harness-node-test": [],
});

function gitNameOnly(args) {
  const proc = spawnSync("git", ["-c", "safe.directory=*", ...args], {
    cwd: ROOT,
    encoding: "utf8",
    maxBuffer: 32 * 1024 * 1024,
  });
  if (proc.status !== 0) return null;
  return proc.stdout.split("\0").filter(Boolean);
}

function withControlFallback(files) {
  if (files === null) return null;
  const norm = [...new Set(files.map((f) => normalizeRel(f)).filter(Boolean))].sort();
  if (norm.some((p) => RUNNER_CONTROL_PATHS.has(p))) return null;
  return norm;
}

export function changedFilesForStage(stage, { stagedOnly = false, runAll = false } = {}) {
  if (runAll || ["merge", "scheduled", "explicit"].includes(stage)) return null;
  if (stage === "commit" && stagedOnly) {
    return withControlFallback(gitNameOnly(["diff", "--cached", "--name-only", "--no-renames", "-z"]));
  }
  if (stage === "push") {
    const tips = ["HEAD"];
    if (process.env.PRE_COMMIT_TO_REF) tips.push(process.env.PRE_COMMIT_TO_REF);
    const remote = process.env.PRE_COMMIT_REMOTE_NAME;
    const known = remote ? `--remotes=${remote}` : "--remotes";
    const revs = gitNameOnly(["rev-list", ...tips, "--branches", "--not", known]);
    if (revs === null) return null;
    const commits = revs.flatMap((line) => line.split(/\s+/)).filter(Boolean);
    if (commits.length === 0) return remote ? [] : null;
    const set = new Set();
    for (const c of commits) {
      const names = gitNameOnly(["diff-tree", "--root", "--no-commit-id", "--name-only", "--no-renames", "-r", "-m", "-z", c]);
      if (names === null) return null;
      for (const n of names) set.add(n);
    }
    return withControlFallback([...set]);
  }
  if (stage === "pr") {
    const baseRef = (process.env.GITHUB_BASE_REF ?? "").trim();
    if (!baseRef) return null;
    return withControlFallback(gitNameOnly(["diff", "--name-only", "--no-renames", "-z", `origin/${baseRef}...HEAD`]));
  }
  return null;
}

export function extractCzSchemaPattern(czTomlText) {
  const m = /schema_pattern\s*=\s*'''([\s\S]*?)'''|schema_pattern\s*=\s*"""([\s\S]*?)"""|schema_pattern\s*=\s*"([^"]+)"|schema_pattern\s*=\s*'([^']+)'/.exec(
    czTomlText,
  );
  if (!m) throw new Error("schema_pattern not found in .cz.toml");
  const raw = m[1] ?? m[2] ?? m[3] ?? m[4];
  // Strip Python inline (?s) or (?u) flags if present and translate safely for JS RegExp
  const cleaned = raw.replace(/^\(\?[a-z]+\)/i, "");
  return new RegExp(cleaned, "su");
}

export function validateConventionalSubject(subject, czTomlPath, { allowMergeRevert = false } = {}) {
  const firstLine = String(subject ?? "").trim();
  if (!firstLine) return { ok: false, error: "Empty commit/PR subject" };
  if (allowMergeRevert && (/^Merge /.test(firstLine) || /^Revert /.test(firstLine))) {
    return { ok: true };
  }
  const rx = extractCzSchemaPattern(fs.readFileSync(czTomlPath, "utf8"));
  if (!rx.test(firstLine)) {
    return {
      ok: false,
      error: `PR_TITLE_INVALID: '${firstLine}' must match <type>(<scope>): <subject> (.cz.toml)`,
    };
  }
  return { ok: true };
}

function runPrTriage() {
  const prTitle = (process.env.PR_TITLE ?? "").trim();
  const czPath = (process.env.CZ_TOML ?? "").trim() || path.join(ROOT, ".cz.toml");
  if (prTitle && fs.existsSync(czPath)) {
    const check = validateConventionalSubject(prTitle, czPath, { allowMergeRevert: false });
    if (!check.ok) {
      console.error(check.error);
      return 1;
    }
  }
  let strategy = "github-flow";
  const intakePath = path.join(ROOT, ".agents/config/project-intake.json");
  if (fs.existsSync(intakePath)) {
    try {
      strategy = JSON.parse(fs.readFileSync(intakePath, "utf8"))?.intake?.delivery?.git_strategy ?? strategy;
    } catch {
      // keep default
    }
  }
  const limits = { "git-flow-lite": 400, "github-flow": 300, "trunk-based": 150 };
  const limit = limits[strategy] ?? 300;
  const baseRef = process.env.GITHUB_BASE_REF ?? "";
  const headRef = process.env.GITHUB_HEAD_REF ?? "";
  let changedLines = 0;
  if (baseRef) {
    try {
      const stat = execFileSync("git", ["-c", "safe.directory=*", "diff", "--shortstat", `origin/${baseRef}...HEAD`], {
        cwd: ROOT,
        encoding: "utf8",
      });
      for (const m of stat.matchAll(/(\d+) (?:insertion|deletion)/g)) changedLines += Number.parseInt(m[1], 10);
    } catch {
      // ignore if diff unavailable
    }
  }
  const band = changedLines <= limit / 2 ? "S" : changedLines <= limit ? "M" : changedLines <= limit * 2 ? "L" : "XL";
  const lane = headRef.startsWith("hotfix/") ? "hotfix-fast-track" : "standard-review";
  const summary = [
    "### PR Review Triage (Advisory)",
    `- **Git Strategy:** \`${strategy}\` (target <= ${limit} lines)`,
    `- **Lane:** \`${lane}\` | **Diff Size:** \`${changedLines}\` lines (\`${band}\`)`,
    "- **Human Focus:** architecture boundaries, domain logic, security/trust boundaries, rollback safety",
    "",
  ].join("\n");
  if (process.env.GITHUB_STEP_SUMMARY) {
    fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, summary, "utf8");
  }
  console.log(summary.trim());
  return 0;
}

function orderedProfiles(profiles) {
  const byId = new Map(profiles.map((p) => [p.profile_id, p]));
  const done = [];
  const seen = new Set();
  function visit(p) {
    if (seen.has(p.profile_id)) return;
    seen.add(p.profile_id);
    for (const dep of p.dependency_profile_ids ?? []) {
      if (byId.has(dep)) visit(byId.get(dep));
    }
    done.push(p);
  }
  for (const p of profiles) visit(p);
  return done;
}

function invokeCommand(argv, cwd, timeoutSec) {
  const cmd = argv[0] === "@node" ? process.execPath : argv[0];
  const isWinBatch = process.platform === "win32" && (cmd === "npm" || cmd === "npx");
  const actualCmd = isWinBatch ? "cmd.exe" : cmd;
  const actualArgs = isWinBatch ? ["/d", "/s", "/c", cmd, ...argv.slice(1)] : argv.slice(1);
  const proc = spawnSync(actualCmd, actualArgs, {
    cwd,
    stdio: "inherit",
    timeout: (timeoutSec ?? 600) * 1000,
  });
  if (proc.error) {
    console.error(`COMMAND_FAILED: ${cmd}: ${proc.error.message}`);
    return 126;
  }
  return proc.status ?? 1;
}

function main() {
  const argv = process.argv.slice(2);
  const command = argv[0];
  const stageIdx = argv.indexOf("--stage");
  const stage = stageIdx !== -1 ? argv[stageIdx + 1] : "pr";
  const staged = argv.includes("--staged");
  const installed = argv.includes("--installed");
  const runAll = argv.includes("--all");

  if (command === "triage") return runPrTriage();
  if (command === "commit-msg") {
    const msgFile = argv[1];
    if (!msgFile || !fs.existsSync(msgFile)) {
      console.error("Usage: node scripts/ci-runner.mjs commit-msg <msg-file>");
      return 2;
    }
    const line = fs
      .readFileSync(msgFile, "utf8")
      .split(/\r?\n/)
      .find((l) => l.trim() && !l.startsWith("#")) ?? "";
    const res = validateConventionalSubject(line, path.join(ROOT, ".cz.toml"), { allowMergeRevert: true });
    if (!res.ok) {
      console.error(res.error);
      return 1;
    }
    return 0;
  }
  if (command === "secret-scan") {
    const allowlistErrors = validateSecretScanAllowlist(ROOT);
    if (allowlistErrors.length > 0) {
      for (const e of allowlistErrors) console.error(e);
      return 2;
    }
    const hits = argv.includes("--pushed")
      ? scanPushedCommits(ROOT)
      : scanWorkspace(ROOT, { stagedOnly: staged });
    for (const h of hits) console.error(`SECRET_SCAN_FAILED: ${h.path}:${h.line} (${h.rule})`);
    return hits.length > 0 ? 1 : 0;
  }
  if (command === "design-isolation") {
    const findings = checkDesignIsolation(ROOT);
    for (const f of findings) console.error(`DESIGN_ISOLATION: ${f}`);
    return findings.length > 0 ? 1 : 0;
  }

  const binding = fs.existsSync(BINDING_PATH)
    ? JSON.parse(fs.readFileSync(BINDING_PATH, "utf8"))
    : { profiles: [] };
  const enabled = orderedProfiles((binding.profiles ?? []).filter((p) => p.enabled && p.languages?.every((l) => l !== "python")));
  const byId = new Map(enabled.map((p) => [p.profile_id, p]));
  const changed =
    command === "run" || (command === "install" && stageIdx !== -1)
      ? changedFilesForStage(stage, { stagedOnly: staged, runAll })
      : null;

  let status = 0;

  if (command === "run" && SECRET_SCAN_STAGES.has(stage)) {
    const allowlistErrors = validateSecretScanAllowlist(ROOT);
    if (allowlistErrors.length > 0) {
      for (const e of allowlistErrors) console.error(e);
      console.log("check secret-scan-allowlist exit=2 required=true");
      return 2;
    }
    const hits = scanWorkspace(ROOT, { stagedOnly: staged && stage === "commit" });
    for (const h of hits) console.error(`SECRET_SCAN_FAILED: ${h.path}:${h.line} (${h.rule})`);
    console.log(`check secret-scan exit=${hits.length ? 1 : 0} required=true`);
    if (hits.length) status = 1;

    const df = checkDesignIsolation(ROOT);
    for (const f of df) console.error(`DESIGN_ISOLATION: ${f}`);
    console.log(`check design-isolation exit=${df.length ? 1 : 0} required=true`);
    if (df.length) status = 1;
  }
  if (command === "run" && stage === "push") {
    const allowlistErrors = validateSecretScanAllowlist(ROOT);
    if (allowlistErrors.length > 0) {
      for (const e of allowlistErrors) console.error(e);
      console.log("check secret-scan-allowlist exit=2 required=true");
      return 2;
    }
    const hits = scanPushedCommits(ROOT);
    for (const h of hits) console.error(`SECRET_SCAN_FAILED: ${h.commit}:${h.path}:${h.line} (${h.rule})`);
    console.log(`check pushed-secret-scan exit=${hits.length ? 1 : 0} required=true`);
    if (hits.length) status = 1;
  }

  let installRequired = null;
  if (command === "install" && changed !== null) {
    installRequired = new Set();
    for (const profile of enabled) {
      const stageChecks = (profile.checks ?? []).filter(
        (c) => c.stages.includes(stage) && matchesImpact(changed, c.impact_paths),
      );
      if (stageChecks.length > 0) {
        installRequired.add(profile.profile_id);
        for (const c of stageChecks) {
          for (const extra of CHECK_INSTALL_DEPENDENCIES[c.check_id] ?? []) installRequired.add(extra);
        }
      }
    }
    const queue = [...installRequired];
    while (queue.length > 0) {
      const pid = queue.pop();
      for (const dep of byId.get(pid)?.dependency_profile_ids ?? []) {
        if (!installRequired.has(dep)) {
          installRequired.add(dep);
          queue.push(dep);
        }
      }
    }
  }

  for (const profile of enabled) {
    const pid = profile.profile_id;
    const pkgRoot = path.join(ROOT, profile.package_root ?? ".");
    if (command === "install") {
      if (installRequired !== null && !installRequired.has(pid)) {
        console.log(`install ${pid} skipped (unimpacted)`);
        continue;
      }
      if (profile.install && profile.install.length > 0) {
        const rc = invokeCommand(profile.install, pkgRoot, 1800);
        console.log(`install ${pid} exit=${rc}`);
        if (rc !== 0) status = 1;
      }
      continue;
    }
    if (command === "run") {
      let checks = (profile.checks ?? []).filter((c) => c.stages.includes(stage));
      if (changed !== null) {
        const impacted = checks.filter((c) => matchesImpact(changed, c.impact_paths));
        for (const sk of checks.filter((c) => !impacted.includes(c))) {
          console.log(`unimpacted ${pid}/${sk.check_id}: skipped by impact_paths`);
        }
        checks = impacted;
      }
      if (checks.length === 0) continue;
      if (profile.install && profile.install.length > 0 && !installed) {
        const rc = invokeCommand(profile.install, pkgRoot, 1800);
        console.log(`install ${pid} exit=${rc}`);
        if (rc !== 0) {
          status = 1;
          continue;
        }
      }
      for (const check of checks) {
        const rc = invokeCommand(check.argv, path.join(ROOT, check.cwd ?? "."), check.timeout_seconds);
        console.log(`check ${pid}/${check.check_id} exit=${rc} required=${Boolean(check.required)}`);
        if (rc !== 0 && check.required) status = 1;
      }
    }
  }
  return status;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  process.exit(main());
}
