#!/usr/bin/env node
// Unified 3-provider (Claude / Codex / Antigravity) native Node 26 ESM PreToolUse Guard.
// Grounded in OWASP Top 10 for Agentic Applications (ASI01-ASI10), NIST AI RMF, and
// Deep Items #2 (syntax-parsed command bypass/exfil), #13 (git-common-dir), #15 (taint isolation),
// #16 (merge-queue serialization + main sync + trailers), #22 (fail-closed), and §2.5 (4-layer Sandbox).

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
import { isPidAlive, resolveCanonicalRoot } from "../lib/runtime-root.mjs";
import { assertWorkspaceWriteScope } from "../sandbox-runner.mjs";

const GUARDRAIL_SELF_PATHS = Object.freeze([
  "scripts/hooks/pre-tool-use.mjs",
  "scripts/lib/policy-constants.mjs",
  "scripts/sandbox-runner.mjs",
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

/**
 * Syntax-aware command classifier (#2 & §2.5 network egress):
 * splits command pipelines/segments and detects inline-script evasion,
 * pipe-to-shell remote execution, and unauthorized network exfiltration.
 */
export function detectDangerousShellSyntax(command) {
  const raw = String(command ?? "");
  if (!raw.trim()) return null;

  // 1. Pipe-to-shell remote code execution (curl|sh, wget|bash, iwr|iex)
  if (/\b(?:curl|wget|Invoke-WebRequest|iwr|irm)\b[\s\S]*?\|\s*(?:sh|bash|zsh|pwsh|powershell|iex|Invoke-Expression)\b/i.test(raw)) {
    return {
      id: "pipe-to-shell-rce",
      fix: "Never pipe remote scripts directly into a shell. Inspect and verify pinned artifacts locally.",
    };
  }

  // 2. PowerShell encoded command bypass
  if (/\b(?:powershell|pwsh)\b[^\n]*(?:-enc(?:odedcommand)?|-e\s+[A-Za-z0-9+/=]{16,})\b/i.test(raw)) {
    return {
      id: "encoded-shell-bypass",
      fix: "Encoded shell commands are blocked by syntax policy (#2). Run plain, auditable commands.",
    };
  }

  // 3. Inline interpreter evasion targeting destructive filesystem ops or secrets
  const inlineInterpreter = /\b(?:node|python3?|perl|ruby|pwsh|powershell)\b[^\n]*(?:\s-(?:e|p|c|Command)\s+)/i.test(raw);
  if (inlineInterpreter) {
    const dangerousInline =
      /(?:rmSync|rmdirSync|unlinkSync|shutil\.rmtree|os\.remove|Remove-Item)\s*\([^)]*(?:\/|\.\.|~|\.git|C:\\\\Windows)|\b(?:readFileSync|open)\s*\([^)]*(?:\.env(?!\.example)|secrets[\\/]|\.ssh|\.aws|\.pem|\.key)/i;
    if (dangerousInline.test(raw)) {
      return {
        id: "inline-script-bypass",
        fix: "Inline interpreter scripts cannot perform root/outside-scope deletions or read secret files (#2).",
      };
    }
  }

  // 4. Unauthorized outbound network exfiltration (POST/PUT/upload via curl/wget to external hosts)
  // Every URL in the command must target localhost/loopback; any external URL or missing URL blocks.
  if (/\b(?:curl|wget)\b[^\n]*(?:-(?:d|F|T)\b|--data(?:-[a-z]+)?\b|--upload-file\b|-X\s*(?:POST|PUT)\b)/i.test(raw)) {
    const urls = raw.match(/https?:\/\/[^\s"'`]+/gi) ?? [];
    const localhostUrlRe = /^https?:\/\/(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?(?:\/|$)/i;
    const allLocalOnly = urls.length > 0 && urls.every((u) => localhostUrlRe.test(u));
    if (!allLocalOnly) {
      return {
        id: "network-egress-exfil",
        fix: "Outbound data upload via curl/wget to non-localhost endpoints is blocked by Sandbox egress policy (§2.5).",
      };
    }
  }

  return null;
}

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
  const canonicalRoot = resolveCanonicalRoot(root);
  const statePath = path.join(canonicalRoot, ".workspace-sessions", "merge-gate.json");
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
  const baseSynced = gate.base_synced === true || env.GUARDED_MERGE_BASE_SYNCED === "1";

  if (!verifyPass) missing.push("1) local `npm run verify:fast` PASS evidence");
  if (!evalPass) missing.push("2) independent-evaluator (`Neon`) `VERDICT: PASS` evidence");
  if (!ciPass) missing.push("3) remote CI required checks PASS");
  if (!noConflicts) missing.push("4) zero merge conflicts");
  if (!baseSynced) missing.push("5) branch rebased/synced against latest `main` (#16)");

  // Check serialized merge-queue.lock contention (#16 — fail-closed even when SESSION_ID is unset)
  const lockPath = path.join(canonicalRoot, ".workspace-sessions", "locks", "merge-queue.lock.json");
  if (fs.existsSync(lockPath)) {
    try {
      const lock = JSON.parse(fs.readFileSync(lockPath, "utf8"));
      const active = Number(lock.expires_at_ms ?? 0) > Date.now() && (!lock.pid || isPidAlive(lock.pid));
      const mySession = String(env.SESSION_ID ?? "").trim();
      if (active && lock.session_id && lock.session_id !== mySession) {
        missing.push(`6) merge-queue.lock currently held by session '${lock.session_id}' (#16)`);
      }
    } catch {
      // corrupt lock ignored (reclaimed on next acquire)
    }
  }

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
    return { exitCode: 0, payload: { decision: "deny", reason: result.reason } };
  }
  if (result.decision === "ask") {
    if (provider === "codex") {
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

  // 0. Indirect Prompt Injection Taint Isolation (#15)
  if (env.UNTRUSTED_TAINT_MODE === "1") {
    if (isWriteTool) {
      return {
        decision: "deny",
        exitCode: 2,
        rule: "untrusted-taint-isolation",
        reason: "[BLOCKED: untrusted-taint-isolation] Write tools are Hard Denied while processing untrusted external content (#15). Return structured data to the clean parent context first.",
      };
    }
    if (
      isShellTool &&
      /(?:\b(?:git\s+(?:push|commit|merge|add|checkout|reset)|gh\s+pr|rm|Remove-Item|del|mv|cp|tee|Set-Content|Out-File|Add-Content|New-Item|mkdir|touch|curl|wget|Invoke-WebRequest|iwr|irm)\b|(?:^|[^0-9])>>?(?!&)|(?:writeFileSync|appendFileSync|unlinkSync|rmSync))/i.test(
        command,
      )
    ) {
      return {
        decision: "deny",
        exitCode: 2,
        rule: "untrusted-taint-isolation",
        reason: "[BLOCKED: untrusted-taint-isolation] Mutating, file-writing, or network shell commands are Hard Denied in untrusted taint mode (#15).",
      };
    }
  }

  // 1. Path-based Hard Deny, Sandbox Boundary (§2.5) & Hold checks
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
      const sandboxScope = assertWorkspaceWriteScope(root, targetPath);
      if (!sandboxScope.allowed) {
        return {
          decision: "deny",
          exitCode: 2,
          rule: sandboxScope.rule,
          reason: `[BLOCKED: ${sandboxScope.rule}] ${sandboxScope.reason}`,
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

  // 2. Command-based Hard Deny, Syntax Bypass (#2), Hold & Guarded Autonomous Merge (#16)
  if (isShellTool && command) {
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

    const syntaxBlock = detectDangerousShellSyntax(command);
    if (syntaxBlock) {
      return {
        decision: "deny",
        exitCode: 2,
        rule: syntaxBlock.id,
        reason: `[BLOCKED: ${syntaxBlock.id}] Command denied by syntax-aware sandbox classifier. Fix: ${syntaxBlock.fix}`,
      };
    }

    const createsForbidden = /(?:mkdir|New-Item|touch|Set-Content|Out-File|tee|>)\s+[^\n]*(?:^|[\s"'/\\])(?:\.agent(?:[\\/]|$)|\.gemini(?:[\\/]|$)|\.cursor(?:[\\/]|$)|\.windsurf(?:[\\/]|$)|\.workspace(?:[\\/]|$)|docs\/02\.architecture|GEMINI\.md|AGENTS\.override\.md|CLAUDE\.local\.md|CODEX\.md)/i;
    if (createsForbidden.test(command)) {
      return {
        decision: "deny",
        exitCode: 2,
        rule: "forbidden-legacy-path",
        reason: "[BLOCKED: forbidden-legacy-path] Shell command attempts to create a forbidden legacy agent directory or instruction file. Use .agents/ and AGENTS.md/CLAUDE.md only.",
      };
    }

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

    if (/\bgh\s+pr\s+merge\b/i.test(command) && env.ENFORCE_GUARDED_MERGE_FILE === "1") {
      const missing = checkGuardedMergePreconditions(root, env);
      if (missing.length > 0) {
        return {
          decision: "deny",
          exitCode: 2,
          rule: "guarded-autonomous-merge",
          reason: `[BLOCKED: guarded-autonomous-merge] Missing merge preconditions: ${missing.join("; ")}. Complete all gates before merging.`,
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
      reason: "[BLOCKED: invalid-hook-payload] PreToolUse received unparseable JSON (Fail-Closed #22).",
    };
    const formattedErr = formatProviderPreToolOutput(provider, parseDeny);
    console.error(parseDeny.reason);
    console.log(JSON.stringify(formattedErr.payload));
    process.exit(formattedErr.exitCode);
  }

  try {
    const result = evaluatePreToolUse(payload, { root, env: process.env });
    const formatted = formatProviderPreToolOutput(provider, result);
    if (result.decision !== "allow") {
      console.error(result.reason);
    }
    console.log(JSON.stringify(formatted.payload));
    if (formatted.exitCode !== 0) {
      process.exit(formatted.exitCode);
    }
  } catch (err) {
    // Fail-Closed security guarantee (#22)
    const crashDeny = {
      decision: "deny",
      exitCode: 2,
      rule: "hook-internal-error-fail-closed",
      reason: `[BLOCKED: fail-closed] PreToolUse encountered an internal error (${err?.message ?? "unknown"}). Blocking tool execution.`,
    };
    const formattedCrash = formatProviderPreToolOutput(provider, crashDeny);
    console.error(crashDeny.reason);
    console.log(JSON.stringify(formattedCrash.payload));
    process.exit(formattedCrash.exitCode);
  }
}
