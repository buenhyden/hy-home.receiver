import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { buildNotice, buildStatus, readFeedbackRecord, writeFeedbackDecision } from "./template-feedback.mjs";

function cleanGitEnv(extra = {}) {
  const env = {};
  for (const [k, v] of Object.entries(process.env)) {
    if (!k.startsWith("GIT_")) env[k] = v;
  }
  return { ...env, ...extra };
}

function makeRepo() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "tf-node-test-"));
  const g = (...a) => execFileSync("git", ["-c", "safe.directory=*", ...a], { cwd: dir, env: cleanGitEnv() });
  g("init", "-q");
  g("config", "user.name", "t");
  g("config", "user.email", "t@example.com");
  g("config", "core.hooksPath", "/dev/null");
  return dir;
}

function commitFiles(dir, message, daysAgo, files) {
  for (const [rel, content] of Object.entries(files)) {
    const abs = path.join(dir, rel);
    fs.mkdirSync(path.dirname(abs), { recursive: true });
    fs.writeFileSync(abs, content, "utf8");
  }
  execFileSync("git", ["-c", "safe.directory=*", "add", "-A"], { cwd: dir, env: cleanGitEnv() });
  const dt = new Date(Date.now() - daysAgo * 86400 * 1000).toISOString();
  execFileSync("git", ["-c", "safe.directory=*", "commit", "-q", "-m", message], {
    cwd: dir,
    env: cleanGitEnv({ GIT_AUTHOR_DATE: dt, GIT_COMMITTER_DATE: dt }),
  });
}

test("self-contained check: template-feedback.mjs has zero imports from repo-root scripts/ or tests/", () => {
  const src = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), "template-feedback.mjs"), "utf8");
  assert.equal(/\.\.\/\.\.\/\.\.\/(?:scripts|tests)\//.test(src), false);
});

test("template repository itself stays silent and refuses writes", () => {
  const dir = makeRepo();
  try {
    commitFiles(dir, "init template", 30, { ".project-template.json": '{"workspace_mode":"template"}\n' });
    assert.equal(buildNotice(dir), "");
    assert.equal(buildStatus(dir), "This is the template.");
    assert.throws(() => writeFeedbackDecision(dir, "on", "owner/repo"));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test("derived project tracks template file changes, supports on/off/record, and emits weekly notice", () => {
  const dir = makeRepo();
  try {
    commitFiles(dir, "derived init", 14, {
      ".project-template.json": '{"workspace_mode":"derived"}\n',
      "scripts/verify-fast.mjs": "console.log(1);\n",
      "README.md": "# App\n",
    });
    commitFiles(dir, "improve harness", 2, {
      "scripts/verify-fast.mjs": "console.log(2);\n",
      "docs/01.requirements/req.md": "# Local\n",
    });

    const noticeBefore = buildNotice(dir);
    assert.ok(noticeBefore.includes("Template feedback:"));
    const stBefore = buildStatus(dir);
    assert.ok(stBefore.includes("scripts/verify-fast.mjs"));
    assert.equal(stBefore.includes("docs/01.requirements/req.md"), false);

    writeFeedbackDecision(dir, "on", "owner/template");
    const rec = readFeedbackRecord(dir);
    assert.equal(rec.enabled, true);
    assert.equal(rec.repository, "owner/template");

    writeFeedbackDecision(dir, "record", null);
    assert.equal(buildNotice(dir), "");

    writeFeedbackDecision(dir, "off", null);
    assert.equal(readFeedbackRecord(dir).enabled, false);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
