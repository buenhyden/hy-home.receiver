import { expect, test } from "vitest";
import { greet } from "../src/index";

test("greet names the caller", () => {
  expect(greet("hy-home.receiver")).toBe("Hello, hy-home.receiver");
});
