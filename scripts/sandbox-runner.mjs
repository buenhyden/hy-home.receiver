#!/usr/bin/env node
// Native Node 26 ESM 4-Layer AI Agent Sandbox & On-Demand Sandbox-as-a-Tool Runner.
// Implements:
//   Layer 1: Filesystem Boundary (workspace/worktree scoped writes; blocks .., ~, system dirs, .git/config, secrets)
//   Layer 2: Secret-Blind Environment Sanitization (minimal allowlist env vars; strips tokens/keys/secrets)
//   Layer 3: On-Demand Sandbox-as-a-Tool (`exec -- <cmd>`) with isolated temp dir, timeout, and Linux bwrap detection
//   Layer 4: Mandatory `sandbox:check` self-test (`--check`) wired into `verify:fast`

import { spawnSync } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { isSecretFilePath, normalizeRel } from "./lib/policy-constants.mjs";
import { resolveCanonicalRoot } from "./lib/runtime-root.mjs";

const SAFE_ENV_ALLOWLIST = Object.freeze(
  new Set([
    "PATH",
    "Path",
    "PATHEXT",
    "SystemRoot",
    "SYSTEMROOT",
    "WINDIR",
    "COMSPEC",
    "ComSpec",
    "HOME",
    "USERPROFILE",
    "HOMEDRIVE",
    "HOMEPATH",
    "LANG",
    "LC_ALL",
    "TERM",
    "NO_COLOR",
    "CI",
    "NODE_ENV",
    "CARGO_HOME",
    "RUSTUP_HOME",
    "PROGRAMFILES",
    "ProgramFiles",
    "LOCALAPPDATA",
    "APPDATA",
  ]),
);

const SECRET_ENV_KEY_RE =
  /(?:TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|APIKEY|PRIVATE_KEY|ACCESS_KEY|CREDENTIAL|AUTH|COOKIE|BEARER|SIGNING|AWS_|GH_|GITHUB_TOKEN|OPENAI_|ANTHROPIC_|GEMINI_|CLAUDE_API)/i;

const FORBIDDEN_SYSTEM_PATH_RE =
  /^(?:[a-z]:\/(?:windows|program files|programdata|system32)|\/(?:etc|usr|bin|sbin|var|proc|sys|root|boot)(?:\/|$))/i;

const PROTECTED_GIT_PATH_RE = /(?:^|\/)\.git\/(?:config|hooks(?:\/|$)|HEAD|packed-refs)/i;

export function buildSecretBlindEnv(baseEnv = process.env, extraAllowed = {}) {
  const clean = {};
  for (const [k, v] of Object.entries(baseEnv ?? {})) {
    if (v === undefined || v === null) continue;
    if (SECRET_ENV_KEY_RE.test(k)) continue;
    if (SAFE_ENV_ALLOWLIST.has(k)) {
      clean[k] = String(v);
    }
  }
  for (const [k, v] of Object.entries(extraAllowed ?? {})) {
    if (!SECRET_ENV_KEY_RE.test(k) && v !== undefined && v !== null) {
      clean[k] = String(v);
    }
  }
  clean.SANDBOX_SECRET_BLIND = "1";
  return clean;
}

export function assertWorkspaceWriteScope(root, rawTargetPath, { canonicalRoot = null } = {}) {
  const targetStr = String(rawTargetPath ?? "").trim();
  if (!targetStr) return { allowed: true, reason: "empty path" };

  const normalizedRaw = targetStr.replace(/\\/g, "/");
  if (normalizedRaw.startsWith("~") || normalizedRaw.startsWith("$HOME") || normalizedRaw.includes("%USERPROFILE%")) {
    return {
      allowed: false,
      rule: "sandbox-home-escape",
      reason: `Sandbox denied write to home-relative path '${targetStr}'.`,
    };
  }
  if (FORBIDDEN_SYSTEM_PATH_RE.test(normalizedRaw)) {
    return {
      allowed: false,
      rule: "sandbox-system-path",
      reason: `Sandbox denied write to system path '${targetStr}'.`,
    };
  }
  if (isSecretFilePath(targetStr)) {
    return {
      allowed: false,
      rule: "sandbox-secret-path",
      reason: `Sandbox denied access to protected secret path '${targetStr}'.`,
    };
  }
  if (PROTECTED_GIT_PATH_RE.test(normalizedRaw)) {
    return {
      allowed: false,
      rule: "sandbox-git-internals",
      reason: `Sandbox denied direct modification of Git internals '${targetStr}'.`,
    };
  }

  const resolvedRoot = path.resolve(root);
  const resolvedCanonical = path.resolve(canonicalRoot || resolveCanonicalRoot(resolvedRoot));
  const resolvedTarget = path.resolve(resolvedRoot, targetStr);

  const inActiveRoot = (() => {
    const rel = path.relative(resolvedRoot, resolvedTarget);
    return !rel.startsWith("..") && !path.isAbsolute(rel);
  })();
  const inCanonicalRuntimeZone = (() => {
    const rel = normalizeRel(path.relative(resolvedCanonical, resolvedTarget));
    return (
      rel === ".workspace-tmp" ||
      rel.startsWith(".workspace-tmp/") ||
      rel === ".workspace-sessions" ||
      rel.startsWith(".workspace-sessions/") ||
      rel === ".workspace-memory" ||
      rel.startsWith(".workspace-memory/")
    );
  })();

  if (!inActiveRoot && !inCanonicalRuntimeZone) {
    return {
      allowed: false,
      rule: "sandbox-root-escape",
      reason: `Sandbox denied write outside active workspace root: '${targetStr}' resolves outside '${resolvedRoot}'.`,
    };
  }
  return { allowed: true, reason: "within scoped workspace boundary" };
}

