import { afterAll, beforeAll, expect, test } from "vitest";

/** Fast unit test of render.worker.ts without running a full Vite production build. */
const answers = [];
const previousSelf = globalThis.self;
let ask;

beforeAll(async () => {
  const workerSelf = {
    onmessage: null,
    postMessage: (answer) => answers.push(answer),
  };
  globalThis.self = workerSelf;
  await import("../src/features/wiki/render.worker.ts");
  ask = (text) => {
    answers.length = 0;
    workerSelf.onmessage({ data: { text, path: "a.md", root: null } });
    return answers.at(-1);
  };
});

afterAll(() => {
  globalThis.self = previousSelf;
});

test("the worker makes a document readable with rewritten links", () => {
  expect(ask("# 제목\n\n&amp;&copy; [a](https://x.test/)")?.html).toContain(
    'href="#open?https%3A%2F%2Fx.test%2F"',
  );
});

test("a text that uses up the stack ends in a null answer and recovers", () => {
  expect(ask("> ".repeat(20_000) + "끝")).toBeNull();
  expect(ask("다음 글")?.html).toContain("다음 글");
});
