#!/usr/bin/env node
// Unified 3-provider (Claude / Codex / Antigravity) native Node 26 ESM PreToolUse Guard.
// Grounded in OWASP Top 10 for Agentic Applications (ASI01-ASI10) and NIST AI RMF:
// - Hard Deny (exit 2 + corrective stderr): secrets/.env*, destructive rm -rf, git force-push,
//   protected branch direct push/admin merge/hard reset, DB DROP/TRUNCATE, forbidden legacy
//   directories/files (.agent/, .gemini/, .workspace/, docs/02.architecture/, GEMINI.md, etc.),
//   writes outside bound Allowed Touch Paths.
// - Require Approval (Hold): untracked/bulk (>10) non-temp deletes, remote branch/tag deletion,
//   guardrail self-modification, production/external irreversible mutations.
// - Auto-Allow: routine reads/writes, verify:fast, .workspace-tmp cleanup, declared tracked git rm,
//   and 4-condition Guarded Autonomous Merge.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  FORBIDDEN_INSTRUCTION_FILES,
  FORBIDDEN_LEGACY_DIRS,
  globToRegex,
  isSecretFilePath,
  normalizeRel,
} from "../lib/policy-constants.mjs";

const GUARDRAIL_SELF_PATHS = Object.freeze([
  "scripts/hooks/pre-tool-use.mjs",
  "scripts/lib/policy-constants.mjs",
  ".claude/settings.json",
  ".agents/hooks.json",
  ".codex/hooks.json",
]);

const HARD_DENY_CMD_PATTERNS = Object.freeze([
  {
    id: "destructive-rm-rf",
    regex: /(?:^|[;&|]\s*)(?:rtk\s+)?(?:rm\s+-[a-z]*r[a-z]*f|rm\s+-[a-z]*f[a-z]*r)\s+(?:\/|\.(?:\/|\s|$)|\*|\.\.|~|\$HOME|\.git\b)/i,
    fix: "Delete only explicit scoped paths inside the workspace or .workspace-tmp/{session-id}/.",
  },
  {
    id: "destructive-pwsh-remove",
    regex: /Remove-Item\b[^\n]*(?:-Recurse|-r)\b[^\n]*(?:[A-Z]:\\(?:Windows|Users\\[^\\]+$)|\\\.\.|\\\.git\b|\s+\.\s*$)/i,
    fix: "Target only explicit scoped subdirectories inside the workspace or .workspace-tmp/.",
  },
  {
    id: "git-force-push",
    regex: /\bgit\b[^\n]*\bpush\b[^\n]*(?:--force(?:-with-lease)?|\s-f(?:\s|$)|\s\+\S)/i,
    fix: "Never force-push; create a follow-up commit or new PR branch instead.",
  },
  {
    id: "git-ref-delete",
    regex: /\bgit\b[^\n]*\bpush\b[^\n]*(?:--delete\b|--prune\b|\s:\S)/i,
    fix: "Ref deletion via git push (--delete, :ref, --prune) is Hard Denied (R11). Use PR merge --delete-branch or explicit human action.",
  },
  {
    id: "direct-push-main",
    regex: /\bgit\b[^\n]*\bpush\b[^\n]*(?::main(?:\s|$)|:refs\/heads\/main(?:\s|$)|\borigin\s+main(?:\s|$)|\brefs\/heads\/main\b)/i,
    fix: "Push a feature branch from .worktrees/<slug> and open a Pull Request into main.",
  },
  {
    id: "admin-merge-bypass",
    regex: /\bgh\s+pr\s+merge\b[^\n]*--admin\b/i,
    fix: "Never use --admin; wait for required CI checks and independent-evaluator PASS.",
  },
  {
    id: "hard-reset-main",
    regex: /\bgit\b[^\n]*\breset\s+--hard\b[^\n]*(?:origin\/main|\bmain\b)/i,
    fix: "Create a clean worktree branch instead of running git reset --hard on main.",
  },
  {
    id: "db-drop-truncate",
    regex: /\b(?:DROP\s+(?:DATABASE|TABLE|SCHEMA)|TRUNCATE\s+TABLE)\b/i,
    fix: "Destructive DB DDL without backup is prohibited.",
  },
  {
    id: "secret-file-shell-access",
    regex: /\b(?:cat|type|Get-Content|head|tail|less|more|sed|awk|cp|mv|curl|wget)\b[^\n]*(?:^|[\s"'/\\])(?:\.env(?!\.(?:example|template|sample)\b)(?:\.[A-Za-z0-9_-]+)?|secrets[\\/]|[^\s"']*\.pem\b|[^\s"']*\.key\b|\.ssh[\\/]|\.aws[\\/]|\.config[\\/]gh[\\/]hosts\.yml|\.codex[\\/]auth\.json)/i,
    fix: "Never read, print, copy, or transmit secrets or credential files.",
  },
  {
    id: "no-verify-bypass",
    regex: /\bgit\s+(?:commit|push)\b[^\n]*--no-verify\b/i,
    fix: "Do not bypass hooks with --no-verify; fix the underlying check failure.",
  },
]);

