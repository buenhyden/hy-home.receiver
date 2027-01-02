#!/usr/bin/env node
// Single root ultra-fast native verification gate (`npm run verify:fast`) for hy-home.receiver.
// Exit codes:
//   0 = all applicable gates PASS
//   2 = deterministic policy violation (forbidden legacy dirs/files, leftover .workspace-tmp,
//       foreign .py/.sh scripts when strict-native is on, legacy model names, atomic task violations)
//   1 = tool/build/test/link failure

import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { checkDesignIsolation } from "./lib/design-isolation.mjs";
import {
  FORBIDDEN_INSTRUCTION_FILES,
  FORBIDDEN_LEGACY_DIRS,
  LEGACY_MODEL_PATTERNS,
  SKIP_WALK_DIRS,
  normalizeRel,
} from "./lib/policy-constants.mjs";
import { scanWorkspace, validateSecretScanAllowlist } from "./lib/secret-scan.mjs";

const ATOMIC_TASK_REQUIRED_FIELDS = Object.freeze([
  "Status",
  "Risk Tier",
  "Depends On",
  "Design Ref",
  "Context Inputs",
  "Allowed Touch Paths",
  "Deterministic Verify Command",
  "Done Criteria",
]);

const TEMP_FILENAME_RE = /(?:^|\/)(?:tmp_[^/]+|[^/]+\.bak|[^/]+ copy\.[^/]+)$/i;

function walkFiles(root, { includeTempCheck = true } = {}) {
  const files = [];
  const dirs = [];
  function visit(current) {
    for (const entry of fs.readdirSync(current, { withFileTypes: true })) {
      const full = path.join(current, entry.name);
      const rel = normalizeRel(path.relative(root, full));
      if (entry.isDirectory()) {
        if (entry.name === ".workspace-tmp" && includeTempCheck) {
          dirs.push(rel);
          continue;
        }
        if (SKIP_WALK_DIRS.has(entry.name)) continue;
        dirs.push(rel);
        visit(full);
      } else if (entry.isFile() || entry.isSymbolicLink()) {
        files.push(rel);
      }
    }
  }
  visit(root);
  return { files, dirs };
}

export function checkForbiddenLayout(root) {
  const violations = [];
  const { files, dirs } = walkFiles(root);

  for (const dir of dirs) {
    const segs = dir.split("/");
    for (const forbidden of FORBIDDEN_LEGACY_DIRS) {
      if (dir === forbidden || dir.startsWith(`${forbidden}/`) || segs.includes(forbidden)) {
        violations.push(`FORBIDDEN_DIR: ${dir} (allowed agent dirs: .agents, .claude, .codex only)`);
      }
    }
    if (dir === ".workspace-tmp") {
      violations.push("LEFTOVER_TMP_DIR: .workspace-tmp must be completely deleted before completion");
    }
  }
  for (const file of files) {
    const base = file.split("/").pop() ?? "";
    if (FORBIDDEN_INSTRUCTION_FILES.includes(base)) {
      violations.push(`FORBIDDEN_FILE: ${file} (allowed instruction files: AGENTS.md and CLAUDE.md only)`);
    }
    if (TEMP_FILENAME_RE.test(file)) {
      violations.push(`TEMP_FILENAME: ${file} (remove temporary or backup files)`);
    }
  }
  return violations;
}

export function checkForeignScripts(root) {
  const violations = [];
  const { files } = walkFiles(root, { includeTempCheck: false });
  for (const rel of files) {
    if (rel.endsWith(".py") || rel.endsWith(".sh")) {
      violations.push(`FOREIGN_SCRIPT: ${rel} (hy-home.receiver native stack is Rust + Node 26 ESM only)`);
    }
  }
  return violations;
}

