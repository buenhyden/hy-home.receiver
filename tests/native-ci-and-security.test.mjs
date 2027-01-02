import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { validateConventionalSubject } from "../scripts/ci-runner.mjs";
import {
  classifyUpdateType,
  evaluateBotIdentity,
  evaluateReleaseAge,
  isHighOrCriticalAdvisory,
  parseActionChanges,
} from "../scripts/dependency-bot-pr.mjs";
import {
  evaluateRiskWeightedDiffCoverage,
  parseAddedLinesFromDiff,
  parseLcov,
  resolveLcovPath,
} from "../scripts/eval-diff-coverage.mjs";
import { checkDesignIsolation } from "../scripts/lib/design-isolation.mjs";
import { matchesImpact } from "../scripts/lib/policy-constants.mjs";
import { isScanAccepted, scanBuffer, scanWorkspace, validateSecretScanAllowlist } from "../scripts/lib/secret-scan.mjs";

const REPO_ROOT = path.resolve(import.meta.dirname, "..");

test("matchesImpact POSIX glob matches dotfiles, nested paths, and conservative fallback", () => {
  assert.equal(matchesImpact(["frontend/src/App.tsx"], ["frontend/src/**"]), true);
  assert.equal(matchesImpact(["docs/README.md"], ["frontend/src/**"]), false);
  assert.equal(matchesImpact([".nvmrc"], [".nvmrc"]), true);
  assert.equal(matchesImpact(null, ["frontend/src/**"]), true);
});

test("Conventional Commit and PR title validator strictly enforces .cz.toml", () => {
  const czPath = path.join(REPO_ROOT, ".cz.toml");
  assert.equal(validateConventionalSubject("feat(harness): add native verify:fast", czPath).ok, true);
  assert.equal(validateConventionalSubject("bad title without prefix", czPath).ok, false);
  assert.equal(validateConventionalSubject("Merge pull request #1", czPath, { allowMergeRevert: false }).ok, false);
  assert.equal(validateConventionalSubject("Merge pull request #1", czPath, { allowMergeRevert: true }).ok, true);
});