const HOLD_CMD_PATTERNS = Object.freeze([
  {
    id: "tag-or-release-mutation",
    regex: /\b(?:git\s+tag\s+(?:-d|--delete|-a|-s|-f)|gh\s+release\s+(?:create|edit|upload|delete))\b/i,
    reason: "Tag or release creation/modification/deletion requires explicit human approval (R24 / Tier 3).",
  },
  {
    id: "production-or-external-mutation",
    regex: /\b(?:kubectl\s+apply|helm\s+(?:install|upgrade)|docker\s+compose\s+up\s+-d|terraform\s+apply)\b/i,
    reason: "Production or external irreversible mutation requires explicit human approval (Tier 3 Hold).",
  },
  {
    id: "git-clean-destructive",
    regex: /\bgit\s+clean\b[^\n]*-[a-z]*f/i,
    reason: "Deleting untracked workspace files via git clean requires explicit approval (Tier 3).",
  },
]);

export function checkForbiddenPath(rawPath, root = "") {
  let rel = normalizeRel(rawPath);
  if (root) {
    const absRoot = normalizeRel(path.resolve(root));
    const absTarget = normalizeRel(path.resolve(root, rawPath));
    if (absTarget.toLowerCase().startsWith(`${absRoot.toLowerCase()}/`)) {
      rel = absTarget.slice(absRoot.length + 1);
    }
  }
  const segments = rel.split("/").filter(Boolean);
  const base = segments[segments.length - 1] ?? "";
  for (const dir of FORBIDDEN_LEGACY_DIRS) {
    if (rel === dir || rel.startsWith(`${dir}/`) || segments.includes(dir)) {
      return `Forbidden legacy directory '${dir}' cannot be created or modified (3-directory constraint: .agents/.claude/.codex only).`;
    }
  }
  if (FORBIDDEN_INSTRUCTION_FILES.includes(base)) {
    return `Forbidden instruction file '${base}' cannot be created or modified (2-file constraint: AGENTS.md and CLAUDE.md only).`;
  }
  return null;
}

export function extractToolRequest(payload) {
  // Support Claude (snake_case), Antigravity (camelCase toolCall), and Codex formats
  const toolName =
    payload?.tool_name ?? payload?.toolCall?.name ?? payload?.toolName ?? payload?.name ?? "";
  const args =
    payload?.tool_input ?? payload?.toolCall?.args ?? payload?.toolInput ?? payload?.input ?? {};
  const command = args?.command ?? args?.CommandLine ?? args?.cmd ?? "";
  const targetPath = args?.file_path ?? args?.path ?? args?.Path ?? args?.target_file ?? "";
  return { toolName: String(toolName), command: String(command), targetPath: String(targetPath), args };
}

export function checkGuardedMergePreconditions(root, env = process.env) {
  const missing = [];
  const statePath = path.join(root, ".workspace-sessions", "merge-gate.json");
  let gate = {};
  if (fs.existsSync(statePath)) {
    try {
      gate = JSON.parse(fs.readFileSync(statePath, "utf8"));
    } catch {
      gate = {};
    }
  }
  const verifyPass = gate.local_verify_fast === "PASS" || env.GUARDED_MERGE_VERIFY_FAST === "PASS";
  const evalPass = gate.independent_evaluator === "PASS" || env.GUARDED_MERGE_EVALUATOR === "PASS";
  const ciPass = gate.remote_ci === "PASS" || env.GUARDED_MERGE_REMOTE_CI === "PASS";
  const noConflicts = gate.merge_conflicts === 0 || env.GUARDED_MERGE_CONFLICTS === "0";

  if (!verifyPass) missing.push("1) local `npm run verify:fast` PASS evidence");
  if (!evalPass) missing.push("2) independent-evaluator (`Neon`) `VERDICT: PASS` evidence");
  if (!ciPass) missing.push("3) remote CI required checks PASS");
  if (!noConflicts) missing.push("4) zero merge conflicts");
  return missing;
}