export function checkInstructionRouters(root) {
  const errors = [];
  const { files } = walkFiles(root, { includeTempCheck: false });
  for (const rel of files) {
    const base = rel.split("/").pop();
    if (base === "AGENTS.md") {
      const lines = fs.readFileSync(path.join(root, rel), "utf8").split(/\r?\n/);
      const maxLines = rel === "AGENTS.md" ? 110 : 90;
      if (lines.length > maxLines) {
        errors.push(`ROUTER_TOO_LONG: ${rel} has ${lines.length} lines (max ${maxLines})`);
      }
      if (rel !== "AGENTS.md") {
        const text = lines.join("\n");
        if (/override.*(?:secret|main|protected\s+branch|tier\s*3|workspace-tmp)/i.test(text)) {
          errors.push(`ROUTER_INVARIANT_OVERRIDE: ${rel} attempts to override a root security invariant`);
        }
      }
    } else if (base === "CLAUDE.md" && rel === "CLAUDE.md") {
      const text = fs.readFileSync(path.join(root, rel), "utf8");
      if (!text.includes("@AGENTS.md")) {
        errors.push("CLAUDE_WRAPPER_MISSING_IMPORT: root CLAUDE.md must reference @AGENTS.md");
      }
    }
  }
  return errors;
}

export function checkModelLineup(root) {
  const violations = [];
  const surfaces = [".agents", ".claude", ".codex"];
  for (const dir of surfaces) {
    const abs = path.join(root, dir);
    if (!fs.existsSync(abs)) continue;
    const { files } = walkFiles(abs, { includeTempCheck: false });
    for (const subRel of files) {
      if (!/\.(?:md|json|toml|yaml|yml)$/i.test(subRel)) continue;
      const full = path.join(abs, subRel);
      const text = fs.readFileSync(full, "utf8");
      for (const rx of LEGACY_MODEL_PATTERNS) {
        const m = rx.exec(text);
        if (m) {
          violations.push(`LEGACY_MODEL: ${dir}/${subRel} mentions obsolete model '${m[0]}'`);
        }
      }
    }
  }
  return violations;
}

