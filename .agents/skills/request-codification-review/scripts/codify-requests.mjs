#!/usr/bin/env node
// Native Node 26 ESM Periodic Request -> Governance/Skill Codification Analyzer.
// Enforces recurrence threshold (>=2), 0-token native code first, similar-skill merge check,
// and 30-day stale-rule pruning.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export function classifyPromotionTarget(candidateText) {
  const lower = String(candidateText ?? "").toLowerCase();
  if (/(?:forbid|block|deny|lint|format|schema|exit 2|secret|path|temp|filename)/.test(lower)) {
    return "zero-token-native-code";
  }
  if (/(?:procedure|workflow|audit|check|verify|script|report|migrate)/.test(lower)) {
    return "on-demand-skill";
  }
  if (/(?:frontend|src-tauri|modules|ipc|theme|golden vector)/.test(lower)) {
    return "conditional-rule";
  }
  return "governance-adr";
}

export function findSimilarSkill(candidateText, existingSkills) {
  const tokens = new Set(
    String(candidateText ?? "")
      .toLowerCase()
      .split(/[^a-z0-9]+/)
      .filter((w) => w.length >= 4),
  );
  let best = null;
  let bestScore = 0;
  for (const skill of existingSkills) {
    const skillTokens = skill.toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length >= 3);
    const hits = skillTokens.filter((t) => tokens.has(t)).length;
    if (hits > bestScore) {
      bestScore = hits;
      best = skill;
    }
  }
  return bestScore > 0 ? best : null;
}

export function analyzeCodification(root, { minRecurrence = 2, staleDays = 30, nowMs = Date.now() } = {}) {
  const existingSkills = [];
  const skillsDir = path.join(root, ".agents/skills");
  if (fs.existsSync(skillsDir)) {
    for (const ent of fs.readdirSync(skillsDir, { withFileTypes: true })) {
      if (ent.isDirectory()) existingSkills.push(ent.name);
    }
  }

  // 1. Collect codification candidates from .workspace-sessions/*/briefs/RB-*.md
  const counts = new Map();
  const sessionsDir = path.join(root, ".workspace-sessions");
  if (fs.existsSync(sessionsDir)) {
    for (const sess of fs.readdirSync(sessionsDir, { withFileTypes: true })) {
      if (!sess.isDirectory()) continue;
      const briefsDir = path.join(sessionsDir, sess.name, "briefs");
      if (!fs.existsSync(briefsDir)) continue;
      for (const file of fs.readdirSync(briefsDir).filter((f) => /^RB-\d+\.md$/.test(f))) {
        const text = fs.readFileSync(path.join(briefsDir, file), "utf8");
        const sec = text.split(/##\s+.*Codification Candidate/i)[1] ?? "";
        for (const line of sec.split(/\r?\n/)) {
          const m = /^[-*]\s+(?:Candidate:\s*)?(.+)$/i.exec(line.trim());
          if (!m) continue;
          const key = m[1].trim().toLowerCase();
          if (!key || key === "none") continue;
          counts.set(key, (counts.get(key) ?? 0) + 1);
        }
      }
    }
  }

  const promotions = [];
  for (const [pattern, count] of counts.entries()) {
    if (count >= minRecurrence) {
      const target = classifyPromotionTarget(pattern);
      const mergeInto = target === "on-demand-skill" ? findSimilarSkill(pattern, existingSkills) : null;
      promotions.push({ pattern, count, target, mergeInto, merge_target: mergeInto });
    }
  }

  // 1b. Always-on instruction budget check (HUB R3: AGENTS.md <= 120 lines, CLAUDE.md <= 25 lines)
  const budgetWarnings = [];
  for (const [rel, maxLines] of [
    ["AGENTS.md", 120],
    ["CLAUDE.md", 25],
  ]) {
    const abs = path.join(root, rel);
    if (fs.existsSync(abs)) {
      const lineCount = fs.readFileSync(abs, "utf8").split(/\r?\n/).length;
      if (lineCount > maxLines) {
        budgetWarnings.push({ path: rel, lines: lineCount, maxLines });
      }
    }
  }

  // 2. Detect stale rules/hooks unused >= staleDays
  const staleRules = [];
  const ruleDirs = [".agents/rules", ".agents/local/rules", ".claude/rules"];
  const staleCutoffMs = nowMs - staleDays * 86400 * 1000;
  for (const relDir of ruleDirs) {
    const absDir = path.join(root, relDir);
    if (!fs.existsSync(absDir)) continue;
    for (const file of fs.readdirSync(absDir).filter((f) => f.endsWith(".md"))) {
      const absFile = path.join(absDir, file);
      const stat = fs.statSync(absFile);
      const text = fs.readFileSync(absFile, "utf8");
      const lastAct = /last_activated:\s*["']?(\d{4}-\d{2}-\d{2})["']?/.exec(text);
      const refMs = lastAct ? Date.parse(`${lastAct[1]}T00:00:00Z`) : stat.mtimeMs;
      if (refMs < staleCutoffMs) {
        staleRules.push({
          path: `${relDir}/${file}`,
          daysSinceActivity: Math.floor((nowMs - refMs) / 86400000),
          recommendation: "review-for-prune-or-consolidate",
        });
      }
    }
  }

  return {
    cadence: "weekly",
    minRecurrence,
    staleDays,
    scannedCandidates: counts.size,
    promotions,
    staleRules,
    budgetWarnings,
  };
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../..");
  const jsonMode = process.argv.includes("--json");
  const report = analyzeCodification(root);
  if (jsonMode) {
    console.log(JSON.stringify(report, null, 2));
  } else {
    console.log(
      `request-codification-review (${report.cadence}): candidates=${report.scannedCandidates}, promotions=${report.promotions.length}, staleRules=${report.staleRules.length}`,
    );
    for (const p of report.promotions) {
      const merge = p.mergeInto ? ` (merge into existing skill: ${p.mergeInto})` : "";
      console.log(`  [PROMOTE -> ${p.target}] (${p.count}x) ${p.pattern}${merge}`);
    }
    for (const s of report.staleRules) {
      console.log(`  [STALE >=${report.staleDays}d] ${s.path} (${s.daysSinceActivity}d)`);
    }
  }
}
