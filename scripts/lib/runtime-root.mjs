// Cross-OS (Windows + Linux) canonical runtime root resolver, atomic file writer,
// and PID liveness helper for .worktrees/<id> <-> top-level root runtime binding (#1, #13, #20).

import { execFileSync } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";

function cleanGitEnv() {
  const env = {};
  for (const [k, v] of Object.entries(process.env)) {
    if (!k.startsWith("GIT_")) env[k] = v;
  }
  return env;
}

/**
 * Resolves the single canonical repository root that owns `.workspace-memory` and
 * `.workspace-sessions` across the primary checkout and every linked `.worktrees/<id>`.
 * Falls back to `path.resolve(startDir)` for isolated non-git directories (e.g., unit tests).
 */
export function resolveCanonicalRoot(startDir) {
  const resolved = path.resolve(startDir || process.cwd());
  if (!fs.existsSync(resolved)) return resolved;
  const env = cleanGitEnv();
  try {
    const commonDirRaw = execFileSync(
      "git",
      ["-c", "safe.directory=*", "rev-parse", "--git-common-dir"],
      { cwd: resolved, env, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] },
    ).trim();
    if (!commonDirRaw) return resolved;
    const commonDirAbs = path.resolve(resolved, commonDirRaw);
    // Only bind if startDir is actually inside the same repository tree (avoid climbing out of /tmp test dirs)
    const repoTopRaw = execFileSync(
      "git",
      ["-c", "safe.directory=*", "rev-parse", "--show-toplevel"],
      { cwd: resolved, env, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] },
    ).trim();
    const repoTopAbs = path.resolve(repoTopRaw);
    const relToTop = path.relative(repoTopAbs, resolved);
    if (relToTop.startsWith("..") || path.isAbsolute(relToTop)) {
      return resolved;
    }
    if (path.basename(commonDirAbs) === ".git") {
      return path.dirname(commonDirAbs);
    }
    return repoTopAbs;
  } catch {
    return resolved;
  }
}

/**
 * Crash-safe atomic write via sibling temp file + rename (#1).
 */
export function atomicWriteFileSync(targetPath, content, encoding = "utf8") {
  const dir = path.dirname(targetPath);
  fs.mkdirSync(dir, { recursive: true });
  const tmpName = `.${path.basename(targetPath)}.tmp-${process.pid}-${crypto.randomBytes(6).toString("hex")}`;
  const tmpPath = path.join(dir, tmpName);
  try {
    fs.writeFileSync(tmpPath, content, encoding);
    fs.renameSync(tmpPath, targetPath);
  } catch (err) {
    try {
      if (fs.existsSync(tmpPath)) fs.unlinkSync(tmpPath);
    } catch {
      // ignore cleanup error
    }
    throw err;
  }
}

/**
 * Checks whether a local process ID is still alive across Windows and POSIX (#20).
 */
export function isPidAlive(pid) {
  const num = Number(pid);
  if (!Number.isInteger(num) || num <= 0) return false;
  try {
    process.kill(num, 0);
    return true;
  } catch (err) {
    // EPERM means the process exists but belongs to another user; ESRCH means dead.
    return err?.code === "EPERM";
  }
}

export function sha256File(filePath) {
  const hash = crypto.createHash("sha256");
  hash.update(fs.readFileSync(filePath));
  return hash.digest("hex");
}