export function detectOsSandboxBackend() {
  if (process.platform === "linux") {
    const probe = spawnSync("bwrap", ["--version"], { encoding: "utf8", timeout: 2000 });
    if (probe.status === 0) return { platform: "linux", backend: "bubblewrap", available: true };
    return { platform: "linux", backend: "node-scoped-secret-blind", available: true };
  }
  return { platform: process.platform, backend: "windows-scoped-secret-blind", available: true };
}

export function runSandboxedTool(cmd, args, { root, cwd = null, sessionId = "sandbox", timeoutMs = 30000 } = {}) {
  const activeRoot = path.resolve(root || process.cwd());
  const canonical = resolveCanonicalRoot(activeRoot);
  const runId = `run-${Date.now()}-${crypto.randomBytes(4).toString("hex")}`;
  const runTmpDir = path.join(canonical, ".workspace-tmp", sessionId, runId);
  fs.mkdirSync(runTmpDir, { recursive: true });

  const workDir = cwd ? path.resolve(activeRoot, cwd) : activeRoot;
  const scopeCheck = assertWorkspaceWriteScope(activeRoot, workDir, { canonicalRoot: canonical });
  if (!scopeCheck.allowed) {
    fs.rmSync(runTmpDir, { recursive: true, force: true });
    return { status: 2, stdout: "", stderr: scopeCheck.reason, blocked: true };
  }

  const env = buildSecretBlindEnv(process.env, {
    TEMP: runTmpDir,
    TMP: runTmpDir,
    SANDBOX_WORKSPACE_ROOT: activeRoot,
  });

  try {
    const isWinBatch = process.platform === "win32" && (cmd === "npm" || cmd === "npx");
    const actualCmd = isWinBatch ? "cmd.exe" : cmd;
    const actualArgs = isWinBatch ? ["/d", "/s", "/c", cmd, ...args] : args;
    const proc = spawnSync(actualCmd, actualArgs, {
      cwd: workDir,
      env,
      encoding: "utf8",
      timeout: timeoutMs,
    });
    return {
      status: proc.status ?? 1,
      stdout: proc.stdout ?? "",
      stderr: proc.stderr ?? "",
      blocked: false,
    };
  } finally {
    fs.rmSync(runTmpDir, { recursive: true, force: true });
    const sessDir = path.join(canonical, ".workspace-tmp", sessionId);
    if (fs.existsSync(sessDir) && fs.readdirSync(sessDir).length === 0) {
      fs.rmSync(sessDir, { recursive: true, force: true });
    }
    const tmpRoot = path.join(canonical, ".workspace-tmp");
    if (fs.existsSync(tmpRoot) && fs.readdirSync(tmpRoot).length === 0) {
      fs.rmSync(tmpRoot, { recursive: true, force: true });
    }
  }
}

