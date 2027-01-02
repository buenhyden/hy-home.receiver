#!/usr/bin/env node
// Native Node 26 ESM bot PR identity, scope, and release-age checker (replaces dependency_bot_pr.py).
// Implements POL-02: 0-day security cooldown bypass applies ONLY to reviewed advisories with
// severity in {"high", "critical"} (or CVSS >= 7.0), with security_automerge: false.
// Low and moderate advisories retain standard patch/minor/major cooldowns (7d/14d).

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { globToRegex } from "./lib/policy-constants.mjs";

const API = "https://api.github.com";
const HUNK_RE = /^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@/;
const HEADER_PREFIXES = ["diff --git ", "index ", "--- ", "+++ "];
const USES_RE =
  /^([+-])\s*(?:-\s*)?uses:\s*['"]?([\w.-]+\/[\w.-]+(?:\/[\w./-]+)?)@([0-9a-f]{40})['"]?\s*#\s*(v?\d+(?:\.\d+)*)\s*$/;
const VERSION_RE = /^v?\d+(?:\.\d+)*$/;
const BOUND_RE = /^\s*(<=|>=|<|>|=)\s*(v?\d+(?:\.\d+)*)\s*$/;

export function parseVersion(tag) {
  return String(tag).replace(/^v/, "").split(".").map((n) => Number.parseInt(n, 10));
}

export function compareVersions(a, b) {
  const va = parseVersion(a);
  const vb = parseVersion(b);
  const len = Math.max(va.length, vb.length);
  for (let i = 0; i < len; i += 1) {
    const diff = (va[i] ?? 0) - (vb[i] ?? 0);
    if (diff !== 0) return diff;
  }
  return 0;
}

export function inRange(tag, spec) {
  for (const bound of String(spec).split(",")) {
    const m = BOUND_RE.exec(bound);
    if (!m) return false;
    const [, op, limit] = m;
    const cmp = compareVersions(tag, limit);
    const ok =
      (op === "<" && cmp < 0) ||
      (op === "<=" && cmp <= 0) ||
      (op === ">" && cmp > 0) ||
      (op === ">=" && cmp >= 0) ||
      (op === "=" && cmp === 0);
    if (!ok) return false;
  }
  return true;
}

export function parseActionChanges(diffText) {
  const oldPins = new Map();
  const newPins = new Map();
  const errors = [];
  let remaining = 0;
  for (const line of diffText.split(/\r?\n/)) {
    if (line.startsWith("\\ ")) continue;
    if (remaining > 0) {
      remaining -= 1;
      const m = USES_RE.exec(line);
      if (!m) {
        errors.push(`changed line is not a full SHA pin: ${line.slice(0, 120)}`);
        continue;
      }
      const [, sign, pkg, sha, tag] = m;
      if (sign === "-") {
        if (!oldPins.has(pkg) || compareVersions(tag, oldPins.get(pkg)) < 0) {
          oldPins.set(pkg, tag);
        }
      } else {
        if (!newPins.has(pkg)) newPins.set(pkg, new Set());
        newPins.get(pkg).add(`${sha}|${tag}`);
      }
    } else {
      const hm = HUNK_RE.exec(line);
      if (hm) {
        remaining = (hm[1] !== undefined ? Number.parseInt(hm[1], 10) : 1) +
          (hm[2] !== undefined ? Number.parseInt(hm[2], 10) : 1);
      } else if (line && !HEADER_PREFIXES.some((p) => line.startsWith(p))) {
        errors.push(`unexpected diff line: ${line.slice(0, 120)}`);
      }
    }
  }
  const changes = [];
  for (const [pkg, pinSet] of [...newPins.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
    if (pinSet.size > 1) {
      errors.push(`${pkg} is pinned to different commits or tags`);
      continue;
    }
    const [sha, tag] = [...pinSet][0].split("|");
    const repo = pkg.split("/").slice(0, 2).join("/");
    changes.push({ package: pkg, repository: repo, oldTag: oldPins.get(pkg) ?? "", newTag: tag, newSha: sha });
  }
  for (const pkg of [...oldPins.keys()].sort()) {
    if (!newPins.has(pkg)) errors.push(`${pkg} pin removed without a replacement`);
  }
  if (changes.length === 0 && errors.length === 0) {
    errors.push("no Action pin change found");
  }
  return { changes, errors };
}

export function classifyUpdateType(change) {
  if (!change.oldTag) return "new";
  const before = parseVersion(change.oldTag);
  const after = parseVersion(change.newTag);
  if (compareVersions(change.oldTag, change.newTag) === 0) return "retag";
  if ((before[0] ?? 0) !== (after[0] ?? 0)) return "major";
  if ((before[1] ?? 0) !== (after[1] ?? 0)) return "minor";
  return "patch";
}

export function isHighOrCriticalAdvisory(advisory, policy) {
  const allowedSeverities = new Set(
    (policy.security_min_severities ?? policy.security_severities ?? ["high", "critical"]).map((s) =>
      String(s).toLowerCase(),
    ),
  );
  const minCvss = Number(policy.min_cvss_score ?? 7.0);
  const severity = String(advisory?.severity ?? "").toLowerCase();
  const cvssScore = Number(advisory?.cvss?.score ?? advisory?.cvss_severities?.cvss_v3?.score ?? NaN);
  if (allowedSeverities.has(severity)) return true;
  if (!Number.isNaN(cvssScore) && cvssScore >= minCvss) return true;
  return false;
}

export async function isHighSeveritySecurityFix(change, policy, fetchJson) {
  const url = `${API}/advisories?ecosystem=actions&type=reviewed&affects=${encodeURIComponent(change.repository)}&per_page=100`;
  const advisories = await fetchJson(url);
  if (!Array.isArray(advisories)) return false;
  for (const adv of advisories) {
    if (!adv || typeof adv !== "object" || adv.type !== "reviewed" || adv.withdrawn_at != null) {
      continue;
    }
    if (!isHighOrCriticalAdvisory(adv, policy)) continue;
    for (const vuln of adv.vulnerabilities ?? []) {
      const pkg = vuln?.package ?? {};
      const patched = String(vuln?.first_patched_version ?? "");
      const range = vuln?.vulnerable_version_range;
      if (
        pkg.ecosystem === "actions" &&
        String(pkg.name ?? "").toLowerCase() === change.repository.toLowerCase() &&
        VERSION_RE.test(patched) &&
        compareVersions(change.oldTag, patched) < 0 &&
        compareVersions(patched, change.newTag) <= 0 &&
        range &&
        inRange(change.oldTag, range)
      ) {
        return true;
      }
    }
  }
  return false;
}

export function trustedDays(change, kind, policy, now) {
  const today = now.toISOString().slice(0, 10);
  for (const entry of policy.trusted_entries ?? []) {
    if (
      entry.ecosystem === "github-actions" &&
      entry.package === change.repository &&
      Array.isArray(entry.update_types) &&
      entry.update_types.includes(kind) &&
      entry.owner &&
      entry.reason &&
      today <= String(entry.expires ?? "")
    ) {
      const days = entry.days ?? policy.trusted_default_days;
      if (Array.isArray(policy.trusted_allowed_days) && policy.trusted_allowed_days.includes(days)) {
        return days;
      }
    }
  }
  return null;
}

export function parseIsoDate(value) {
  if (!value || !/[zZ]|[+-]\d{2}:\d{2}$/.test(String(value))) return null;
  const dt = new Date(String(value));
  return Number.isNaN(dt.getTime()) ? null : dt;
}

export async function evaluateReleaseAge(changes, policy, now, fetchJson, prUpdated) {
  const errors = [];
  if (!prUpdated || prUpdated.getTime() > now.getTime()) {
    return ["PR update time unknown; not adoptable"];
  }
  for (const change of changes) {
    const label = `${change.package} ${change.oldTag || "(new)"} -> ${change.newTag}`;
    const kind = classifyUpdateType(change);
    if (kind === "retag" || kind === "new") {
      errors.push(`${label}: ${kind} has no comparable release; review it by hand`);
      continue;
    }
    const commit = await fetchJson(`${API}/repos/${change.repository}/commits/${encodeURIComponent(change.newTag)}`);
    if (!commit || typeof commit !== "object") {
      errors.push(`${label}: release data could not be read; not adoptable`);
      continue;
    }
    if (commit.sha !== change.newSha) {
      errors.push(`${label}: tag does not point at the pinned commit`);
      continue;
    }
    const committed = parseIsoDate(commit?.commit?.committer?.date);
    if (!committed || committed.getTime() > now.getTime()) {
      errors.push(`${label}: commit time unknown; not adoptable`);
      continue;
    }
    let days;
    let why;
    if (await isHighSeveritySecurityFix(change, policy, fetchJson)) {
      days = Number(policy.security_days ?? 0);
      why = "high/critical security fix (automerge=false)";
    } else if (kind === "major") {
      days = Number(policy.major_days ?? 14);
      why = "major";
    } else {
      const trusted = trustedDays(change, kind, policy, now);
      if (trusted !== null) {
        days = trusted;
        why = `trusted ${kind}`;
      } else {
        days = Number(policy[`${kind}_days`] ?? 7);
        why = kind;
      }
    }
    const release = (await fetchJson(`${API}/repos/${change.repository}/releases/tags/${encodeURIComponent(change.newTag)}`)) ?? {};
    const published = parseIsoDate(release.published_at);
    if (!published || published.getTime() > now.getTime()) {
      errors.push(`${label}: release time unknown; not adoptable (${why})`);
      continue;
    }
    let startMs = Math.max(published.getTime(), committed.getTime());
    if (release.immutable !== true) {
      startMs = Math.max(startMs, prUpdated.getTime());
    }
    const notBefore = new Date(startMs + days * 86400 * 1000);
    if (now.getTime() < notBefore.getTime()) {
      errors.push(`${label}: ${why} cooldown ${days} days; not before ${notBefore.toISOString()}`);
    }
  }
  return errors;
}

export function evaluateBotIdentity(event, paths, policy) {
  const bots = policy?.bots;
  const needed = ["id", "branch_prefix", "base", "paths"];
  if (
    !bots ||
    typeof bots !== "object" ||
    Object.values(bots).some((spec) => !spec || typeof spec !== "object" || needed.some((k) => !(k in spec)))
  ) {
    return [`.github/dependency-policy.json needs bots entries with ${needed.join(", ")}`];
  }
  const author = event.author ?? "";
  const claimed = Object.entries(bots)
    .filter(([, spec]) => String(event.head_ref ?? "").startsWith(spec.branch_prefix))
    .map(([name]) => name);
  if (!(author in bots) && claimed.length === 0) return null;
  if (!(author in bots)) return [`head branch claims ${claimed[0]} but the author is ${author}`];
  const spec = bots[author];
  const errors = [];
  if (String(event.author_id) !== String(spec.id) || event.author_type !== "Bot") {
    errors.push(`author ${author} is not the bot account ${spec.id}`);
  }
  if (event.head_repo !== event.base_repo) {
    errors.push(`head repository ${event.head_repo} is a fork`);
  }
  if (!String(event.head_ref ?? "").startsWith(spec.branch_prefix)) {
    errors.push(`head branch ${event.head_ref} lacks ${spec.branch_prefix}`);
  }
  if (!spec.base.includes(event.base_ref)) {
    errors.push(`base ${event.base_ref} is not one of ${JSON.stringify(spec.base)}`);
  }
  const compiled = spec.paths.map((p) => globToRegex(p));
  for (const p of paths) {
    if (!compiled.some((rx) => rx.test(p))) {
      errors.push(`path ${p} is outside ${author}'s scope`);
    }
  }
  return errors;
}

async function fetchGitHubJson(url) {
  if (!url.startsWith(`${API}/`)) return null;
  try {
    const res = await fetch(url, {
      headers: { Accept: "application/vnd.github+json", "User-Agent": "hy-home-receiver-ci" },
      signal: AbortSignal.timeout(20000),
    });
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

function gitStdout(args) {
  return execFileSync("git", ["-c", "safe.directory=*", ...args], {
    cwd: process.cwd(),
    encoding: "utf8",
    maxBuffer: 32 * 1024 * 1024,
  });
}

async function main() {
  const argv = process.argv.slice(2);
  const classify = argv.includes("--classify");
  const policyIdx = argv.indexOf("--policy");
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
  const policyPath = policyIdx !== -1 ? argv[policyIdx + 1] : path.join(root, ".github/dependency-policy.json");
  const baseIdx = argv.indexOf("--base");
  const headIdx = argv.indexOf("--head");
  const baseSha = baseIdx !== -1 ? argv[baseIdx + 1] : process.env.BASE_SHA;
  const headSha = headIdx !== -1 ? argv[headIdx + 1] : process.env.HEAD_SHA;

  const event = {
    author: process.env.PR_AUTHOR ?? "",
    author_id: process.env.PR_AUTHOR_ID ?? "",
    author_type: process.env.PR_AUTHOR_TYPE ?? "",
    head_repo: process.env.PR_HEAD_REPO ?? "",
    base_repo: process.env.PR_BASE_REPO ?? "",
    head_ref: process.env.PR_HEAD_REF ?? "",
    base_ref: process.env.PR_BASE_REF ?? "",
  };

  let policy;
  try {
    policy = JSON.parse(fs.readFileSync(policyPath, "utf8"));
  } catch (err) {
    console.error(`bot PR check: ${policyPath} cannot be read (${err.message})`);
    process.exit(1);
  }
  if (classify) {
    console.log(evaluateBotIdentity(event, [], policy) === null ? "not-bot" : "bot");
    process.exit(0);
  }
  if (!baseSha || !headSha) {
    console.error("bot PR check: --base and --head (or BASE_SHA/HEAD_SHA) are required");
    process.exit(2);
  }
  const span = `${baseSha}...${headSha}`;
  const paths = gitStdout(["diff", "--no-renames", "--name-only", span]).split(/\r?\n/).filter(Boolean);
  let errors = evaluateBotIdentity(event, paths, policy);
  if (errors === null) {
    console.log("bot PR check: not a bot PR");
    process.exit(0);
  }
  if (errors.length === 0 && policy.bots[event.author]?.release_age) {
    const pinned = paths.filter((p) => p.startsWith(".github/"));
    if (pinned.length > 0) {
      const diffText = gitStdout(["diff", "--no-renames", "--no-ext-diff", span, "--unified=0", "--", ...pinned]);
      const parsed = parseActionChanges(diffText);
      const ageErrors = await evaluateReleaseAge(
        parsed.changes,
        policy,
        new Date(),
        fetchGitHubJson,
        parseIsoDate(process.env.PR_UPDATED_AT),
      );
      errors = [...parsed.errors, ...ageErrors];
    }
  }
  for (const err of errors) console.error(`bot PR check: ${err}`);
  console.log(`bot PR check: ${errors.length ? "FAIL" : "PASS"} (${event.author})`);
  process.exit(errors.length ? 1 : 0);
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  await main();
}
