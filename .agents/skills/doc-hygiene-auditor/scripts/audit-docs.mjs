#!/usr/bin/env node
// Native Node 26 ESM 7-axis Document Hygiene Auditor (self-contained, zero external deps).

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const SKIP_DIRS = new Set([".git", "node_modules", "target", "dist", ".venv", ".worktrees", ".workspace-memory", ".workspace-sessions", ".workspace-tmp"]);
const MERMAID_START = /^(?:flowchart|graph|sequenceDiagram|stateDiagram(?:-v2)?|classDiagram|erDiagram|xychart-beta|mindmap|timeline|gantt)\b/;
const STALE_ROLE_RE = /\b(?:SRE Ops|Ops Manager)\b/;
const STALE_PATH_RE = /(?:\.agent\/|GEMINI\.md|AGENTS\.override\.md|CLAUDE\.local\.md|CODEX\.md)/;

function norm(p) {
  return String(p).replace(/\\/g, "/");
}

function collectFiles(root, subDir) {
  const start = path.join(root, subDir);
  if (!fs.existsSync(start)) return [];
  const out = [];
  function walk(dir) {
    for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
      if (SKIP_DIRS.has(ent.name)) continue;
      const full = path.join(dir, ent.name);
      if (ent.isDirectory()) walk(full);
      else if (ent.isFile()) out.push(norm(path.relative(root, full)));
    }
  }
  walk(start);
  return out.sort();
}

