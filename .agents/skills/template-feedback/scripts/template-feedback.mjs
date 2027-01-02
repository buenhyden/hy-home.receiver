#!/usr/bin/env node
// Self-contained Node 26 ESM template-feedback tracker.
// Uses ONLY resources inside .agents/skills/template-feedback/ (ZERO references to repo-root scripts/ or tests/).

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const MODE_FILE = ".project-template.json";
const RECORD_FILE = ".agents/config/template-feedback.json";
const SKILL_FILE = ".agents/skills/template-feedback/SKILL.md";
const DAYS = 7;
const WAIT_MS = 5000;

const FILLED_RE =
  /docs\/(?:0[1-5]|90|98)\.|docs\/99\.templates\/registry\.json$|(?:README|CHANGELOG)\.md$|\.agents\/config\/|\.project-template\.json$/;
const SHARED_RE =
  /(?:\.agents|\.claude|\.codex|\.github|scripts|docs\/00\.workspace|docs\/99\.templates)\/|(?:AGENTS|CLAUDE)\.md$/;
const REPO_NAME_RE = /^[A-Za-z0-9][A-Za-z0-9-]{0,38}\/(?!\.{1,2}$)[A-Za-z0-9._-]{1,100}$/;
const HEX_COMMIT_RE = /^[0-9a-f]{40,64}$/;

function cleanGitEnv() {
  const env = {};
  for (const [k, v] of Object.entries(process.env)) {
    if (!k.startsWith("GIT_")) env[k] = v;
  }
  env.GIT_NO_LAZY_FETCH = "1";
  return env;
}

function git(root, args, timeout = 30000) {
  return execFileSync("git", ["-c", "safe.directory=*", "-c", "core.quotePath=false", "-C", root, ...args], {
    encoding: "utf8",
    env: cleanGitEnv(),
    timeout,
    maxBuffer: 32 * 1024 * 1024,
  });
}

function gitFails(root, args) {
  try {
    git(root, args);
    return false;
  } catch {
    return true;
  }
}

export function getWorkspaceMode(root) {
  try {
    const data = JSON.parse(fs.readFileSync(path.join(root, MODE_FILE), "utf8"));
    return typeof data?.workspace_mode === "string" ? data.workspace_mode : null;
  } catch {
    return null;
  }
}

function utcTodayIso() {
  return new Date().toISOString().slice(0, 10);
}

// Allow +1 day ahead of UTC for local timezones east of UTC (e.g., KST UTC+9) (HUB R3).
function maxValidReportDayIso() {
  return new Date(Date.now() + 86400000).toISOString().slice(0, 10);
}

function daysBetween(startIso, endIso) {
  const a = Date.parse(`${startIso}T00:00:00Z`);
  const b = Date.parse(`${endIso}T00:00:00Z`);
  return Math.floor((b - a) / 86400000);
}

export function getDerivedStart(root, timeout = 30000) {
  if (getWorkspaceMode(root) !== "derived") return null;
  const out = git(root, ["log", "--format=%H %cs", "-S", '"derived"', "--", MODE_FILE], timeout).trim();
  if (!out) return null;
  const parts = out.split(/\s+/);
  return parts.length >= 2 ? { commit: parts[parts.length - 2], day: parts[parts.length - 1] } : null;
}

export function readFeedbackRecord(root) {
  try {
    const rec = JSON.parse(fs.readFileSync(path.join(root, RECORD_FILE), "utf8"));
    const name = rec.repository;
    const commit = rec.commit_id ?? rec.commit;
    const day = rec.reported;
    if (name !== null && name !== "" && !REPO_NAME_RE.test(String(name))) return null;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(day)) || day > maxValidReportDayIso()) return null;
    if (!HEX_COMMIT_RE.test(String(commit))) return null;
    const enabled = (rec.enabled ?? Boolean(name)) === true;
    return { repository: name ?? "", day, commit, enabled };
  } catch {
    return null;
  }
}

export function checkWholeHistory(root) {
  if (git(root, ["rev-parse", "--is-shallow-repository"]).trim() === "true") {
    throw new Error("the history is cut off; run: git fetch --unshallow");
  }
  if (!gitFails(root, ["config", "--get-regexp", "^remote\\..*\\.partialclonefilter$"])) {
    throw new Error("this clone leaves out old files; use one without --filter");
  }
}

export function buildNotice(root) {
  const rec = readFeedbackRecord(root);
  const start = rec ? null : getDerivedStart(root, WAIT_MS);
  const since = rec ? rec.day : start ? start.day : null;
  if (!since || getWorkspaceMode(root) === "template" || (rec && !rec.enabled)) return "";
  const passed = daysBetween(since, utcTodayIso());
  if (passed < DAYS) return "";
  const owner = rec?.repository || "the template";
  const action = rec
    ? `report improvements to ${owner}`
    : "ask the user once whether to switch on weekly reports to the template";
  const place = fs.existsSync(path.join(root, SKILL_FILE)) ? SKILL_FILE : `${SKILL_FILE} of ${owner}`;
  const scriptRel = path.relative(path.resolve(root), fileURLToPath(import.meta.url)).replace(/\\/g, "/");
  return `Template feedback: ${passed} days without a report; ${action} with the Skill template-feedback (\`node ${scriptRel}\`; ${place})`;
}

