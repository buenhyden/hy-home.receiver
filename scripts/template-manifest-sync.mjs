#!/usr/bin/env node
// Native Node 26 ESM 3-Way Template Manifest Hash Sync & Drift Checker (#19).
// Tracks SHA-256 hashes of template-managed common governance files while preserving
// repository-specific surfaces under `.agents/local/**`.

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SKIP_WALK_DIRS, normalizeRel } from "./lib/policy-constants.mjs";
import { atomicWriteFileSync, sha256File } from "./lib/runtime-root.mjs";

const COMMON_ROOTS = Object.freeze([
  ".agents",
  ".claude",
  ".codex",
  "docs/99.templates/01.contracts",
]);

const COMMON_SINGLE_FILES = Object.freeze([
  "AGENTS.md",
  "CLAUDE.md",
  "docs/99.templates/directory-readme.template.md",
  "docs/99.templates/registry.json",
]);

const EXCLUDED_FROM_MANIFEST = Object.freeze([
  ".agents/config/template-manifest.json",
  ".agents/config/template-feedback.json",
  ".agents/config/project-intake.json",
  ".agents/config/design-system-consumer.json",
  ".agents/config/wiki-consumer.json",
]);

export function collectManagedCommonFiles(root) {
  const results = [];
  function walk(dir) {
    for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
      if (SKIP_WALK_DIRS.has(ent.name)) continue;
      const full = path.join(dir, ent.name);
      const rel = normalizeRel(path.relative(root, full));
      if (rel === ".agents/local" || rel.startsWith(".agents/local/")) continue;
      if (EXCLUDED_FROM_MANIFEST.includes(rel)) continue;
      if (ent.isDirectory()) walk(full);
      else if (ent.isFile()) results.push(rel);
    }
  }
  for (const dirRel of COMMON_ROOTS) {
    const abs = path.join(root, dirRel);
    if (fs.existsSync(abs)) walk(abs);
  }
  for (const fileRel of COMMON_SINGLE_FILES) {
    if (fs.existsSync(path.join(root, fileRel))) results.push(fileRel);
  }
  return [...new Set(results)].sort();
}

export function computeManifestSnapshot(root) {
  const files = {};
  const rels = collectManagedCommonFiles(root);
  const treeHasher = crypto.createHash("sha256");
  for (const rel of rels) {
    const digest = `sha256:${sha256File(path.join(root, rel))}`;
    files[rel] = digest;
    treeHasher.update(`${rel}\0${digest}\n`);
  }
  return {
    schema_version: "2027.01.23",
    template_hub: "Project-Template",
    local_preserved_prefix: ".agents/local/",
    tree: `sha256:${treeHasher.digest("hex")}`,
    file_count: rels.length,
    files,
  };
}

export function diffTemplateManifest(root) {
  const manifestPath = path.join(root, ".agents/config/template-manifest.json");
  const current = computeManifestSnapshot(root);
  if (!fs.existsSync(manifestPath)) {
    return { inSync: false, added: Object.keys(current.files), removed: [], modified: [], current };
  }
  const recorded = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
  const oldFiles = recorded.files ?? {};
  const added = [];
  const removed = [];
  const modified = [];

  for (const [k, v] of Object.entries(current.files)) {
    if (!(k in oldFiles)) added.push(k);
    else if (oldFiles[k] !== v) modified.push(k);
  }
  for (const k of Object.keys(oldFiles)) {
    if (!(k in current.files)) removed.push(k);
  }
  return {
    inSync: added.length === 0 && removed.length === 0 && modified.length === 0,
    added,
    removed,
    modified,
    current,
  };
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const write = process.argv.includes("--write");
  const manifestPath = path.join(root, ".agents/config/template-manifest.json");
  if (write) {
    const existing = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, "utf8")) : {};
    const snap = computeManifestSnapshot(root);
    const out = {
      schema_version: snap.schema_version,
      template_hub: snap.template_hub,
      local_preserved_prefix: snap.local_preserved_prefix,
      tree: snap.tree,
      contracts: existing.contracts ?? [],
      files: snap.files,
    };
    atomicWriteFileSync(manifestPath, `${JSON.stringify(out, null, 2)}\n`, "utf8");
    console.log(`Updated .agents/config/template-manifest.json (${snap.file_count} common files, tree=${snap.tree.slice(0, 20)}...).`);
    process.exit(0);
  }
  const diff = diffTemplateManifest(root);
  if (!diff.inSync) {
    console.error(
      `TEMPLATE_MANIFEST_DRIFT: added=${diff.added.length} removed=${diff.removed.length} modified=${diff.modified.length}`,
    );
    for (const a of diff.added.slice(0, 10)) console.error(`  + ${a}`);
    for (const r of diff.removed.slice(0, 10)) console.error(`  - ${r}`);
    for (const m of diff.modified.slice(0, 10)) console.error(`  ~ ${m}`);
    process.exit(1);
  }
  console.log(`[PASS] template-manifest.json in sync (${diff.current.file_count} common files)`);
}
