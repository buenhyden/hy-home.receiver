#!/usr/bin/env node
// Native Node 26 ESM Risk-Weighted PR Diff Coverage & LCOV Integrity Validator.
// Supports both Rust (cargo-llvm-cov) and Frontend (Vitest V8) LCOV outputs.

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { normalizeRel } from "./lib/policy-constants.mjs";

export const RISK_WEIGHTS = Object.freeze([
  {
    tier: "high",
    weight: 1.5,
    minThreshold: 90,
    patterns: [
      /^modules\/https-client\/src\//,
      /^modules\/vault-receiver\/src\//,
      /^src-tauri\/src\/(?:commands|security|tokens|settings)\b/,
      /^scripts\/hooks\/pre-tool-use\.mjs$/,
      /^scripts\/lib\/secret-scan\.mjs$/,
      /^scripts\/dependency-bot-pr\.mjs$/,
    ],
  },
  {
    tier: "medium",
    weight: 1.0,
    minThreshold: 80,
    patterns: [/^modules\/wiki\/src\//, /^src-tauri\/src\//, /^frontend\/src\//, /^scripts\//],
  },
  {
    tier: "low",
    weight: 0.5,
    minThreshold: 50,
    patterns: [/^frontend\/src\/styles\//, /\.d\.ts$/],
  },
]);

export function classifyRisk(relPath) {
  const norm = normalizeRel(relPath);
  for (const rule of RISK_WEIGHTS) {
    if (rule.patterns.some((rx) => rx.test(norm))) return rule;
  }
  return { tier: "medium", weight: 1.0, minThreshold: 80 };
}

export function parseLcov(lcovText, rootPrefix = "") {
  const records = new Map();
  let currentFile = null;
  let totalLf = 0;
  let totalLh = 0;
  let lfCount = 0;
  let lhCount = 0;

  for (const rawLine of lcovText.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (line.startsWith("SF:")) {
      let sf = normalizeRel(line.slice(3));
      const normRoot = normalizeRel(rootPrefix);
      if (normRoot && sf.toLowerCase().startsWith(`${normRoot.toLowerCase()}/`)) {
        sf = sf.slice(normRoot.length + 1);
      }
      currentFile = sf;
      if (!records.has(currentFile)) records.set(currentFile, new Map());
    } else if (line.startsWith("DA:") && currentFile) {
      const [lineNoStr, hitsStr] = line.slice(3).split(",");
      const lineNo = Number.parseInt(lineNoStr, 10);
      const hits = Number.parseInt(hitsStr, 10);
      if (Number.isInteger(lineNo) && Number.isInteger(hits) && hits >= 0) {
        records.get(currentFile).set(lineNo, hits);
      }
    } else if (line.startsWith("LF:")) {
      const v = Number.parseInt(line.slice(3), 10);
      if (!Number.isInteger(v) || v < 0) throw new Error(`Invalid LF record: ${line}`);
      totalLf += v;
      lfCount += 1;
    } else if (line.startsWith("LH:")) {
      const v = Number.parseInt(line.slice(3), 10);
      if (!Number.isInteger(v) || v < 0) throw new Error(`Invalid LH record: ${line}`);
      totalLh += v;
      lhCount += 1;
    } else if (line === "end_of_record") {
      currentFile = null;
    }
  }

  if (lfCount === 0 || lfCount !== lhCount || totalLf <= 0 || totalLh > totalLf) {
    throw new Error(`Invalid LCOV totals: lfCount=${lfCount} lhCount=${lhCount} LH=${totalLh} LF=${totalLf}`);
  }
  return { records, totalLf, totalLh, pct: (100 * totalLh) / totalLf };
}

export function parseAddedLinesFromDiff(diffText) {
  const added = new Map();
  let currentFile = null;
  let newLine = 0;
  for (const line of diffText.split(/\r?\n/)) {
    if (line.startsWith("+++ b/")) {
      currentFile = normalizeRel(line.slice(6));
      if (!added.has(currentFile)) added.set(currentFile, new Set());
    } else if (line.startsWith("@@ ")) {
      const m = /\+(\d+)/.exec(line);
      if (m) newLine = Number.parseInt(m[1], 10);
    } else if (currentFile && line.startsWith("+") && !line.startsWith("+++")) {
      added.get(currentFile).add(newLine);
      newLine += 1;
    } else if (currentFile && !line.startsWith("-")) {
      newLine += 1;
    }
  }
  return added;
}

export function evaluateRiskWeightedDiffCoverage(addedByFile, lcovRecords, minScore = 80) {
  let weightedTotal = 0;
  let weightedCovered = 0;
  const details = [];

  for (const [rel, lines] of addedByFile.entries()) {
    const fileCov = lcovRecords.get(rel);
    if (!fileCov) continue;
    const risk = classifyRisk(rel);
    let fileExec = 0;
    let fileHit = 0;
    for (const ln of lines) {
      if (fileCov.has(ln)) {
        fileExec += 1;
        weightedTotal += risk.weight;
        if (fileCov.get(ln) > 0) {
          fileHit += 1;
          weightedCovered += risk.weight;
        }
      }
    }
    if (fileExec > 0) {
      details.push({
        file: rel,
        tier: risk.tier,
        weight: risk.weight,
        hit: fileHit,
        executable: fileExec,
        pct: (100 * fileHit) / fileExec,
      });
    }
  }

  if (weightedTotal === 0) {
    return { score: 100, passed: true, weightedTotal: 0, weightedCovered: 0, details };
  }
  const score = (100 * weightedCovered) / weightedTotal;
  return { score, passed: score >= minScore, weightedTotal, weightedCovered, details };
}

export function resolveLcovPath(rawPath, cwd = process.cwd()) {
  return path.resolve(cwd, rawPath);
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const args = process.argv.slice(2);
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const lcovPaths = [];
  let diffBase = null;
  let minScore = 80;
  for (let i = 0; i < args.length; i += 1) {
    if (args[i] === "--lcov" && args[i + 1]) lcovPaths.push(args[++i]);
    else if (args[i] === "--base" && args[i + 1]) diffBase = args[++i];
    else if (args[i] === "--min" && args[i + 1]) minScore = Number(args[++i]);
  }
  if (lcovPaths.length === 0) {
    console.error("Usage: node scripts/eval-diff-coverage.mjs --lcov <path> [--lcov <path2>] [--base <ref>] [--min 80]");
    process.exit(2);
  }
  const merged = new Map();
  for (const p of lcovPaths) {
    const abs = resolveLcovPath(p);
    if (!fs.existsSync(abs)) {
      console.error(`LCOV_MISSING: ${abs}`);
      process.exit(1);
    }
    const parsed = parseLcov(fs.readFileSync(abs, "utf8"), root);
    console.log(`LCOV ${normalizeRel(path.relative(root, abs))}: LH=${parsed.totalLh} / LF=${parsed.totalLf} (${parsed.pct.toFixed(2)}%)`);
    for (const [file, lineMap] of parsed.records.entries()) {
      merged.set(file, lineMap);
    }
  }
  if (diffBase) {
    const diffText = execFileSync("git", ["-c", "safe.directory=*", "diff", "--unified=0", `${diffBase}...HEAD`], {
      cwd: root,
      encoding: "utf8",
      maxBuffer: 32 * 1024 * 1024,
    });
    const added = parseAddedLinesFromDiff(diffText);
    const result = evaluateRiskWeightedDiffCoverage(added, merged, minScore);
    console.log(`Risk-Weighted Diff Coverage: ${result.score.toFixed(2)}% (threshold >= ${minScore}%, files=${result.details.length})`);
    if (!result.passed) {
      console.error(`DIFF_COVERAGE_BELOW_THRESHOLD: ${result.score.toFixed(2)}% < ${minScore}%`);
      process.exit(1);
    }
  }
}
