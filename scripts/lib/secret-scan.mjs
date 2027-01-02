#!/usr/bin/env node
// Native Node 26 ESM secret scanner (zero third-party dependencies).
// Preserves exact SCAN_ACCEPTED SHA-256 golden-vector exemptions, pragma: allowlist secret,
// baseline awareness, staged-only scanning, full-tree scanning, and unpushed-commit blob scanning.

import { execFileSync } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SCAN_ACCEPTED, SCAN_EXCLUDED, normalizeRel } from "./policy-constants.mjs";

const SECRET_RULES = Object.freeze([
  { id: "private-key", regex: /-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----/ },
  { id: "aws-access-key", regex: /\b(?:AKIA|ASIA)[0-9A-Z]{16}\b/ },
  { id: "github-token", regex: /\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b/ },
  { id: "github-pat", regex: /\bgithub_pat_[A-Za-z0-9_]{60,}\b/ },
  { id: "openai-key", regex: /\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b/ },
  { id: "anthropic-key", regex: /\bsk-ant-[A-Za-z0-9_-]{32,}\b/ },
  { id: "google-api-key", regex: /\bAIza[0-9A-Za-z\-_]{35}\b/ },
  { id: "slack-token", regex: /\bxox[baprs]-[0-9A-Za-z-]{10,}\b/ },
  { id: "jwt-token", regex: /\beyJ[A-Za-z0-9_-]{16,}\.eyJ[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}\b/ },
  { id: "basic-auth-url", regex: /\bhttps?:\/\/[^/\s:@]{2,}:[^/\s@]{6,}@[^\s/]+/i },
  {
    id: "assigned-secret",
    regex:
      /\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|private[_-]?key|client[_-]?secret|password|passwd)\b\s*[:=]\s*["']([^"'\s]{16,})["']/i,
    validate: (match) => {
      const value = match[1] ?? "";
      if (/^(?:example|dummy|placeholder|changeme|your[_-]|test[_-]|synthetic|redacted|\$\{|<\w+>)/i.test(value)) {
        return false;
      }
      if (/^[0-9a-f]{40,64}$/i.test(value)) return false; // git commit / sha256 digest
      return shannonEntropy(value) >= 3.4;
    },
  },
]);

export function shannonEntropy(str) {
  if (!str) return 0;
  const freq = new Map();
  for (const ch of str) freq.set(ch, (freq.get(ch) ?? 0) + 1);
  let entropy = 0;
  for (const count of freq.values()) {
    const p = count / str.length;
    entropy -= p * Math.log2(p);
  }
  return entropy;
}

export function sha256Buffer(buf) {
  return crypto.createHash("sha256").update(buf).digest("hex");
}

export function isScanExcluded(relPath) {
  const norm = normalizeRel(relPath);
  return SCAN_EXCLUDED.has(norm) || norm.endsWith("/uv.lock") || norm === "uv.lock";
}

export function isScanAccepted(relPath, buf) {
  const norm = normalizeRel(relPath);
  const expected = SCAN_ACCEPTED[norm];
  return Boolean(expected) && sha256Buffer(buf) === expected;
}

export function scanBuffer(relPath, buf) {
  const norm = normalizeRel(relPath);
  if (isScanExcluded(norm) || isScanAccepted(norm, buf)) return [];
  // Skip binary buffers containing NUL byte
  if (buf.includes(0)) return [];
  const text = buf.toString("utf8");
  const lines = text.split(/\r?\n/);
  const hits = [];
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (/pragma:\s*allowlist\s+secret/i.test(line)) continue;
    for (const rule of SECRET_RULES) {
      const m = rule.regex.exec(line);
      if (m && (!rule.validate || rule.validate(m))) {
        hits.push({ path: norm, line: i + 1, rule: rule.id });
      }
    }
  }
  return hits;
}

function gitRaw(root, args) {
  return execFileSync("git", ["-c", "safe.directory=*", ...args], {
    cwd: root,
    maxBuffer: 64 * 1024 * 1024,
  });
}

