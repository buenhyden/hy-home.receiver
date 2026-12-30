// Wrong on purpose: lint.test.mjs expects one finding for each line that names a rule.
async function save(): Promise<void> {
  await Promise.resolve();
}

export function wrong(kind: "a" | "b", given: unknown): void {
  save(); // typescript(no-floating-promises)
  const loose = given as any; // typescript(no-explicit-any)
  loose.call(); // typescript(no-unsafe-call)
  // typescript(switch-exhaustiveness-check)
  switch (kind) {
    case "a":
      break;
  }
}