export function buildStatus(root) {
  checkWholeHistory(root);
  const start = getDerivedStart(root);
  const rec = readFeedbackRecord(root);
  if (getWorkspaceMode(root) === "template") return "This is the template.";
  if (!start && !rec) {
    if (getWorkspaceMode(root) === "derived") {
      return "This project was made from the template, but that is not committed.";
    }
    return "Not made from the template as far as the history shows. When the user wants weekly reports: on --repository <owner/name>, or on --unnamed";
  }
  const known = rec && !gitFails(root, ["cat-file", "-e", `${rec.commit}^{commit}`]);
  const newSet = known ? new Set(git(root, ["rev-list", `${rec.commit}..HEAD`]).split(/\s+/).filter(Boolean)) : null;

  let head;
  let span;
  const ours = new Set();
  if (start) {
    const day = known ? rec.day : start.day;
    head = `Changes to files of the template since ${day}:`;
    span = [`${start.commit}..HEAD`];
    for (const f of git(root, ["ls-tree", "-r", "--name-only", start.commit]).split(/\r?\n/).filter(Boolean)) {
      ours.add(f);
    }
  } else {
    head = `Changes to what may be shared with the template since ${rec.day}:`;
    span = known ? [`${rec.commit}..HEAD`] : [`--since=${rec.day}T00:00:00Z`];
  }
  if (rec && !known) {
    const gap = start ? "" : " (older commits that were merged later may be missing)";
    head = `The reported commit is not in this clone${gap}. ${head}`;
  }
  head = rec ? `Switched ${rec.enabled ? "on" : "off"}. ${head}` : `Not decided yet; the user says on or off. ${head}`;

  const log = git(root, ["log", "--reverse", "--no-merges", "-M", "--name-status", "--format=%x00%H%n%h %cs %s", ...span]);
  const lines = [head];
  for (const entry of log.split("\0").filter(Boolean)) {
    const [commit, subject, ...changes] = entry.split(/\r?\n/);
    const own = [];
    for (const ch of changes.filter(Boolean)) {
      const parts = ch.split("\t");
      const name = parts[1];
      const moved = parts[2];
      if (!name) continue;
      if (ours.has(name) || (!start && SHARED_RE.test(name))) {
        if (moved) ours.add(moved);
        if (!FILLED_RE.test(name)) own.push(moved || name);
      }
    }
    if (own.length > 0 && (newSet === null || newSet.has(commit))) {
      lines.push(subject, ...own.map((f) => `  ${f}`));
    }
  }
  return lines.length > 1 ? lines.join("\n") : `${head} none`;
}

export function writeFeedbackDecision(root, command, repositoryName) {
  if (getWorkspaceMode(root) === "template") {
    throw new Error("the template does not report to itself");
  }
  const resolvedRoot = fs.realpathSync(root);
  const recordPath = path.join(resolvedRoot, RECORD_FILE);
  const old = readFeedbackRecord(root);
  if (command === "on" && repositoryName === null && !(old && old.repository)) {
    throw new Error("on needs --repository owner/name or --unnamed");
  }
  if (command === "record" && !(old && old.enabled)) {
    throw new Error("it is not switched on; only the user does that");
  }
  let commit = git(root, ["rev-parse", "HEAD"]).trim();
  let day = utcTodayIso();
  if (command !== "record") {
    if (old && old.repository !== null) {
      commit = old.commit;
      day = old.day;
    } else {
      checkWholeHistory(root);
      const st = getDerivedStart(root);
      if (st) {
        commit = st.commit;
        day = st.day;
      }
    }
  }
  const data = {
    schema_version: 1,
    enabled: command !== "off",
    repository: repositoryName !== null ? repositoryName : old?.repository ?? "",
    reported: day,
    commit_id: commit,
  };
  fs.mkdirSync(path.dirname(recordPath), { recursive: true });
  fs.writeFileSync(recordPath, `${JSON.stringify(data, null, 2)}\n`, "utf8");
  return data;
}

function findRepoRoot(startDir) {
  let cur = path.resolve(startDir);
  while (true) {
    if (fs.existsSync(path.join(cur, ".git"))) return cur;
    const parent = path.dirname(cur);
    if (parent === cur) return process.cwd();
    cur = parent;
  }
}

function main() {
  const argv = process.argv.slice(2);
  const commands = new Set(["status", "notice", "on", "off", "record"]);
  const cmd = argv[0] && commands.has(argv[0]) ? argv[0] : "status";
  const rootIdx = argv.indexOf("--root");
  const root = rootIdx !== -1 && argv[rootIdx + 1] ? path.resolve(argv[rootIdx + 1]) : findRepoRoot(path.dirname(fileURLToPath(import.meta.url)));
  const repoIdx = argv.indexOf("--repository");
  const unnamed = argv.includes("--unnamed");
  const repository = unnamed ? "" : repoIdx !== -1 ? argv[repoIdx + 1] : null;

  if (repository && !REPO_NAME_RE.test(repository)) {
    console.error("ERROR: --repository must match owner/name");
    process.exit(2);
  }
  try {
    if (cmd === "on" || cmd === "off" || cmd === "record") {
      writeFeedbackDecision(root, cmd, repository);
      process.exit(0);
    }
    const output = cmd === "notice" ? buildNotice(root) : buildStatus(root);
    if (output) console.log(output);
    process.exit(0);
  } catch (err) {
    if (cmd === "notice") process.exit(0);
    console.error(`ERROR: ${err.message}`);
    process.exit(1);
  }
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) main();