export function auditRepositoryDocs(root, { strictWarnings = false } = {}) {
  const errors = [];
  const warnings = [];
  const docsFiles = collectFiles(root, "docs");
  const rootReadmes = [
    ".agents/README.md",
    ".claude/README.md",
    ".codex/README.md",
    ".github/README.md",
    "frontend/README.md",
    "modules/README.md",
    "scripts/README.md",
    "src-tauri/README.md",
    "tests/README.md",
  ].filter((rel) => fs.existsSync(path.join(root, rel)));
  const mdFiles = [
    ...new Set([
      ...docsFiles.filter((f) => f.endsWith(".md") && !f.startsWith("docs/98.archive/")),
      ...rootReadmes,
    ]),
  ].sort();
  const mmdFiles = docsFiles.filter((f) => f.endsWith(".mmd"));

  const linkRe = /\[[^\]]*\]\(([^)#\s]+)/g;

  for (const rel of mdFiles) {
    const full = path.join(root, rel);
    const raw = fs.readFileSync(full, "utf8");
    const lines = raw.split(/\r?\n/);
    const isAudit = rel.startsWith("docs/90.references/02.audits/");
    const isTemplate = rel.startsWith("docs/99.templates/02.templates/");
    const isRouter = rel.endsWith("/AGENTS.md") || rel.endsWith("/CLAUDE.md");

    // 1. [bloated]
    const maxLines = rel.startsWith("docs/00.workspace/") ? 550 : 400;
    if (lines.length > maxLines && !isAudit) {
      warnings.push({ axis: "bloated", path: rel, detail: `${lines.length} lines exceeds ${maxLines}` });
    }

    // 2. [thin]
    if (!isRouter && !isTemplate && !raw.startsWith("---\n") && !raw.startsWith("---\r\n")) {
      errors.push({ axis: "thin", path: rel, detail: "Missing YAML frontmatter header" });
    }
    if (!/^#\s+\S/m.test(raw)) {
      errors.push({ axis: "thin", path: rel, detail: "Missing H1 title heading" });
    }
    // Verify permanent root folder README.md exists for every present root folder (#5)
  }

  if (fs.existsSync(path.join(root, "AGENTS.md"))) {
    for (const dir of [".agents", ".claude", ".codex", ".github", "docs", "frontend", "modules", "scripts", "src-tauri", "tests"]) {
      if (fs.existsSync(path.join(root, dir)) && !fs.existsSync(path.join(root, dir, "README.md"))) {
        errors.push({ axis: "undocumented", path: `${dir}/README.md`, detail: "Missing required permanent root folder README.md" });
      }
    }
  }

  for (const rel of mdFiles) {
    const full = path.join(root, rel);
    const raw = fs.readFileSync(full, "utf8");
    const isAudit = rel.startsWith("docs/90.references/02.audits/");
    const isTemplate = rel.startsWith("docs/99.templates/02.templates/");

    // 3. [stale] (skip historical audit packs & templates)
    if (!isAudit && !isTemplate) {
      if (STALE_ROLE_RE.test(raw)) {
        errors.push({ axis: "stale", path: rel, detail: "Mentions pruned role (SRE Ops or Ops Manager)" });
      }
      if (STALE_PATH_RE.test(raw) && !/forbidden|prohibited|금지|차단|철거|비허용/i.test(raw)) {
        warnings.push({ axis: "stale", path: rel, detail: "Mentions forbidden legacy agent path without prohibition context" });
      }
    }

    // 4. [ssot] Check contradictory status vs lifecycle if both exist
    const statusM = /^status:\s*["']?([^"'\r\n]+)["']?/m.exec(raw);
    const lifeM = /^lifecycle:\s*["']?([^"'\r\n]+)["']?/m.exec(raw);
    if (statusM && lifeM && statusM[1] !== lifeM[1] && !rel.includes("01.tasks/")) {
      warnings.push({ axis: "ssot", path: rel, detail: `status (${statusM[1]}) differs from lifecycle (${lifeM[1]})` });
    }

    // 5. [doc-conflict] Relative link integrity
    const stripped = raw.replace(/```[\s\S]*?```/g, "");
    let m;
    while ((m = linkRe.exec(stripped)) !== null) {
      const href = m[1];
      if (/^(?:https?:|mailto:|file:|#|data:)/i.test(href)) continue;
      const target = path.resolve(path.dirname(full), href);
      if (!fs.existsSync(target)) {
        errors.push({ axis: "doc-conflict", path: rel, detail: `Broken relative link -> ${href}` });
      }
    }
  }

  // 6. [undocumented] Verify Mermaid diagrams have valid diagram declarations and are linked
  const archText = fs.existsSync(path.join(root, "docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md"))
    ? fs.readFileSync(path.join(root, "docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md"), "utf8")
    : "";
  const diagReadme = fs.existsSync(path.join(root, "docs/00.workspace/02.architecture/03.diagrams/README.md"))
    ? fs.readFileSync(path.join(root, "docs/00.workspace/02.architecture/03.diagrams/README.md"), "utf8")
    : "";
  for (const rel of mmdFiles) {
    const firstNonEmpty = fs
      .readFileSync(path.join(root, rel), "utf8")
      .split(/\r?\n/)
      .map((l) => l.trim())
      .find((l) => l && !l.startsWith("%%")) ?? "";
    if (!MERMAID_START.test(firstNonEmpty)) {
      errors.push({ axis: "undocumented", path: rel, detail: `Invalid Mermaid header: '${firstNonEmpty.slice(0, 40)}'` });
    }
    const base = path.basename(rel);
    if (!diagReadme.includes(base) && !archText.includes(base)) {
      warnings.push({ axis: "undocumented", path: rel, detail: `Diagram '${base}' is not indexed in 03.diagrams/README.md or WS-AD-0007` });
    }
  }

  // 7. [code-conflict] Ensure core modules are documented in WS-AD-0007
  if (archText && fs.existsSync(path.join(root, "modules"))) {
    for (const ent of fs.readdirSync(path.join(root, "modules"), { withFileTypes: true })) {
      if (ent.isDirectory() && !archText.includes(ent.name)) {
        errors.push({ axis: "code-conflict", path: "docs/00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md", detail: `Module 'modules/${ent.name}' not documented` });
      }
    }
  }

  const failed = errors.length > 0 || (strictWarnings && warnings.length > 0);
  return { scannedDocs: mdFiles.length, scannedDiagrams: mmdFiles.length, errors, warnings, passed: !failed };
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../..");
  const strict = process.argv.includes("--strict");
  const jsonMode = process.argv.includes("--json");
  const res = auditRepositoryDocs(root, { strictWarnings: strict });
  if (jsonMode) {
    console.log(JSON.stringify(res, null, 2));
  } else {
    console.log(
      `doc-hygiene-auditor: scanned ${res.scannedDocs} docs, ${res.scannedDiagrams} diagrams | errors=${res.errors.length} warnings=${res.warnings.length}`,
    );
    for (const e of res.errors) console.error(`  [ERROR:${e.axis}] ${e.path}: ${e.detail}`);
    for (const w of res.warnings) console.warn(`  [WARN:${w.axis}] ${w.path}: ${w.detail}`);
  }
  process.exit(res.passed ? 0 : 1);
}
