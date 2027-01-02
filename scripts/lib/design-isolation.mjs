#!/usr/bin/env node
// Native Node 26 ESM design-system isolation checker (replaces scripts/setup/lib/project_design.py check).
// Ensures DESIGN.md, consumer config, UI sources, and @buenhyden/design-* dependencies stay inside
// declared workspace_paths (Design System R7, R17).

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const RECORD = ".agents/config/project-intake.json";
const CONFIG = ".agents/config/design-system-consumer.json";
const DOCUMENT = "DESIGN.md";
const UI_SOURCES = [".tsx", ".jsx", ".vue", ".svelte"];
const STYLESHEETS = [".css", ".scss", ".sass", ".less"];
const DESIGN_PACKAGES = ["@buenhyden/design-tokens", "@buenhyden/design-system"];

function trackedFiles(root) {
  const out = execFileSync(
    "git",
    ["-c", "safe.directory=*", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
    { cwd: root, encoding: "utf8", maxBuffer: 32 * 1024 * 1024 },
  );
  return [...new Set(out.split("\0").filter(Boolean))]
    .filter((rel) => {
      try {
        const st = fs.lstatSync(path.join(root, rel));
        return st.isFile() || st.isSymbolicLink();
      } catch {
        return false;
      }
    })
    .sort();
}

function usesDesignPackage(filePath) {
  try {
    const manifest = JSON.parse(fs.readFileSync(filePath, "utf8"));
    if (!manifest || typeof manifest !== "object") return false;
    const groups = [
      manifest.dependencies,
      manifest.devDependencies,
      manifest.peerDependencies,
      manifest.optionalDependencies,
    ];
    return groups.some(
      (g) => g && typeof g === "object" && DESIGN_PACKAGES.some((pkg) => pkg in g),
    );
  } catch {
    return false;
  }
}

export function checkDesignIsolation(root) {
  const recordPath = path.join(root, RECORD);
  const record = JSON.parse(fs.readFileSync(recordPath, "utf8"));
  const project = record?.intake?.project ?? {};
  const hasUi = Boolean(project.has_ui);
  const systemName = project?.design?.system ?? "hy";
  const findings = [];
  let folders = [];

  if (hasUi) {
    if (!fs.existsSync(path.join(root, DOCUMENT))) {
      findings.push(`${DOCUMENT}: a project with a user interface needs it`);
    }
    let settings = project.design ?? {};
    if (systemName === "hy") {
      try {
        settings = JSON.parse(fs.readFileSync(path.join(root, CONFIG), "utf8"));
      } catch (err) {
        return [...findings, `${CONFIG}: is not readable JSON: ${err.message}`];
      }
      if (!Array.isArray(settings.workspace_paths) || settings.workspace_paths.length === 0) {
        return [...findings, `${CONFIG}: workspace_paths must be a non-empty array`];
      }
    }
    folders = (settings.workspace_paths ?? []).map((folder) => {
      const trimmed = String(folder).replace(/^\/+|\/+$/g, "");
      return trimmed === "" || trimmed === "." ? "" : `${trimmed}/`;
    });
  }

  for (const rel of trackedFiles(root)) {
    if (hasUi && rel === DOCUMENT) continue;
    if (rel === CONFIG && hasUi) {
      if (systemName !== "hy") {
        findings.push(`${rel}: belongs to hy.design-system, which is not used`);
      }
      continue;
    }
    if (folders.some((prefix) => prefix === "" || rel.startsWith(prefix))) continue;
    const base = rel.split("/").pop() ?? rel;
    const lower = base.toLowerCase();
    if (base === DOCUMENT || base === path.basename(CONFIG)) {
      findings.push(`${rel}: a design file outside a user interface`);
    } else if (
      UI_SOURCES.some((ext) => lower.endsWith(ext)) ||
      (STYLESHEETS.some((ext) => lower.endsWith(ext)) && !rel.startsWith("docs/"))
    ) {
      findings.push(`${rel}: a UI source file outside a user interface`);
    } else if (base === "package.json" && usesDesignPackage(path.join(root, rel))) {
      findings.push(`${rel}: depends on the design system outside a user interface`);
    }
  }
  return findings;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
  const findings = checkDesignIsolation(root);
  for (const item of findings) {
    console.error(`DESIGN_ISOLATION: ${item}`);
  }
  process.exit(findings.length > 0 ? 1 : 0);
}
