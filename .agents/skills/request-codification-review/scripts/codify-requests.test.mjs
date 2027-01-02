import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { analyzeCodification, classifyPromotionTarget, findSimilarSkill } from "./codify-requests.mjs";

test("prioritizes zero-token native code before skill/rule/governance", () => {
  assert.equal(classifyPromotionTarget("Block forbidden GEMINI.md filename with exit 2"), "zero-token-native-code");
  assert.equal(classifyPromotionTarget("Audit weekly doc links workflow"), "on-demand-skill");
  assert.equal(classifyPromotionTarget("Enforce frontend console theme token"), "conditional-rule");
  assert.equal(classifyPromotionTarget("Define quarterly architectural boundary policy"), "governance-adr");
});

test("detects recurring candidates (>=2), similar skill merge, and 30-day stale rules", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "codify-test-"));
  try {
    fs.mkdirSync(path.join(dir, ".agents/skills/doc-hygiene-auditor"), { recursive: true });
    fs.mkdirSync(path.join(dir, ".agents/local/rules"), { recursive: true });
    fs.mkdirSync(path.join(dir, ".workspace-sessions/s1/briefs"), { recursive: true });

    const brief = "## Periodic/Immediate Codification Candidate\n- Candidate: audit hygiene procedure for docs\n";
    fs.writeFileSync(path.join(dir, ".workspace-sessions/s1/briefs/RB-0001.md"), brief, "utf8");
    fs.writeFileSync(path.join(dir, ".workspace-sessions/s1/briefs/RB-0002.md"), brief, "utf8");
    fs.writeFileSync(
      path.join(dir, ".agents/local/rules/old-rule.md"),
      "---\nlast_activated: \"2026-11-01\"\n---\n# Old Rule\n",
      "utf8",
    );

    const nowMs = Date.parse("2027-01-02T00:00:00Z");
    const res = analyzeCodification(dir, { minRecurrence: 2, staleDays: 30, nowMs });
    assert.equal(res.promotions.length, 1);
    assert.equal(res.promotions[0].target, "on-demand-skill");
    assert.equal(res.promotions[0].mergeInto, "doc-hygiene-auditor");
    assert.equal(res.staleRules.length, 1);
    assert.equal(res.staleRules[0].path, ".agents/local/rules/old-rule.md");
    assert.equal(findSimilarSkill("audit hygiene docs", ["doc-hygiene-auditor"]), "doc-hygiene-auditor");
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