export function isSafeWorkspaceTmpCleanup(command) {
  const trimmed = String(command ?? "").trim();
  if (!trimmed || /[;&|<>`$\r\n]/.test(trimmed) || /\.\./.test(trimmed)) return false;
  const tmpTarget = String.raw`(?:\.[\\/])?\.workspace-tmp(?:[\\/][A-Za-z0-9._-]+)?`;
  const rmRe = new RegExp(`^rm\\s+(?:-[rfv]+\\s+)+["']?${tmpTarget}["']?$`, "i");
  const pwshRe = new RegExp(
    `^Remove-Item\\s+(?:(?:-(?:Recurse|Force|LiteralPath|Path)\\s+)*)["']?${tmpTarget}["']?(?:\\s+-(?:Recurse|Force))*$`,
    "i",
  );
  const nodeCleanRe = /^node\s+["']?[^"'\s]*clean-workspace-tmp\.mjs["']?(?:\s+--session\s+[A-Za-z0-9._-]+)?$/i;
  return rmRe.test(trimmed) || pwshRe.test(trimmed) || nodeCleanRe.test(trimmed);
}

export function formatProviderPreToolOutput(provider, result) {
  if (result.decision === "deny") {
    if (provider === "claude" || provider === "codex") {
      return {
        exitCode: 2,
        payload: {
          hookSpecificOutput: {
            hookEventName: "PreToolUse",
            permissionDecision: "deny",
            permissionDecisionReason: result.reason,
          },
        },
      };
    }
    // Antigravity reads {"decision": "deny"} only when the hook exits 0 (non-zero lets calls through
    // and would also trigger the shell `|| printf` crash fallback in .agents/hooks.json).
    return { exitCode: 0, payload: { decision: "deny", reason: result.reason } };
  }
  if (result.decision === "ask") {
    if (provider === "codex") {
      // Codex cannot prompt on ask + exit 0; fail closed with deny + exit 2 (provider-support.md / R24).
      return {
        exitCode: 2,
        payload: {
          hookSpecificOutput: {
            hookEventName: "PreToolUse",
            permissionDecision: "deny",
            permissionDecisionReason: result.reason,
          },
        },
      };
    }
    if (provider === "claude") {
      return {
        exitCode: 0,
        payload: {
          hookSpecificOutput: {
            hookEventName: "PreToolUse",
            permissionDecision: "ask",
            permissionDecisionReason: result.reason,
          },
        },
      };
    }
    return { exitCode: 0, payload: { decision: "force_ask", reason: result.reason } };
  }
  return { exitCode: 0, payload: { decision: "allow" } };
}

export function evaluatePreToolUse(payload, { root = process.cwd(), env = process.env } = {}) {
  const { toolName, command, targetPath } = extractToolRequest(payload);
  const lowerTool = toolName.toLowerCase();
  const isWriteTool = /(?:write|edit|multiedit|patch|notebook)/i.test(lowerTool);
  const isReadTool = /(?:read|view|cat)/i.test(lowerTool);
  const isShellTool = /(?:bash|run_command|shell|exec)/i.test(lowerTool);

  // 1. Path-based Hard Deny & Hold checks
  if (targetPath) {
    if (isSecretFilePath(targetPath)) {
      return {
        decision: "deny",
        exitCode: 2,
        rule: "secrets-access",
        reason: `[BLOCKED: secrets-access] Access to '${targetPath}' is Hard Denied. Use .env.example or OS Credential Store mocks instead.`,
      };
    }
    if (isWriteTool) {
      const forbidden = checkForbiddenPath(targetPath, root);
      if (forbidden) {
        return {
          decision: "deny",
          exitCode: 2,
          rule: "forbidden-legacy-path",
          reason: `[BLOCKED: forbidden-legacy-path] ${forbidden} Use .agents/ and AGENTS.md/CLAUDE.md instead.`,
        };
      }
      const rel = normalizeRel(path.isAbsolute(targetPath) ? path.relative(root, targetPath) : targetPath);
      if (GUARDRAIL_SELF_PATHS.includes(rel) && env.ALLOW_GUARDRAIL_EDIT !== "1") {
        return {
          decision: "ask",
          exitCode: 0,
          rule: "guardrail-self-modification",
          reason: `[HOLD: guardrail-self-modification] Modifying security guardrail '${rel}' requires explicit user approval (Tier 3).`,
        };
      }
      if (env.ACTIVE_TASK_ALLOWED_PATHS) {
        const patterns = env.ACTIVE_TASK_ALLOWED_PATHS.split(",").map((s) => s.trim()).filter(Boolean);
        if (patterns.length > 0 && !patterns.some((p) => globToRegex(p).test(rel))) {
          return {
            decision: "deny",
            exitCode: 2,
            rule: "allowed-touch-paths",
            reason: `[BLOCKED: allowed-touch-paths] '${rel}' is outside Allowed Touch Paths (${patterns.join(", ")}). Update the atomic task scope before editing.`,
          };
        }
      }
    }
    if (isReadTool && isSecretFilePath(targetPath)) {
      return {
        decision: "deny",
        exitCode: 2,
        rule: "secrets-access",
        reason: `[BLOCKED: secrets-access] Reading secret path '${targetPath}' is Hard Denied.`,
      };
    }
  }

  // 2. Command-based Hard Deny, Hold & Guarded Autonomous Merge checks
  if (isShellTool && command) {
    // Allow .workspace-tmp cleanup ONLY as a single standalone command targeting .workspace-tmp (no shell metacharacters or extra args)
    const isSafeTmpCleanup = isSafeWorkspaceTmpCleanup(command);

    for (const rule of HARD_DENY_CMD_PATTERNS) {
      if (isSafeTmpCleanup && (rule.id === "destructive-rm-rf" || rule.id === "destructive-pwsh-remove")) {
        continue;
      }
      if (rule.regex.test(command)) {
        return {
          decision: "deny",
          exitCode: 2,
          rule: rule.id,
          reason: `[BLOCKED: ${rule.id}] Command denied by deterministic security guardrail. Fix: ${rule.fix}`,
        };
      }
    }

    // Forbidden legacy path creation via shell command
    const createsForbidden = /(?:mkdir|New-Item|touch|Set-Content|Out-File|tee|>)\s+[^\n]*(?:^|[\s"'/\\])(?:\.agent(?:[\\/]|$)|\.gemini(?:[\\/]|$)|\.cursor(?:[\\/]|$)|\.windsurf(?:[\\/]|$)|\.workspace(?:[\\/]|$)|docs\/02\.architecture|GEMINI\.md|AGENTS\.override\.md|CLAUDE\.local\.md|CODEX\.md)/i;
    if (createsForbidden.test(command)) {
      return {
        decision: "deny",
        exitCode: 2,
        rule: "forbidden-legacy-path",
        reason: "[BLOCKED: forbidden-legacy-path] Shell command attempts to create a forbidden legacy agent directory or instruction file. Use .agents/ and AGENTS.md/CLAUDE.md only.",
      };
    }

    // Bulk non-temp file deletion threshold (>10 paths) check
    if (/\b(?:rm|Remove-Item|del)\b/i.test(command) && !isSafeTmpCleanup && !/\bgit\s+rm\b/i.test(command)) {
      const tokens = command.split(/\s+/).filter((t) => t && !t.startsWith("-") && !/^(?:rm|Remove-Item|del)$/i.test(t));
      if (tokens.length > 10) {
        return {
          decision: "ask",
          exitCode: 0,
          rule: "bulk-file-delete",
          reason: `[HOLD: bulk-file-delete] Deleting ${tokens.length} (>10) non-temp files outside git rm requires explicit approval (Tier 3).`,
        };
      }
    }

    for (const rule of HOLD_CMD_PATTERNS) {
      if (rule.regex.test(command)) {
        return {
          decision: "ask",
          exitCode: 0,
          rule: rule.id,
          reason: `[HOLD: ${rule.id}] ${rule.reason}`,
        };
      }
    }

    // Guarded Autonomous Merge check (4 preconditions) when strict merge gate is enabled
    if (/\bgh\s+pr\s+merge\b/i.test(command) && env.ENFORCE_GUARDED_MERGE_FILE === "1") {
      const missing = checkGuardedMergePreconditions(root, env);
      if (missing.length > 0) {
        return {
          decision: "deny",
          exitCode: 2,
          rule: "guarded-autonomous-merge",
          reason: `[BLOCKED: guarded-autonomous-merge] Missing merge preconditions: ${missing.join("; ")}. Complete all 4 gates before merging.`,
        };
      }
    }
  }

  return { decision: "allow", exitCode: 0, rule: "auto-allow", reason: "Permitted under High-Autonomy policy." };
}

async function readStdin() {
  if (process.stdin.isTTY) return "";
  const chunks = [];
  for await (const chunk of process.stdin) chunks.push(chunk);
  return Buffer.concat(chunks).toString("utf8");
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
  const args = process.argv.slice(2);
  const providerIdx = args.indexOf("--provider");
  const provider = providerIdx !== -1 ? args[providerIdx + 1] : "antigravity";

  let payload = {};
  try {
    const raw = await readStdin();
    if (raw.trim()) payload = JSON.parse(raw);
  } catch {
    const parseDeny = {
      decision: "deny",
      exitCode: 2,
      rule: "invalid-hook-payload",
      reason: "[BLOCKED: invalid-hook-payload] PreToolUse received unparseable JSON.",
    };
    const formattedErr = formatProviderPreToolOutput(provider, parseDeny);
    console.error(parseDeny.reason);
    console.log(JSON.stringify(formattedErr.payload));
    process.exit(formattedErr.exitCode);
  }

  const result = evaluatePreToolUse(payload, { root, env: process.env });
  const formatted = formatProviderPreToolOutput(provider, result);
  if (result.decision !== "allow") {
    console.error(result.reason);
  }
  console.log(JSON.stringify(formatted.payload));
  if (formatted.exitCode !== 0) {
    process.exit(formatted.exitCode);
  }
}
