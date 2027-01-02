import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { auditRepositoryDocs } from "./audit-docs.mjs";

function makeTempRepo() {
  return fs.mkdtempSync(path.join(os.tmpdir(), "doc-hygiene-test-"));
}

test("detects broken links, missing frontmatter, and pruned role mentions", () => {
  const dir = makeTempRepo();
  try {
    fs.mkdirSync(path.join(dir, "docs/01.requirements"), { recursive: true });
    fs.writeFileSync(
      path.join(dir, "docs/01.requirements/bad.md"),
      "# Missing Header\nOwned by SRE Ops.\nSee [missing](./nope.md).\n",
      "utf8",
    );
    const res = auditRepositoryDocs(dir);
    assert.equal(res.passed, false);
    const axes = new Set(res.errors.map((e) => e.axis));
    assert.ok(axes.has("thin"));
    assert.ok(axes.has("stale"));
    assert.ok(axes.has("doc-conflict"));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test("passes on valid frontmatter, links, and Mermaid diagram", () => {
  const dir = makeTempRepo();
  try {
    fs.mkdirSync(path.join(dir, "docs/00.workspace/02.architecture/03.diagrams"), { recursive: true });
    fs.writeFileSync(
      path.join(dir, "docs/00.workspace/02.architecture/03.diagrams/README.md"),
      "---\ntitle: Diagrams\nstatus: active\n---\n# Diagrams\n\n- [ctx](./ctx.mmd)\n",
      "utf8",
    );
    fs.writeFileSync(
      path.join(dir, "docs/00.workspace/02.architecture/03.diagrams/ctx.mmd"),
      "flowchart LR\n  A --> B\n",
      "utf8",
    );
    const res = auditRepositoryDocs(dir);
    assert.equal(res.passed, true);
    assert.equal(res.errors.length, 0);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
