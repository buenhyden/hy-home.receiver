#!/usr/bin/env node
// Native Node 26 ESM Git hook installer wiring pre-commit, commit-msg, and pre-push
// directly to scripts/ci-runner.mjs (zero Python or external hook manager required).

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

function hookScript(body) {
  return `#!/usr/bin/env node\nimport { spawnSync } from "node:child_process";\nimport path from "node:path";\n${body}\n`;
}

const HOOKS = {
  "pre-commit": hookScript(
    'const r = spawnSync(process.execPath, ["scripts/ci-runner.mjs", "run", "--stage", "commit", "--staged", "--installed"], { stdio: "inherit" });\nprocess.exit(r.status ?? 1);',
  ),
  "commit-msg": hookScript(
    'const r = spawnSync(process.execPath, ["scripts/ci-runner.mjs", "commit-msg", process.argv[2]], { stdio: "inherit" });\nprocess.exit(r.status ?? 1);',
  ),
  "pre-push": hookScript(
    'const r = spawnSync(process.execPath, ["scripts/ci-runner.mjs", "run", "--stage", "push", "--installed"], { stdio: "inherit" });\nprocess.exit(r.status ?? 1);',
  ),
};

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const gitDir = execFileSync("git", ["rev-parse", "--git-common-dir"], { cwd: ROOT, encoding: "utf8" }).trim();
  const hooksDir = path.resolve(ROOT, gitDir, "hooks");
  fs.mkdirSync(hooksDir, { recursive: true });
  for (const [name, content] of Object.entries(HOOKS)) {
    const dest = path.join(hooksDir, name);
    fs.writeFileSync(dest, content, { encoding: "utf8", mode: 0o755 });
    console.log(`Installed native Node 26 Git hook: ${dest}`);
  }
}
