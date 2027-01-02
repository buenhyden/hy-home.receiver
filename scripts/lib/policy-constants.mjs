// Single source of truth for hy-home.receiver native Node 26 ESM harness constants.
// Zero third-party dependencies.

export const FORBIDDEN_LEGACY_DIRS = Object.freeze([
  ".agent",
  ".gemini",
  ".cursor",
  ".windsurf",
  ".workspace",
  "docs/02.architecture",
]);

export const FORBIDDEN_INSTRUCTION_FILES = Object.freeze([
  "GEMINI.md",
  "AGENTS.override.md",
  "CLAUDE.local.md",
  "CODEX.md",
]);

export const ALLOWED_AGENT_DIRS = Object.freeze([
  ".agents",
  ".claude",
  ".codex",
]);

export const ALLOWED_INSTRUCTION_FILES = Object.freeze([
  "AGENTS.md",
  "CLAUDE.md",
]);

export const SCAN_EXCLUDED = Object.freeze(
  new Set([
    ".secrets.baseline",
    ".agents/config/project-intake.json",
  ]),
);

// Synthetic golden test vectors shared across receivers (SPEC-0001).
// Only exact byte-for-byte SHA-256 matches at these paths are accepted.
export const SCAN_ACCEPTED = Object.freeze({
  "modules/vault-receiver/tests/data/item-id-v1.vectors.json":
    "9929eb8a762f79ee53dff003a6ef2e2a6a4bd2f1aecb360af76380c7039d999f", // pragma: allowlist secret
  "modules/vault-receiver/tests/data/note-output-v1.vectors.json":
    "70ce3c47b6c4e44d6618d8bda04f8583cb0a2d7305aa2016dbc5d0694cfaa06e", // pragma: allowlist secret
});

export const RUNNER_CONTROL_PATHS = Object.freeze(
  new Set([
    "package.json",
    "workspace-profile.yaml",
    "scripts/ci-runner.mjs",
    "scripts/verify-fast.mjs",
    "scripts/lib/policy-constants.mjs",
    "scripts/lib/secret-scan.mjs",
    "scripts/lib/design-isolation.mjs",
    "scripts/project/checks.py",
    ".agents/config/stack-profile-bindings.json",
  ]),
);

export const SKIP_WALK_DIRS = Object.freeze(
  new Set([
    ".git",
    "node_modules",
    "target",
    "dist",
    "coverage",
    ".venv",
    ".worktrees",
    ".ruff_cache",
    ".impeccable",
    ".workspace-memory",
    ".workspace-sessions",
  ]),
);

// 2027.01.01 4-tier model lineup across Antigravity, Claude, and Codex.
export const MODEL_LINEUP_2027 = Object.freeze({
  antigravity: Object.freeze({
    frontier: { model: "Gemini Carbon (High)", short: "Carbon", thinking: "high" },
    planning: { model: "Gemini Neon (High)", short: "Neon", thinking: "high" },
    implementation: { model: "Gemini Helium (Medium)", short: "Helium", thinking: "medium" },
    fast: { model: "Gemini Hydrogen (Low)", short: "Hydrogen", thinking: "low" },
  }),
  claude: Object.freeze({
    frontier: { model: "claude-fable-5-2", label: "Fable 5.2", effort: "max" },
    planning: { model: "claude-opus-5-6", label: "Opus 5.6", effort: "high" },
    implementation: { model: "claude-sonnet-5-6", label: "Sonnet 5.6", effort: "medium" },
    fast: { model: "claude-haiku-5-5", label: "Haiku 5.5", effort: "low" },
  }),
  codex: Object.freeze({
    frontier: { model: "gpt-6.3-astra", label: "GPT-6.3 Astra", reasoning_effort: "xhigh" },
    planning: { model: "gpt-6.2-sol", label: "GPT-6.2 Sol", reasoning_effort: "high" },
    implementation: { model: "gpt-6.1-terra", label: "GPT-6.1 Terra", reasoning_effort: "medium" },
    fast: { model: "gpt-6-luna", label: "GPT-6 Luna", reasoning_effort: "low" },
  }),
});

// Pre-2027 legacy model patterns forbidden on active agent configuration surfaces.
export const LEGACY_MODEL_PATTERNS = Object.freeze([
  /\bclaude-(?:3|3\.5|3\.7|4|4\.5|opus-4|sonnet-4|haiku-4|opus-5-5|sonnet-5-5)\b/i,
  /\bgpt-(?:3\.5|4|4o|4\.1|4\.5|5|5\.1|5\.2|5\.3|5\.4)\b/i,
  /\bo[134]-mini\b/i,
  /\bgemini-(?:1\.5|2\.0|2\.5|3\.0)-(?:pro|flash)\b/i,
]);

export const SECRET_PATH_PATTERNS = Object.freeze([
  /(?:^|\/)\.env(?:\..+)?$/i,
  /(?:^|\/)secrets(?:\/|$)/i,
  /\.(?:pem|key|p12|pfx|jks)$/i,
  /(?:^|\/)[^/]*credentials[^/]*$/i,
  /(?:^|\/)\.ssh(?:\/|$)/i,
  /(?:^|\/)\.aws(?:\/|$)/i,
  /(?:^|\/)\.config\/gh\/hosts\.yml$/i,
  /(?:^|\/)\.codex\/auth\.json$/i,
]);

export const SECRET_PATH_EXEMPTIONS = Object.freeze([
  /(?:^|\/)\.env\.(?:example|template|sample)$/i,
]);

export function isSecretFilePath(rawPath) {
  const rel = normalizeRel(rawPath);
  if (SECRET_PATH_EXEMPTIONS.some((rx) => rx.test(rel))) return false;
  return SECRET_PATH_PATTERNS.some((rx) => rx.test(rel));
}

export function normalizeRel(raw) {
  return String(raw || "")
    .replace(/\\/g, "/")
    .replace(/^(?:\.\/)+/, "")
    .replace(/\/+$/, "");
}

export function globToRegex(pattern) {
  const norm = normalizeRel(pattern);
  const parts = ["^"];
  let i = 0;
  while (i < norm.length) {
    const ch = norm[i];
    if (ch === "*") {
      if (norm[i + 1] === "*") {
        if (norm[i + 2] === "/") {
          parts.push("(?:.*/)?");
          i += 3;
        } else {
          parts.push(".*");
          i += 2;
        }
      } else {
        parts.push("[^/]*");
        i += 1;
      }
    } else if (ch === "?") {
      parts.push("[^/]");
      i += 1;
    } else {
      parts.push(ch.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
      i += 1;
    }
  }
  parts.push("$");
  return new RegExp(parts.join(""));
}

export function matchesImpact(changedFiles, patterns) {
  if (changedFiles === null || changedFiles === undefined || !patterns || patterns.length === 0) {
    return true;
  }
  const compiled = patterns.map((p) => globToRegex(p));
  for (const raw of changedFiles) {
    const rel = normalizeRel(raw);
    if (compiled.some((rx) => rx.test(rel))) return true;
  }
  return false;
}
