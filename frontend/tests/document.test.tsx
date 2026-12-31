// @vitest-environment jsdom
import { clearMocks } from "@tauri-apps/api/mocks";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import {
  DocumentView,
  type Spot,
  spotAt,
} from "../src/features/wiki/DocumentView";
import type { Rendered } from "../src/features/wiki/markdown";
import type { Work } from "../src/features/wiki/render.worker";
import type { SourceDocument } from "../src/lib/wiki";
import { calls, mockApp, settle } from "./app";

const ID = "0190a1b2-0000-7000-8000-000000000001";
const NEXT = "0190a1b2-0000-7000-8000-000000000002";
const COMMIT = "a".repeat(40);
const ROOT = `https://github.com/owner/name/blob/${COMMIT}`;
const one: SourceDocument = {
  document: ID,
  project: "alpha",
  source_kind: "git",
  repository: "owner/name",
  path: "docs/a.md",
  first_commit: COMMIT,
  observed_to: null,
  body: "첫 줄\n둘째 줄\n셋째 줄",
};
const MADE: Rendered = {
  matter: null,
  sections: [{ id: "md-part", heading: "부분", level: 2 }],
  html:
    '<h2 id="md-part">부분</h2><p><a href="#md-part">안</a> ' +
    '<a href="#beside?path=docs%2Fb.md&amp;at=L2-L3">이웃</a> ' +
    '<a href="#md-gone">없음</a> <a href="#md-L2">둘째</a> ' +
    '<a href="#open?https%3A%2F%2Fexample.test%2Fa%3Fb%3D1%26c%3D2">밖</a></p>',
};

/** What the worker answers. `undefined` never comes. */
let made: Rendered | null | undefined;
let ended: number;
let given: Work[];
let replies: Parameters<typeof mockApp>[0];
const open = vi.fn<(spot: Spot) => void>();
const back = vi.fn<() => void>();
const scrolled = vi.fn<() => void>();

class FakeWorker {
  onmessage: ((event: { data: unknown }) => void) | null = null;
  onerror: (() => void) | null = null;
  postMessage(work: Work) {
    given.push(work);
    queueMicrotask(() => {
      if (made !== undefined) this.onmessage?.({ data: made });
    });
  }
  terminate() {
    ended += 1;
  }
}
class NoObserver {
  observe() {}
  disconnect() {}
}