test("Native secret scanner preserves SCAN_ACCEPTED Vault golden vectors and catches real secrets", () => {
  const vecRel = "modules/vault-receiver/tests/data/item-id-v1.vectors.json";
  const vecBuf = fs.readFileSync(path.join(REPO_ROOT, vecRel));
  assert.equal(isScanAccepted(vecRel, vecBuf), true);
  assert.equal(scanBuffer(vecRel, vecBuf).length, 0);

  const fakeGhToken = `${"ghp"}_${"123456789012345678901234567890123456"}`;
  const syntheticLeak = Buffer.from(`const key = "${fakeGhToken}";\n`, "utf8");
  assert.equal(scanBuffer("src/leak.ts", syntheticLeak).length, 1);

  const allowedLine = Buffer.from(`const key = "${fakeGhToken}"; // pragma: allowlist secret\n`, "utf8");
  assert.equal(scanBuffer("src/safe.ts", allowedLine).length, 0);

  assert.equal(scanWorkspace(REPO_ROOT).length, 0);
  assert.deepEqual(validateSecretScanAllowlist(REPO_ROOT), []);

  // Fail-closed check for missing/malformed secret-scan-allowlist.json
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "allowlist-test-"));
  try {
    assert.ok(validateSecretScanAllowlist(tmpDir).some((e) => e.includes("SECRET_ALLOWLIST_MISSING")));
    fs.mkdirSync(path.join(tmpDir, ".agents/config"), { recursive: true });
    fs.writeFileSync(path.join(tmpDir, ".agents/config/secret-scan-allowlist.json"), '{"schema_version":"0.1","entries":"bad"}', "utf8");
    assert.equal(validateSecretScanAllowlist(tmpDir).length, 2);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("Native design-system isolation passes on repository", () => {
  assert.deepEqual(checkDesignIsolation(REPO_ROOT), []);
});

test("POL-02 dependency-bot-pr enforces 0-day bypass ONLY for high/critical advisories", async () => {
  const policy = JSON.parse(fs.readFileSync(path.join(REPO_ROOT, ".github/dependency-policy.json"), "utf8"));
  assert.equal(isHighOrCriticalAdvisory({ severity: "high" }, policy), true);
  assert.equal(isHighOrCriticalAdvisory({ severity: "critical" }, policy), true);
  assert.equal(isHighOrCriticalAdvisory({ severity: "moderate", cvss: { score: 5.5 } }, policy), false);
  assert.equal(isHighOrCriticalAdvisory({ severity: "low", cvss: { score: 3.1 } }, policy), false);
  assert.equal(isHighOrCriticalAdvisory({ severity: "unknown", cvss: { score: 7.5 } }, policy), true);

  const diff = [
    "@@ -1 +1 @@",
    "-      - uses: actions/checkout@1111111111111111111111111111111111111111 # v7.0.0",
    "+      - uses: actions/checkout@2222222222222222222222222222222222222222 # v7.0.1",
  ].join("\n");
  const { changes, errors } = parseActionChanges(diff);
  assert.equal(errors.length, 0);
  assert.equal(classifyUpdateType(changes[0]), "patch");

  const now = new Date("2027-01-02T12:00:00Z");
  const oneHourAgo = "2027-01-02T11:00:00Z";
  const mockFetch = (severity) => async (url) => {
    if (url.includes("/commits/")) {
      return { sha: "2222222222222222222222222222222222222222", commit: { committer: { date: oneHourAgo } } };
    }
    if (url.includes("/releases/tags/")) {
      return { published_at: oneHourAgo, immutable: true };
    }
    if (url.includes("/advisories")) {
      return [
        {
          type: "reviewed",
          withdrawn_at: null,
          severity,
          vulnerabilities: [
            {
              package: { ecosystem: "actions", name: "actions/checkout" },
              first_patched_version: "7.0.1",
              vulnerable_version_range: "< 7.0.1",
            },
          ],
        },
      ];
    }
    return null;
  };

  // High advisory -> 0-day bypass passes immediately
  const highErrs = await evaluateReleaseAge(changes, policy, now, mockFetch("high"), new Date(oneHourAgo));
  assert.equal(highErrs.length, 0);

  // Moderate advisory -> retains 7-day cooldown and fails at 1 hour
  const modErrs = await evaluateReleaseAge(changes, policy, now, mockFetch("moderate"), new Date(oneHourAgo));
  assert.equal(modErrs.length, 1);
  assert.ok(modErrs[0].includes("cooldown 7 days"));

  // Identity check rejects spoofed bot branch
  const spoof = evaluateBotIdentity(
    { author: "evil", author_id: "1", author_type: "User", head_repo: "a/b", base_repo: "a/b", head_ref: "dependabot/x", base_ref: "main" },
    [],
    policy,
  );
  assert.ok(Array.isArray(spoof) && spoof.length > 0);
});

test("Risk-Weighted PR Diff Coverage parses LCOV and applies high/medium weights", () => {
  const lcov = [
    "SF:modules/vault-receiver/src/lib.rs",
    "DA:10,2",
    "DA:11,0",
    "LF:2",
    "LH:1",
    "end_of_record",
    "SF:frontend/src/App.tsx",
    "DA:5,3",
    "LF:1",
    "LH:1",
    "end_of_record",
  ].join("\n");
  const parsed = parseLcov(lcov);
  assert.equal(parsed.totalLf, 3);
  assert.equal(parsed.totalLh, 2);

  const diff = [
    "+++ b/modules/vault-receiver/src/lib.rs",
    "@@ -10,0 +10,2 @@",
    "+let a = 1;",
    "+let b = 2;",
    "+++ b/frontend/src/App.tsx",
    "@@ -5,0 +5,1 @@",
    "+return <div />;",
  ].join("\n");
  const added = parseAddedLinesFromDiff(diff);
  const res = evaluateRiskWeightedDiffCoverage(added, parsed.records, 80);
  // High (1.5 hit / 3.0 total) + Medium (1.0 hit / 1.0 total) = 2.5 / 4.0 = 62.5% -> fails >= 80%
  assert.equal(res.passed, false);
  assert.equal(Number(res.score.toFixed(1)), 62.5);

  // Resolve --lcov paths relative to process.cwd() (e.g., src-tauri/ and frontend/ in nightly.yml)
  assert.equal(
    resolveLcovPath("../lcov-rust.info", path.join(REPO_ROOT, "src-tauri")),
    path.join(REPO_ROOT, "lcov-rust.info"),
  );
  assert.equal(
    resolveLcovPath("coverage/lcov.info", path.join(REPO_ROOT, "frontend")),
    path.join(REPO_ROOT, "frontend", "coverage", "lcov.info"),
  );
});
