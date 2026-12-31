import { expect, test } from "vitest";
import { isFile, OUTSIDE, rootOf } from "../src/features/wiki/links";
import { render } from "../src/features/wiki/markdown";

const COMMIT = "a".repeat(40);
const ROOT = `https://github.com/owner/name/blob/${COMMIT}`;
const hrefs = (text: string, root: string | null = ROOT) =>
  [
    ...render(text, "docs/a.md", root).html.matchAll(/<a [^>]*href="([^"]*)"/g),
  ].map(([, href = ""]) =>
    href.startsWith(OUTSIDE)
      ? decodeURIComponent(href.slice(OUTSIDE.length))
      : href.replaceAll("&amp;", "&"),
  );

test.each([
  ["b.md", "#beside?path=docs%2Fb.md"],
  ["../README.md#한-글", "#beside?path=README.md&at=%ED%95%9C-%EA%B8%80"],
  ["/x/b.md#L3-L9", "#beside?path=x%2Fb.md&at=L3-L9"],
  ["sub/", "#beside?path=docs%2Fsub"],
  ["../", "#beside?path=README.md"],
  [`${ROOT}/x/b.md`, "#beside?path=x%2Fb.md"],
  [`${ROOT.replace("/blob/", "/tree/")}/x`, "#beside?path=x"],
  ["https://example.test/a?b=1&c=2", "https://example.test/a?b=1&c=2"],
  // Another commit of the same repository is another text.
  [
    ROOT.replaceAll("a", "b").replace("bbob", "blob") + "/x.md",
    ROOT.replaceAll("a", "b").replace("bbob", "blob") + "/x.md",
  ],
])("a link to %s becomes %s", (address, expected) => {
  expect(hrefs(`[a](${address})`)).toEqual([expected]);
});

test.each([
  "http://example.test/",
  "mailto:a@example.test",
  "javascript:alert(1)",
  "file:///C:/a",
  "//[",
])("a link to %s stays text", (address) => {
  const { html } = render(`[이름](${address})`, "docs/a.md", ROOT);
  expect(html).not.toContain("<a");
  expect(html).toContain("이름");
});

test("a document of no repository has neighbors but no address for them", () => {
  expect(hrefs("[a](b.md) [b](https://example.test/)", null)).toEqual([
    "#beside?path=docs%2Fb.md",
    "https://example.test/",
  ]);
  expect(render("[a](%zz)", "docs/a.md", null).html).not.toContain("invalid");
});

test("no picture is loaded and no HTML of the text is kept", () => {
  const { html } = render(
    '![그림 <b>](https://example.test/x.png)\n\n<script>alert(1)</script><img src="x" onerror="alert(1)">',
    "docs/a.md",
    ROOT,
  );
  expect(html).not.toMatch(/<(img|script|b)\b/);
  expect(html).toContain("[그림: 그림 &lt;b&gt;]");
});

test("a title that looks like a tag does not open one", () => {
  const { html } = render(
    `[a](https://example.test/ '<a href="javascript:x">')`,
    "docs/a.md",
    ROOT,
  );
  expect(html.match(/ href="/g)).toHaveLength(1);
  expect(html).toContain(`href="${OUTSIDE}https%3A%2F%2Fexample.test%2F"`);
  const title = "> <img alt=x>";
  expect(render(`[a](b.md "${title}")`, "docs/a.md", ROOT).html).toContain(
    `title="${title}"`,
  );
});

test("the front matter is no part of the text", () => {
  const made = render("---\ntitle: 합성\n---\n# 제목\n", "a.md", null);
  expect(made.matter).toBe("title: 합성");
  expect(made.html).not.toContain("title: 합성");
});

test("a link inside the document names the heading as the reader does", () => {
  expect(hrefs("[a](#한-글)\n\n## 한 글")[0]).toMatch(/^#md-/);
});

test("a repository needs a whole name and a whole commit", () => {
  const good = {
    source_kind: "git" as const,
    repository: "owner/name",
    first_commit: COMMIT,
  };
  expect(rootOf(good)).toBe(ROOT);
  expect(rootOf({ ...good, repository: "../name" })).toBeNull();
  expect(rootOf({ ...good, first_commit: "main" })).toBeNull();
  expect(rootOf({ ...good, source_kind: "document" })).toBeNull();
  expect(["a/b", "a//b", "../b", "a/."].map(isFile)).toEqual([
    true,
    false,
    false,
    false,
  ]);
});