beforeEach(() => {
  made = MADE;
  ended = 0;
  given = [];
  vi.stubGlobal("Worker", FakeWorker);
  vi.stubGlobal("ResizeObserver", NoObserver);
  Element.prototype.scrollIntoView = scrolled;
  replies = {
    wiki_document: () => one,
    wiki_beside: () => ({ ...one, document: NEXT }),
    open_link: () => null,
    wiki_open_source: () => null,
  };
  mockApp(replies);
});
afterEach(() => {
  cleanup();
  clearMocks();
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

const show = async (spot: Partial<Spot> = {}) => {
  render(
    <DocumentView
      spot={{ document: ID, lines: null, heading: null, ...spot }}
      backTo="검색으로"
      back={back}
      open={open}
      openSettings={() => undefined}
    />,
  );
  await settle();
};
const asked = (command: string) =>
  calls.filter((call) => call.command === command).map((call) => call.payload);
const follow = (name: string) =>
  settle(() => {
    // `fireEvent` says whether the window would have followed the link itself.
    expect(fireEvent.click(screen.getByRole("link", { name }))).toBe(false);
  });
const press = (name: string) =>
  settle(() => {
    const button = screen.getByRole("button", { name });
    // As a browser does.
    button.focus();
    button.click();
  });

test("the evidence leads to its lines in the document", async () => {
  await show({ lines: [2, 3] });
  const marked = document.querySelectorAll("mark");
  expect([...marked].map((line) => line.textContent)).toEqual([
    "둘째 줄",
    "셋째 줄",
  ]);
  expect(document.activeElement).toBe(marked[0]?.closest("li"));
  expect(screen.getByText("2–3행을 표시했습니다.")).toBeTruthy();
  expect(given).toHaveLength(0);
  await press("읽기 좋게 보기");
  expect(screen.getByRole("heading", { name: "부분" })).toBeTruthy();
});

test("lines that the document does not have are not said to be marked", async () => {
  await show({ lines: [9, 12] });
  expect(document.querySelector("mark")).toBeNull();
  expect(screen.queryByText(/표시했습니다/)).toBeNull();
});

test("a link inside goes to its heading and leaves the address of the window", async () => {
  await show();
  const before = window.location.href;
  await follow("안");
  expect(document.activeElement?.id).toBe("md-part");
  expect(scrolled).toHaveBeenCalled();
  expect(window.location.href).toBe(before);
  expect(localStorage.length + sessionStorage.length).toBe(0);
  expect(calls.map(({ command }) => command)).not.toContain("open_link");
});

test("a link to a neighbor opens it in the app with its lines", async () => {
  await show();
  await follow("이웃");
  expect(asked("wiki_beside")).toEqual([
    { document: ID, path: "docs/b.md", handler: 0 },
  ]);
  expect(open).toHaveBeenCalledExactlyOnceWith({
    document: NEXT,
    lines: [2, 3],
    heading: null,
  });
  expect(asked("open_link")).toHaveLength(0);
});

test("a neighbor that the wiki lacks is asked for on GitHub", async () => {
  replies.wiki_beside = () => ({ ...one, document: null });
  await show();
  await follow("이웃");
  expect(asked("open_link")).toEqual([
    { address: `${ROOT}/docs/b.md#L2-L3`, handler: 0 },
  ]);
  expect(open).not.toHaveBeenCalled();
});

test("without a repository a missing neighbor is only said", async () => {
  replies.wiki_beside = () => ({
    ...one,
    source_kind: "document",
    document: null,
  });
  await show();
  await follow("이웃");
  expect(asked("open_link")).toHaveLength(0);
  expect(screen.getByText(/이 링크의 문서는 위키에 없습니다/)).toBeTruthy();
});

test("a link to the outside goes to the app, and a no is no error", async () => {
  replies.open_link = () => {
    // oxlint-disable-next-line typescript/only-throw-error
    throw "CANCELLED";
  };
  await show();
  await follow("밖");
  expect(asked("open_link")).toEqual([
    { address: "https://example.test/a?b=1&c=2", handler: 0 },
  ]);
  expect(screen.queryByText(/링크를 열지 못했습니다/)).toBeNull();
});

test("a place that is not there is said, and a line opens the lines", async () => {
  await show();
  await follow("없음");
  expect(screen.getByText(/가리키는 자리를 찾지 못했습니다/)).toBeTruthy();
  await follow("둘째");
  expect(open).toHaveBeenCalledExactlyOnceWith({
    document: ID,
    lines: [2, 2],
    heading: null,
  });
});

test("an earlier link neither opens, nor fails, nor waits after a later one", async () => {
  let fail: (code: string) => void = () => undefined;
  replies.wiki_beside = () =>
    new Promise((_, reject) => {
      fail = reject;
    });
  await show();
  await follow("이웃");
  expect(screen.getByText("링크를 여는 중입니다.")).toBeTruthy();
  await follow("안");
  expect(screen.queryByText("링크를 여는 중입니다.")).toBeNull();
  await settle(() => {
    fail("TIMEOUT");
  });
  expect(screen.queryByText("링크를 열지 못했습니다")).toBeNull();
});

test("a late answer opens nothing after the person left", async () => {
  let give: (value: unknown) => void = () => undefined;
  replies.wiki_beside = () =>
    new Promise((resolve) => {
      give = resolve;
    });
  await show();
  await follow("이웃");
  cleanup();
  await settle(() => {
    give({ ...one, document: NEXT });
  });
  expect(open).not.toHaveBeenCalled();
});

test("a text that takes too long is stopped and shown as it is", async () => {
  made = undefined;
  const limits: { after: number | undefined; run: () => void }[] = [];
  const real = window.setTimeout;
  vi.stubGlobal("setTimeout", (run: () => void, after?: number) => {
    if (after !== 5_000) return real(run, after);
    limits.push({ after, run });
    return 0;
  });
  await show();
  expect(ended).toBe(0);
  await settle(() => {
    limits.at(-1)?.run();
  });
  expect(limits).not.toHaveLength(0);
  expect(ended).toBeGreaterThan(0);
  expect(document.querySelector("pre")?.textContent).toBe(one.body);
});

test("a text that cannot be made readable is shown as it is", async () => {
  made = null;
  await show();
  expect(screen.getByText(/보기 좋게 바꾸지 못해/)).toBeTruthy();
  expect(document.querySelector("pre")?.textContent).toBe(one.body);
  expect(ended).toBeGreaterThan(0);
});

test("a text of HTML alone is shown raw, where hidden signs are seen", async () => {
  made = { ...MADE, html: "\n" };
  replies.wiki_document = () => ({ ...one, body: "<div>가\u200B</div>" });
  await show();
  expect(screen.getByText("<div>가[U+200B]</div>")).toBeTruthy();
  expect(screen.queryByText(/보이지 않는 글자가/)).toBeNull();
});

test("hidden signs are told of, and the raw text writes them out", async () => {
  made = { ...MADE, html: "<p>가\u200B나</p>" };
  await show();
  expect(screen.getByText("보이지 않는 글자가 있는 문서입니다")).toBeTruthy();
  replies.wiki_document = () => ({ ...one, body: "가\u200B나" });
  cleanup();
  await show();
  await press("원문에서 확인");
  expect(screen.getByText("가[U+200B]나")).toBeTruthy();
  expect(document.activeElement?.tagName).toBe("H1");
});

test("an old edition says so", async () => {
  replies.wiki_document = () => ({
    ...one,
    observed_to: "2026-12-01T00:00:00Z",
  });
  await show();
  expect(screen.getByText("옛 판본의 글입니다")).toBeTruthy();
});

test("a document that is no Markdown stays raw, and one of no repository has no GitHub", async () => {
  replies.wiki_document = () => ({
    ...one,
    source_kind: "document",
    path: "a.txt",
  });
  await show();
  expect(given).toHaveLength(0);
  expect(screen.getByText("둘째 줄")).toBeTruthy();
  expect(screen.queryByRole("button", { name: /GitHub/ })).toBeNull();
});

test("a refusal says what to do", async () => {
  replies.wiki_document = () => {
    // oxlint-disable-next-line typescript/only-throw-error
    throw "NOT_FOUND";
  };
  await show();
  expect(screen.getByText(/없는 자료이거나 읽을 권한이 없습니다/)).toBeTruthy();
});

test.each([
  ["L3", [3, 3], null],
  ["L3-L9", [3, 9], null],
  ["L9-L3", null, null],
  ["L0", null, null],
  ["한-글", null, "한-글"],
  [null, null, null],
])("the place %s", (at, lines, heading) => {
  expect(spotAt(ID, at)).toEqual({ document: ID, lines, heading });
});
