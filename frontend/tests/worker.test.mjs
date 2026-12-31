import { fileURLToPath } from "node:url";
import { runInNewContext } from "node:vm";
import { build } from "vite";
import { expect, test } from "vitest";

/** What the worker of the built app answers, with nothing around it that a worker lacks. */
let ask;
test("the worker of the built app makes a document readable", async () => {
  const { output } = await build({
    root: fileURLToPath(new URL("..", import.meta.url)),
    logLevel: "silent",
    build: { write: false },
  });
  const file = output.find(({ fileName }) =>
    /render\.worker-.*\.js$/.test(fileName),
  );
  const answers = [];
  const self = { postMessage: (answer) => answers.push(answer) };
  runInNewContext(file.source ?? file.code, {
    self,
    URL,
    URLSearchParams,
    structuredClone,
  });
  ask = (text) => {
    self.onmessage({ data: { text, path: "a.md", root: null } });
    return answers.at(-1);
  };
  expect(ask("# 제목\n\n&amp;&copy; [a](https://x.test/)")?.html).toContain(
    'href="#open?https%3A%2F%2Fx.test%2F"',
  );
}, 60_000);

test("a text that uses up the stack ends in an answer", () => {
  expect(ask("> ".repeat(20_000) + "끝")).toBeNull();
  expect(ask("다음 글")?.html).toContain("다음 글");
});
