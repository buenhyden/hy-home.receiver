import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { expect, test } from "vitest";

// A linter that stops reading types still passes clean code, so wrong code must fail.
test("the linter reports every rule the wrong file names", () => {
  const file = "tests/fixtures/wrong.ts";
  const { status, stdout } = spawnSync(
    process.execPath,
    ["node_modules/oxlint/bin/oxlint", "-f", "unix", file],
    { encoding: "utf8" },
  );
  const named = readFileSync(file, "utf8").match(/typescript\([a-z-]+\)/g);
  expect(status).toBe(1);
  for (const rule of named) expect(stdout).toContain(rule);
}, 60_000);
