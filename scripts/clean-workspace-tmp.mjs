#!/usr/bin/env node
// Standalone Node 26 ESM utility to delete .workspace-tmp/ (and empty parent) completely.
import path from "node:path";
import { fileURLToPath } from "node:url";
import { cleanupWorkspaceTmp } from "./hooks/stop-self-heal.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const sessionIdx = process.argv.indexOf("--session");
const sessionId = sessionIdx !== -1 ? process.argv[sessionIdx + 1] : null;
const result = cleanupWorkspaceTmp(ROOT, sessionId);
if (result.remaining && !sessionId) {
  console.error("CLEAN_TMP_FAILED: .workspace-tmp still exists");
  process.exit(2);
}
console.log(JSON.stringify({ status: "ok", ...result }));
