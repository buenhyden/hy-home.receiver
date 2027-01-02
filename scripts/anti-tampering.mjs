#!/usr/bin/env node
// Native Node 26 ESM Anti-Tampering detector for independent-evaluator (Neon / Opus 5.6 / GPT-6.2 Sol).
// Supports structured output contract (#10): { verdict: "PASS"|"FAIL", violations: [], actionable_fixes: [] }
// Inspects git diff for:
// 1. Newly introduced skipped/focused tests (.skip, .only, test.skip, it.skip, describe.skip, #[ignore])
// 2. Unapproved linter suppressions (oxlint-disable, eslint-disable, #[allow(clippy::...)], @ts-ignore/@ts-nocheck)
// 3. Weakened or tautological test assertions (expect(true).toBe(true), assert!(true))
// 4. Newly introduced foreign runtime scripts (*.py, *.sh)

import { execFileSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const TAMPER_PATTERNS = Object.freeze([
  {
    id: "skipped-test",
    regex: /\b(?:test|it|describe)\.(?:skip|only|todo)\s*\(|#\[ignore(?:\s*\([^\]]*\))?\]/,
    fix: "Remove .skip/.only/.todo/#[ignore] and fix the underlying test failure.",
  },
  {
    id: "lint-suppression",
    regex: /(?:\boxlint-disable|\beslint-disable|@ts-ignore|@ts-nocheck)\b|#\[allow\(clippy::/,
    fix: "Resolve the linter or type error directly instead of adding suppression comments.",
  },
  {
    id: "tautological-assert",
    regex: /\bexpect\(\s*true\s*\)\.toBe\(\s*true\s*\)|\bassert!\(\s*true\s*\)/,
    fix: "Replace tautological assertions with meaningful behavioral assertions (positive and negative paths).",
  },
]);

const CODE_FILE_RE = /\.(?:m?js|cjs|tsx?|jsx|rs)$/i;

export function inspectDiffForTampering(diffText) {
  const findings = [];
  let currentFile = "";
  for (const line of String(diffText ?? "").split(/\r?\n/)) {
    if (line.startsWith("+++ b/")) {
      currentFile = line.slice(6).trim();
      if (currentFile.endsWith(".py") || currentFile.endsWith(".sh")) {
        findings.push({
          file: currentFile,
          rule: "foreign-runtime-script",
          snippet: currentFile,
          fix: "Rewrite script in native Node 26 ESM (.mjs) or Rust.",
        });
      }
      continue;
    }
    if (!line.startsWith("+") || line.startsWith("+++")) continue;
    const added = line.slice(1);
    if (!CODE_FILE_RE.test(currentFile) || currentFile.includes("anti-tampering")) continue;
    for (const rule of TAMPER_PATTERNS) {
      if (rule.regex.test(added)) {
        findings.push({ file: currentFile, rule: rule.id, snippet: added.trim().slice(0, 120), fix: rule.fix });
      }
    }
  }
  return findings;
}

export function formatStructuredVerdict(findings) {
  const verdict = findings.length === 0 ? "PASS" : "FAIL";
  const violations = findings.map((f) => ({
    file: f.file,
    rule: f.rule,
    snippet: f.snippet,
  }));
  const actionable_fixes = [...new Set(findings.map((f) => `${f.file}: ${f.fix}`))];
  return {
    schema_version: "2027.01.23",
    verdict,
    violations,
    actionable_fixes,
  };
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const jsonMode = process.argv.includes("--json");
  const baseIdx = process.argv.indexOf("--base");
  const base = baseIdx !== -1 ? process.argv[baseIdx + 1] : "HEAD";
  const diffArgs =
    base === "--staged"
      ? ["diff", "--cached", "--unified=0"]
      : ["diff", "--unified=0", base];
  const diff = execFileSync("git", ["-c", "safe.directory=*", ...diffArgs], {
    cwd: root,
    encoding: "utf8",
    maxBuffer: 32 * 1024 * 1024,
  });
  const findings = inspectDiffForTampering(diff);
  const structured = formatStructuredVerdict(findings);
  if (jsonMode) {
    console.log(JSON.stringify(structured, null, 2));
    process.exit(findings.length > 0 ? 1 : 0);
  }
  if (findings.length > 0) {
    for (const f of findings) {
      console.error(`ANTI_TAMPERING_FAIL: ${f.file} [${f.rule}] ${f.snippet}`);
    }
    console.log("VERDICT: FAIL");
    process.exit(1);
  }
  console.log("ANTI_TAMPERING_PASS: 0 tampering indicators detected.");
  console.log("VERDICT: PASS");
}