export function runSandboxSelfTest(root) {
  const activeRoot = path.resolve(root || process.cwd());
  const failures = [];

  // 1. Negative: outside-root escape, home path, .git/config, and .env must be denied
  const mustDeny = [
    "../outside-escape.txt",
    "~/secret-escape.txt",
    ".git/config",
    ".env",
    "secrets/prod.key",
  ];
  for (const p of mustDeny) {
    const res = assertWorkspaceWriteScope(activeRoot, p);
    if (res.allowed) {
      failures.push(`SANDBOX_CHECK_FAIL: expected DENY for '${p}'`);
    }
  }

  // 2. Positive: scoped workspace path and .env.example must be allowed
  const mustAllow = ["frontend/src/App.tsx", ".env.example", ".workspace-tmp/self-test/out.txt"];
  for (const p of mustAllow) {
    const res = assertWorkspaceWriteScope(activeRoot, p);
    if (!res.allowed) {
      failures.push(`SANDBOX_CHECK_FAIL: expected ALLOW for '${p}' (${res.reason})`);
    }
  }

  // 3. Secret-Blind env sanitization check
  const fakeEnv = {
    PATH: process.env.PATH ?? "",
    GITHUB_TOKEN: "synthetic-redacted-gh-value",
    OPENAI_API_KEY: "synthetic-redacted-api-value",
    AWS_SECRET_ACCESS_KEY: "synthetic-redacted-aws-value",
    CUSTOM_PASSWORD: "synthetic-redacted-pw-value",
  };
  const sanitized = buildSecretBlindEnv(fakeEnv);
  if (
    "GITHUB_TOKEN" in sanitized ||
    "OPENAI_API_KEY" in sanitized ||
    "AWS_SECRET_ACCESS_KEY" in sanitized ||
    "CUSTOM_PASSWORD" in sanitized
  ) {
    failures.push("SANDBOX_CHECK_FAIL: Secret-Blind env failed to strip secret variables");
  }
  if (sanitized.SANDBOX_SECRET_BLIND !== "1") {
    failures.push("SANDBOX_CHECK_FAIL: SANDBOX_SECRET_BLIND marker missing");
  }

  // 4. On-demand Sandbox-as-a-Tool execution & clean .workspace-tmp teardown
  const prevSecret = process.env.SANDBOX_TEST_SECRET_TOKEN;
  process.env.SANDBOX_TEST_SECRET_TOKEN = "leaked-if-not-blind";
  try {
    const execRes = runSandboxedTool(
      process.execPath,
      [
        "-e",
        "console.log(JSON.stringify({ leaked: Boolean(process.env.SANDBOX_TEST_SECRET_TOKEN), blind: process.env.SANDBOX_SECRET_BLIND === '1' }))",
      ],
      { root: activeRoot, sessionId: "sandbox-selftest", timeoutMs: 10000 },
    );
    if (execRes.status !== 0) {
      failures.push(`SANDBOX_CHECK_FAIL: sandboxed node execution exited ${execRes.status}: ${execRes.stderr}`);
    } else {
      const parsed = JSON.parse(execRes.stdout.trim());
      if (parsed.leaked || !parsed.blind) {
        failures.push(`SANDBOX_CHECK_FAIL: child process saw secret env (${execRes.stdout.trim()})`);
      }
    }
  } finally {
    if (prevSecret === undefined) delete process.env.SANDBOX_TEST_SECRET_TOKEN;
    else process.env.SANDBOX_TEST_SECRET_TOKEN = prevSecret;
  }

  const canonical = resolveCanonicalRoot(activeRoot);
  if (fs.existsSync(path.join(canonical, ".workspace-tmp", "sandbox-selftest"))) {
    failures.push("SANDBOX_CHECK_FAIL: sandbox-selftest temp directory was not cleaned up");
  }

  return {
    passed: failures.length === 0,
    backend: detectOsSandboxBackend(),
    failures,
  };
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const args = process.argv.slice(2);
  if (args.includes("--check")) {
    const res = runSandboxSelfTest(root);
    if (!res.passed) {
      for (const f of res.failures) console.error(f);
      process.exit(2);
    }
    console.log(`[PASS] sandbox:check (${res.backend.platform}/${res.backend.backend}, Secret-Blind & boundary verified)`);
    process.exit(0);
  }
  if (args[0] === "exec") {
    const sep = args.indexOf("--");
    const cmdParts = sep !== -1 ? args.slice(sep + 1) : args.slice(1);
    if (cmdParts.length === 0) {
      console.error("Usage: node scripts/sandbox-runner.mjs exec -- <command> [args...]");
      process.exit(2);
    }
    const res = runSandboxedTool(cmdParts[0], cmdParts.slice(1), { root });
    if (res.stdout) process.stdout.write(res.stdout);
    if (res.stderr) process.stderr.write(res.stderr);
    process.exit(res.status);
  }
  console.error("Usage: node scripts/sandbox-runner.mjs <--check | exec -- <cmd> [args...]>");
  process.exit(2);
}