export function lintAtomicTasksMarkdown(relPath, text) {
  const errors = [];
  if (!/^\s*##\s+Task\s+/m.test(text) && !/\*\*Allowed Touch Paths\*\*/i.test(text)) {
    return errors;
  }
  const sections = text.split(/(?=^##\s+Task\b)/m).filter((s) => /^##\s+Task\b/.test(s));
  for (const block of sections) {
    const header = block.split(/\r?\n/)[0].trim();
    for (const field of ATOMIC_TASK_REQUIRED_FIELDS) {
      const rx = new RegExp(`(?:\\*\\*${field}\\*\\*|^[-*]\\s*${field}\\s*:|^\\|\\s*${field}\\s*\\|)`, "im");
      if (!rx.test(block)) {
        errors.push(`ATOMIC_TASK_MISSING_FIELD: ${relPath} (${header}) missing '${field}'`);
      }
    }
    const touchMatch = /Allowed Touch Paths[^\n]*([^\n]*)/i.exec(block);
    if (touchMatch && /\*\*\/\*/.test(touchMatch[0])) {
      errors.push(`ATOMIC_TASK_UNBOUNDED_SCOPE: ${relPath} (${header}) forbids '**/*' in Allowed Touch Paths`);
    }
  }
  return errors;
}

export function checkMarkdownLinks(root) {
  const broken = [];
  const { files } = walkFiles(root, { includeTempCheck: false });
  const linkRe = /\[[^\]]*\]\(([^)#\s]+)/g;
  for (const rel of files) {
    if (!rel.endsWith(".md") || rel.startsWith("docs/98.archive/")) continue;
    const full = path.join(root, rel);
    const stripped = fs.readFileSync(full, "utf8").replace(/```[\s\S]*?```/g, "");
    let m;
    while ((m = linkRe.exec(stripped)) !== null) {
      const href = m[1];
      if (/^(?:https?:|mailto:|file:|#|data:)/i.test(href)) continue;
      const target = path.resolve(path.dirname(full), href);
      if (!fs.existsSync(target)) {
        broken.push(`${rel} -> ${href}`);
      }
    }
  }
  return broken;
}

function getChangedFiles(root) {
  try {
    const out = execFileSync(
      "git",
      ["-c", "safe.directory=*", "status", "--porcelain", "-z"],
      { cwd: root, encoding: "utf8" },
    );
    return out
      .split("\0")
      .filter(Boolean)
      .map((line) => normalizeRel(line.slice(3)));
  } catch {
    return null;
  }
}

function runCmd(cmd, args, cwd, label) {
  const isWinBatch = process.platform === "win32" && (cmd === "npm" || cmd === "npx");
  const actualCmd = isWinBatch ? "cmd.exe" : cmd;
  const actualArgs = isWinBatch ? ["/d", "/s", "/c", cmd, ...args] : args;
  const proc = spawnSync(actualCmd, actualArgs, { cwd, stdio: "inherit" });
  if (proc.status !== 0) {
    console.error(`[FAIL] ${label} (exit=${proc.status ?? 1})`);
    return proc.status ?? 1;
  }
  console.log(`[PASS] ${label}`);
  return 0;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const args = new Set(process.argv.slice(2));
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const runAll = args.has("--all");
  const harnessOnly = args.has("--harness-only");
  const strictNative = args.has("--strict-native") || !fs.existsSync(path.join(root, "scripts/project/checks.py"));
  const withRustTests = args.has("--with-rust-tests") || runAll;
  const changed = runAll ? null : getChangedFiles(root);

  // 1. Hard Policy Gates (exit 2 on violation)
  const policyViolations = [
    ...checkForbiddenLayout(root),
    ...(strictNative ? checkForeignScripts(root) : []),
    ...checkInstructionRouters(root),
    ...checkModelLineup(root),
    ...validateSecretScanAllowlist(root),
  ];

  // Atomic tasks.md linting on any tasks.md files
  const { files: allFiles } = walkFiles(root, { includeTempCheck: false });
  for (const rel of allFiles) {
    if (/(?:^|\/)tasks\.md$/i.test(rel)) {
      policyViolations.push(...lintAtomicTasksMarkdown(rel, fs.readFileSync(path.join(root, rel), "utf8")));
    }
  }

  if (policyViolations.length > 0) {
    for (const v of policyViolations) {
      console.error(`[BLOCKED] ${v}`);
    }
    process.exit(2);
  }
  console.log("[PASS] layout, instruction routers, 2027.01.01 model lineup, and atomic tasks policy gates");

  // 2. Relative links, secret scan, design isolation, and projection drift
  const brokenLinks = checkMarkdownLinks(root);
  if (brokenLinks.length > 0) {
    for (const b of brokenLinks) console.error(`BROKEN_LINK: ${b}`);
    process.exit(1);
  }
  console.log("[PASS] relative Markdown links (0 broken)");

  const secrets = scanWorkspace(root, { stagedOnly: false });
  if (secrets.length > 0) {
    for (const s of secrets) console.error(`SECRET_SCAN_FAILED: ${s.path}:${s.line} (${s.rule})`);
    process.exit(1);
  }
  console.log("[PASS] native secret scan (SCAN_ACCEPTED golden vectors verified)");

  const designFindings = checkDesignIsolation(root);
  if (designFindings.length > 0) {
    for (const f of designFindings) console.error(`DESIGN_ISOLATION: ${f}`);
    process.exit(1);
  }
  console.log("[PASS] design-system isolation");

  if (fs.existsSync(path.join(root, "scripts/render-projections.mjs"))) {
    const rc = runCmd(process.execPath, [path.join(root, "scripts/render-projections.mjs"), "--check"], root, "provider projections check");
    if (rc !== 0) process.exit(rc);
  }

  // 3. Impact-filtered native Frontend & Rust fast checks (skipped when invoked under ci-runner --harness-only)
  const touchFrontend =
    !harnessOnly && (runAll || changed === null || changed.some((f) => f.startsWith("frontend/") || f === ".nvmrc"));
  const touchRust =
    !harnessOnly &&
    (runAll ||
      changed === null ||
      changed.some((f) => f.startsWith("src-tauri/") || f.startsWith("modules/") || f === "rust-toolchain.toml"));

  if (touchFrontend && fs.existsSync(path.join(root, "frontend/node_modules"))) {
    const rc = runCmd("npm", ["run", "verify:fast"], path.join(root, "frontend"), "frontend verify:fast");
    if (rc !== 0) process.exit(rc);
  } else if (touchFrontend) {
    console.log("[SKIP] frontend/node_modules not installed in this checkout (run npm --prefix frontend ci)");
  }

  if (touchRust) {
    const fmtRc = runCmd("cargo", ["fmt", "--check"], path.join(root, "src-tauri"), "rust cargo fmt --check");
    if (fmtRc !== 0) process.exit(fmtRc);
    if (withRustTests) {
      const testRc = runCmd("cargo", ["test", "--locked", "-q"], path.join(root, "src-tauri"), "rust cargo test --locked -q");
      if (testRc !== 0) process.exit(testRc);
    }
  }

  console.log("[PASS] hy-home.receiver native verify:fast complete");
}