export function validateSecretScanAllowlist(root) {
  const allowlistPath = path.join(root, ".agents/config/secret-scan-allowlist.json");
  if (!fs.existsSync(allowlistPath)) {
    return ["SECRET_ALLOWLIST_MISSING: .agents/config/secret-scan-allowlist.json is required (fail-closed)"];
  }
  let parsed;
  try {
    parsed = JSON.parse(fs.readFileSync(allowlistPath, "utf8"));
  } catch (err) {
    return [`SECRET_ALLOWLIST_INVALID_JSON: ${err.message}`];
  }
  const errors = [];
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
    return ["SECRET_ALLOWLIST_INVALID_ROOT: must be a JSON object"];
  }
  if (parsed.schema_version !== "1.0.0") {
    errors.push(`SECRET_ALLOWLIST_INVALID_VERSION: expected schema_version '1.0.0', got '${parsed.schema_version}'`);
  }
  if (!Array.isArray(parsed.entries)) {
    errors.push("SECRET_ALLOWLIST_INVALID_ENTRIES: entries must be an array");
  } else {
    for (let i = 0; i < parsed.entries.length; i += 1) {
      const e = parsed.entries[i];
      if (!e || typeof e !== "object" || !e.path || !e.sha256 || !e.owner || !e.reason || !e.expires_at) {
        errors.push(`SECRET_ALLOWLIST_INVALID_ENTRY[${i}]: path, sha256, owner, reason, and expires_at are required`);
      }
    }
  }
  return errors;
}

export function scanWorkspace(root, { stagedOnly = false } = {}) {
  const listArgs = stagedOnly
    ? ["diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z"]
    : ["ls-files", "-z"];
  const rawList = gitRaw(root, listArgs).toString("utf8");
  const files = rawList.split("\0").filter(Boolean);
  const findings = [];
  for (const raw of files) {
    const rel = normalizeRel(raw);
    if (isScanExcluded(rel)) continue;
    if (rel !== ".secrets.baseline" && rel.split("/").pop() === ".secrets.baseline") {
      findings.push({ path: rel, line: 0, rule: "baseline-filename-collision" });
      continue;
    }
    const full = path.join(root, rel);
    if (!fs.existsSync(full)) {
      findings.push({ path: rel, line: 0, rule: "missing-on-disk" });
      continue;
    }
    const workBuf = fs.readFileSync(full);
    if (stagedOnly) {
      const stagedBuf = gitRaw(root, ["cat-file", "blob", `:${rel}`]);
      // For SCAN_ACCEPTED, both working tree and staged index bytes must match the exact vector hash.
      if (isScanAccepted(rel, workBuf) && isScanAccepted(rel, stagedBuf)) continue;
      findings.push(...scanBuffer(rel, stagedBuf));
    } else {
      findings.push(...scanBuffer(rel, workBuf));
    }
  }
  return findings;
}

export function scanPushedCommits(root) {
  const tips = ["HEAD"];
  if (process.env.PRE_COMMIT_TO_REF) tips.push(process.env.PRE_COMMIT_TO_REF);
  const remote = process.env.PRE_COMMIT_REMOTE_NAME;
  const known = remote ? `--remotes=${remote}` : "--remotes";
  const revs = gitRaw(root, ["rev-list", ...tips, "--branches", "--tags", "--not", known])
    .toString("utf8")
    .split(/\s+/)
    .filter(Boolean);
  const findings = [];
  for (const commit of revs) {
    const changed = gitRaw(root, [
      "diff-tree",
      "--root",
      "--no-commit-id",
      "--name-only",
      "-r",
      "-m",
      "-z",
      "--diff-filter=ACMRT",
      commit,
    ]).toString("utf8");
    const names = [...new Set(changed.split("\0").filter(Boolean))];
    for (const raw of names) {
      const rel = normalizeRel(raw);
      if (isScanExcluded(rel)) continue;
      const blob = gitRaw(root, ["cat-file", "blob", `${commit}:${rel}`]);
      for (const hit of scanBuffer(rel, blob)) {
        findings.push({ ...hit, commit: commit.slice(0, 12) });
      }
    }
  }
  return findings;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const args = new Set(process.argv.slice(2));
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
  const allowlistErrors = validateSecretScanAllowlist(root);
  if (allowlistErrors.length > 0) {
    for (const err of allowlistErrors) console.error(err);
    process.exit(2);
  }
  const findings = args.has("--pushed")
    ? scanPushedCommits(root)
    : scanWorkspace(root, { stagedOnly: args.has("--staged") });
  for (const f of findings) {
    const where = f.commit ? `${f.commit}:${f.path}:${f.line}` : `${f.path}:${f.line}`;
    console.error(`SECRET_SCAN_FAILED: ${where} (${f.rule})`);
  }
  process.exit(findings.length > 0 ? 1 : 0);
}
