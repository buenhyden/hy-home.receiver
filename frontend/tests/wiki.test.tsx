// @vitest-environment jsdom
import { clearMocks } from "@tauri-apps/api/mocks";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";
import { App } from "../src/App";
import type { AppState, Settings } from "../src/lib/app";
import type { Answer, Found, Models } from "../src/lib/wiki";
import { calls, mockApp, READY, settle } from "./app";

const ID = "0190a1b2-0000-7000-8000-000000000001";
const passage = {
  evidence: `/v1/evidence/${ID}/0`,
  project: "alpha",
  source_kind: "git" as const,
  repository: "owner/name",
  path: "docs/a.md",
  first_line: 1,
  last_line: 3,
  heading: "합성 문서",
  observed_to: null,
};
const FOUND: Found = {
  status: "FOUND",
  meaning: "USED",
  complete: true,
  gaps: [],
  sources: [],
  results: [{ ...passage, text: "본문\u200B입니다.", text_cut: false }],
  knowledge: {
    meaning: "USED",
    complete: true,
    pages: [
      {
        page: ID,
        project: "alpha",
        title: "합성 페이지",
        claim: "합성 주장",
        claim_cut: false,
        standing: "DISPUTED",
        approved_at: "2026-12-01T00:00:00Z",
      },
    ],
  },
  time_scope: { requested: null, resolved: null },
};
const ANSWERED: Answer = {
  status: "ANSWERED",
  model: "synthetic-model",
  cost_usd: null,
  cost_is_most: false,
  generation: { attempted: true },
  excerpts: [
    {
      text: "고른 부분",
      table_head: null,
      first_line: 3,
      last_line: 3,
      evidence: passage.evidence,
      doubted: false,
    },
  ],
  evidence: [passage],
  gaps: [],
  sources: [],
};
const MODELS: Models = {
  models: [{ company: "anthropic", model: "synthetic-model" }],
  spent_usd: 0.5,
  limit_usd: 10,
};

type Reply = (payload: Record<string, unknown>) => unknown;
let state: AppState;
let changed: () => void;
let replies: Record<string, Reply>;

const refuse = (code: string) => () => {
  // The app answers with a code, not with an error object.
  // oxlint-disable-next-line typescript/only-throw-error
  throw code;
};
const asked = (command: string) =>
  calls.filter((call) => call.command === command).map((call) => call.payload);
const wikiCalls = () =>
  calls.filter(({ command }) => /^(wiki_|open_link)/.test(command));
const press = (name: string | RegExp) =>
  settle(() => {
    screen.getByRole("button", { name }).click();
  });
const type = (label: string, value: string) =>
  settle(() =>
    fireEvent.change(screen.getByLabelText(label), { target: { value } }),
  );
const start = async (settings: Partial<Settings> = {}) => {
  state = {
    ...READY,
    settings: {
      ...READY.settings,
      wiki: true,
      wiki_address: "https://wiki.test",
      ...settings,
    },
  };
  render(<App />);
  await settle();
};
const find = async (text = "질문") => {
  await type("질문이나 낱말", text);
  await press("찾기");
};
/** An answer that comes when the test says so. */
const later = () => {
  let give: (value: unknown) => void = () => undefined;
  const reply = new Promise((resolve) => {
    give = resolve;
  });
  return {
    reply: () => reply,
    give: (value: unknown) =>
      settle(() => {
        give(value);
      }),
  };
};

beforeEach(() => {
  replies = {
    wiki_projects: () => ["alpha", "beta"],
    wiki_search: () => FOUND,
    wiki_answer_models: () => MODELS,
    wiki_answer: () => ANSWERED,
    wiki_evidence: () => ({ ...passage, body: "# 원문\n숨은\u200B글" }),
    wiki_open_source: () => null,
    wiki_document: refuse("NOT_FOUND"),
  };
  const reply = (name: string) => (payload: Record<string, unknown>) =>
    replies[name]?.(payload);
  changed = mockApp({
    read_state: () => state,
    ...Object.fromEntries(
      Object.keys(replies).map((name) => [name, reply(name)]),
    ),
  });
});

afterEach(async () => {
  cleanup();
  await settle();
  clearMocks();
});

test("a wiki that is off has no screen and is asked nothing", async () => {
  await start({ wiki: false });
  expect(screen.queryByRole("button", { name: "위키" })).toBeNull();
  await press("설정");
  await press("상태");
  expect(wikiCalls()).toEqual([]);
});

test("nothing is asked before the screen opens, and nothing after the switch went off", async () => {
  await start();
  expect(wikiCalls()).toEqual([]);
  await press("위키");
  expect(wikiCalls().map(({ command }) => command)).toEqual(["wiki_projects"]);
  await find();
  const before = wikiCalls().length;
  state = { ...state, settings: { ...state.settings, wiki: false } };
  await settle(changed);
  expect(screen.queryByLabelText("질문이나 낱말")).toBeNull();
  expect(screen.getByRole("heading", { name: "수신 상태" })).toBeTruthy();
  expect(wikiCalls()).toHaveLength(before);
});

test("a chosen project and day go along, and pages and documents come back", async () => {
  await start();
  await press("위키");
  await type("프로젝트", "project:beta");
  await type("시점", "2026-12-20");
  await find("  가 나 ");
  expect(asked("wiki_search")).toMatchObject([
    { ask: { text: "가 나", project: { project: "beta" }, day: "2026-12-20" } },
  ]);
  expect(screen.getByText("합성 주장")).toBeTruthy();
  expect(screen.getByText("반대 근거 있음")).toBeTruthy();
  expect(screen.getByText("본문[U+200B]입니다.")).toBeTruthy();
  // Neither the question nor a name is where the window keeps things.
  expect(location.href).not.toMatch(/beta|%EA/);
  expect(localStorage).toHaveLength(0);
  expect(sessionStorage).toHaveLength(0);
});

test("the whole wiki is told as a value of its own", async () => {
  await start();
  await press("위키");
  await find();
  expect(asked("wiki_search")).toMatchObject([
    { ask: { project: "everything", day: null } },
  ]);
});

test("a start that is gone from the list searches nowhere until a person chooses", async () => {
  await start({ wiki_project: "gone" });
  await press("위키");
  await find();
  await settle(() =>
    fireEvent.submit(screen.getByRole("form", { name: "위키에서 찾기" })),
  );
  expect(screen.getByText(/지금 쓸 수 없습니다/)).toBeTruthy();
  expect(asked("wiki_search")).toEqual([]);
  expect(asked("wiki_answer")).toEqual([]);
  await type("프로젝트", "project:alpha");
  await press("찾기");
  expect(asked("wiki_search")).toMatchObject([
    { ask: { project: { project: "alpha" } } },
  ]);
});

test("without the list only the start can be searched, never the whole wiki", async () => {
  replies.wiki_projects = refuse("OFFLINE");
  await start({ wiki_project: "alpha" });
  await press("위키");
  const options = within(screen.getByLabelText("프로젝트")).getAllByRole(
    "option",
  );
  expect(options.map((one) => one.textContent)).toEqual(["alpha"]);
  expect(screen.getByText(/\(OFFLINE\)/)).toBeTruthy();
  await find();
  expect(asked("wiki_search")).toMatchObject([
    { ask: { project: { project: "alpha" } } },
  ]);
});

test("a project cannot pass for the whole wiki by its name", async () => {
  replies.wiki_projects = () => ["everything"];
  await start({ wiki_project: "everything" });
  await press("위키");
  await find();
  expect(asked("wiki_search")).toMatchObject([
    { ask: { project: { project: "everything" } } },
  ]);
});

test("an answer is asked only by a person, shows its part and place, and tells the cost", async () => {
  await start();
  await press("위키");
  await find();
  expect(asked("wiki_answer")).toEqual([]);
  expect(screen.getByText(/\$0.5 \/ 상한 \$10/)).toBeTruthy();
  const waiting = later();
  replies.wiki_answer = waiting.reply;
  await press("답 찾기");
  const button = screen.getByRole<HTMLButtonElement>("button", {
    name: "답 찾기",
  });
  expect(button.disabled).toBe(true);
  expect(
    screen.getByLabelText<HTMLSelectElement>("답을 찾을 모델").disabled,
  ).toBe(true);
  button.click();
  await waiting.give({
    ...ANSWERED,
    excerpts: [{ ...ANSWERED.excerpts[0], doubted: true }],
  });
  expect(asked("wiki_answer")).toMatchObject([{ model: "local" }]);
  expect(screen.getByText("고른 부분")).toBeTruthy();
  expect(screen.getByRole("button", { name: "docs/a.md 3–3행" })).toBeTruthy();
  expect(screen.getByText(/확신하지 못함/)).toBeTruthy();
});

test("a company is told of first, is good for one question, and stays after a no", async () => {
  await start();
  await press("위키");
  await find();
  const choice = () =>
    screen.getByLabelText<HTMLSelectElement>("답을 찾을 모델").value;
  await type("답을 찾을 모델", "anthropic");
  expect(screen.getByText(/적은 질문도 함께 갑니다/)).toBeTruthy();
  replies.wiki_answer = refuse("CANCELLED");
  await press("보내고 답 찾기");
  expect(choice()).toBe("anthropic");
  expect(screen.queryByText("답을 받지 못했습니다")).toBeNull();
  expect(asked("wiki_answer_models")).toHaveLength(1);
  replies.wiki_answer = refuse("TIMEOUT");
  await press("보내고 답 찾기");
  expect(asked("wiki_answer")).toMatchObject([
    { model: "anthropic" },
    { model: "anthropic" },
  ]);
  expect(choice()).toBe("local");
  // It may have cost something.
  expect(asked("wiki_answer_models")).toHaveLength(2);
  expect(screen.getByText("합성 주장")).toBeTruthy();
});

test("a question about a time before offers no other company", async () => {
  await start();
  await press("위키");
  await type("시점", "2026-12-20");
  await find();
  expect(screen.queryByLabelText("답을 찾을 모델")).toBeNull();
  expect(asked("wiki_answer_models")).toEqual([]);
});

test("a late answer to an earlier question is not shown", async () => {
  await start();
  await press("위키");
  await find("첫째");
  const answer = later();
  replies.wiki_answer = answer.reply;
  await press("답 찾기");
  await find("둘째");
  await answer.give(ANSWERED);
  expect(screen.queryByText("고른 부분")).toBeNull();
  // The same for a search.
  const slow = later();
  replies.wiki_search = slow.reply;
  await find("셋째");
  replies.wiki_search = () => FOUND;
  await find("넷째");
  await slow.give({ ...FOUND, status: "WEAK_EVIDENCE" });
  expect(screen.queryByText("질문과 거리가 먼 결과입니다")).toBeNull();
});

test("an answer is hidden, and cannot be asked for, once the form says something else", async () => {
  await start();
  await press("위키");
  await find("첫째");
  const waiting = later();
  replies.wiki_answer = waiting.reply;
  await press("답 찾기");
  await type("질문이나 낱말", "둘째");
  await waiting.give(ANSWERED);
  const seen = () => screen.queryByRole("heading", { name: "답 찾기" });
  expect(seen()).toBeNull();
  expect(screen.queryByRole("button", { name: "답 찾기" })).toBeNull();
  expect(screen.getByText(/다시 찾으세요/)).toBeTruthy();
  // The same question again: the answer still belongs to it.
  await type("질문이나 낱말", "첫째");
  expect(seen()).toBeTruthy();
  await type("프로젝트", "project:beta");
  expect(seen()).toBeNull();
});

test("a date that is not complete is not taken for now", async () => {
  await start();
  await press("위키");
  const day = screen.getByLabelText<HTMLInputElement>("시점");
  Object.defineProperty(day, "validity", {
    configurable: true,
    value: { badInput: true },
  });
  await find();
  expect(asked("wiki_search")).toEqual([]);
  expect(screen.getByText(/날짜를 끝까지 적거나/)).toBeTruthy();
});

test("the cost of an answer that came late is told, and a failed read keeps the last one", async () => {
  await start();
  await press("위키");
  await find("첫째");
  const waiting = later();
  replies.wiki_answer = waiting.reply;
  await press("답 찾기");
  await find("둘째");
  replies.wiki_answer_models = () => ({ ...MODELS, spent_usd: 0.75 });
  await waiting.give(ANSWERED);
  expect(screen.getByText(/\$0.75 \/ 상한 \$10/)).toBeTruthy();
  replies.wiki_answer_models = refuse("OFFLINE");
  replies.wiki_answer = () => ANSWERED;
  await press("답 찾기");
  expect(screen.getByText(/\$0.75 \/ 상한 \$10/)).toBeTruthy();
  expect(screen.getByText(/비용을 읽지 못했습니다/)).toBeTruthy();
});

test("the same evidence can be read again after a failure", async () => {
  replies.wiki_evidence = refuse("TIMEOUT");
  await start();
  await press("위키");
  await find();
  await press("합성 문서");
  await press("합성 문서");
  expect(asked("wiki_evidence")).toHaveLength(2);
});

test("evidence opens beside, tells an old version, and gives the focus back", async () => {
  replies.wiki_evidence = () => ({
    ...passage,
    observed_to: "2026-12-10T00:00:00Z",
    body: "숨은\u200B글",
  });
  await start();
  await press("위키");
  await find();
  await press("합성 문서");
  const panel = screen.getByRole("region", { name: "근거의 원문" });
  expect(document.activeElement).toBe(panel);
  expect(asked("wiki_evidence")).toMatchObject([{ document: ID, ordinal: 0 }]);
  expect(within(panel).getByText("숨은[U+200B]글")).toBeTruthy();
  expect(within(panel).getByText("옛 판본의 글입니다")).toBeTruthy();
  replies.wiki_open_source = refuse("BROWSER");
  await press("GitHub에서 열기 (브라우저)");
  expect(asked("wiki_open_source")).toMatchObject([
    { document: ID, firstLine: 1, lastLine: 3 },
  ]);
  expect(within(panel).getByText(/\(BROWSER\)/)).toBeTruthy();
  await settle(() => fireEvent.keyDown(panel, { key: "Escape" }));
  expect(screen.queryByRole("region", { name: "근거의 원문" })).toBeNull();
  expect(document.activeElement).toBe(
    screen.getByRole("button", { name: "합성 문서" }),
  );
});

test("the focus goes to the heading when what opened the evidence is hidden", async () => {
  await start();
  await press("위키");
  await find();
  await press("답 찾기");
  await press("docs/a.md 3–3행");
  await type("질문이나 낱말", "다른 질문");
  await press("닫기");
  expect(document.activeElement).toBe(
    screen.getByRole("heading", { name: "위키", level: 1 }),
  );
});

test("a late answer of another wiki leaves the cost of this one", async () => {
  await start();
  await press("위키");
  await find();
  const waiting = later();
  replies.wiki_answer = waiting.reply;
  await press("답 찾기");
  const settings = { ...state.settings, wiki_address: "https://other.test" };
  state = { ...state, settings };
  await settle(changed);
  await find();
  await waiting.give(ANSWERED);
  expect(screen.getByText(/\$0.5 \/ 상한 \$10/)).toBeTruthy();
});

test("an address that is no evidence is not asked for", async () => {
  const odd = { ...passage, evidence: "/v1/evidence/../sources/1" };
  replies.wiki_search = () => ({
    ...FOUND,
    results: [{ ...odd, text: "글", text_cut: false }],
  });
  await start();
  await press("위키");
  await find();
  await press("합성 문서");
  expect(asked("wiki_evidence")).toEqual([]);
  expect(screen.getByText("근거를 읽지 못했습니다")).toBeTruthy();
});

test.each([
  ["OFFLINE", "연결하지 못했습니다"],
  ["TIMEOUT", "제한 시간"],
  ["TLS", "인증서"],
  ["UNAUTHENTICATED", "토큰을 받지 않습니다"],
  ["DENIED", "권한이 없습니다"],
  ["NOT_FOUND", "없는 자료이거나 읽을 권한이 없습니다"],
  ["CONTRACT", "판이 맞지 않아"],
  ["TOO_LARGE", "너무 큽니다"],
  ["INVALID_RESPONSE", "읽을 수 없습니다"],
  ["BUSY", "잠시 뒤에 다시"],
])("%s is explained, and the question stays", async (code, words) => {
  replies.wiki_search = refuse(code);
  await start();
  await press("위키");
  await find("남는 질문");
  const banner = screen.getByText(new RegExp(`\\(${code}\\)`));
  expect(banner.textContent).toContain(words);
  expect(screen.getByLabelText<HTMLInputElement>("질문이나 낱말").value).toBe(
    "남는 질문",
  );
});

test("a text that is no code of the app is not shown", async () => {
  replies.wiki_search = refuse("secret text of the wiki");
  await start();
  await press("위키");
  await find();
  expect(document.body.textContent).not.toContain("secret text");
  expect(screen.getByText(/\(UNEXPECTED\)/)).toBeTruthy();
});

test("a refused token leads to the settings, and the question is there afterwards", async () => {
  replies.wiki_search = refuse("UNAUTHENTICATED");
  await start();
  await press("위키");
  await find("남는 질문");
  await press("설정 열기");
  expect(screen.getByRole("heading", { name: "설정" })).toBeTruthy();
  await press("위키");
  expect(screen.getByLabelText<HTMLInputElement>("질문이나 낱말").value).toBe(
    "남는 질문",
  );
  expect(asked("wiki_projects")).toHaveLength(2);
});

test("what another wiki said is gone when the address changes", async () => {
  await start();
  await press("위키");
  await find();
  expect(screen.getByText("합성 주장")).toBeTruthy();
  const settings = { ...state.settings, wiki_address: "https://other.test" };
  state = { ...state, settings };
  await settle(changed);
  expect(screen.queryByText("합성 주장")).toBeNull();
});

test("projects of another wiki are not offered after the address changed", async () => {
  await start();
  await press("위키");
  await type("프로젝트", "project:beta");
  const waiting = later();
  replies.wiki_projects = waiting.reply;
  const settings = { ...state.settings, wiki_address: "https://other.test" };
  state = { ...state, settings };
  await settle(changed);
  await find();
  expect(asked("wiki_search")).toEqual([]);
  expect(screen.queryByRole("option", { name: "beta" })).toBeNull();
});

test("settings that cannot be read for a moment lose nothing on the screen", async () => {
  await start();
  await press("위키");
  await find("남는 질문");
  const before = state;
  state = { ...READY, settings_error: "SETTINGS_FILE" };
  await settle(changed);
  state = before;
  await settle(changed);
  expect(screen.getByLabelText<HTMLInputElement>("질문이나 낱말").value).toBe(
    "남는 질문",
  );
  expect(screen.getByText("합성 주장")).toBeTruthy();
});

test("signs that cannot be seen are written out in names and titles too", async () => {
  const [page] = FOUND.knowledge.pages;
  replies.wiki_projects = () => ["al\u200Bpha"];
  replies.wiki_search = () => ({
    ...FOUND,
    results: [
      {
        ...passage,
        heading: "제\u202E목",
        path: "a\u200Bb.md",
        repository: "o/\u00ADr",
        text: "글",
        text_cut: false,
      },
    ],
    knowledge: { ...FOUND.knowledge, pages: [{ ...page, title: "쪽\u200B" }] },
  });
  await start();
  await press("위키");
  await find("물\u200B음");
  const text = document.body.textContent;
  for (const shown of [
    "al[U+200B]pha",
    "제[U+202E]목",
    "a[U+200B]b.md",
    "o/[U+00AD]r",
    "쪽[U+200B]",
    "물[U+200B]음",
  ])
    expect(text).toContain(shown);
  expect(text).not.toMatch(/[\u200B\u202E\u00AD]/);
});

test("the settings and the token of the wiki are saved", async () => {
  await start({ wiki: false, wiki_address: "" });
  await press("설정");
  await settle(() => {
    screen.getByRole("switch", { name: "위키 읽기" }).click();
  });
  await type("위키 주소", "https://wiki.test");
  await type("위키 CA 파일", "C:\\ca.pem");
  await type("처음 찾을 프로젝트", "alpha");
  await press("저장");
  expect(asked("save_settings")).toMatchObject([
    {
      settings: {
        gateway: READY.settings.gateway,
        wiki: true,
        wiki_address: "https://wiki.test",
        wiki_ca_file: "C:\\ca.pem",
        wiki_project: "alpha",
      },
    },
  ]);
  await type("위키 읽기 토큰", "synthetic-wiki-token");
  await press("위키 읽기 토큰 넣기");
  expect(asked("save_token")).toMatchObject([
    { kind: "wiki", token: "synthetic-wiki-token" },
  ]);
});

test("a wrong setting of the wiki is named, but not while the wiki is off", async () => {
  const wiki_problems = [{ setting: "wiki_address", code: "CONFIG_URL" }];
  await start();
  state = { ...state, wiki_problems };
  await settle(changed);
  await press("설정");
  expect(screen.getByText(/쓸 수 없는 주소입니다/)).toBeTruthy();
  state = { ...state, settings: { ...state.settings, wiki: false } };
  await settle(changed);
  expect(screen.queryByText(/쓸 수 없는 주소입니다/)).toBeNull();
});

test("the document of an evidence takes the place of the search and gives it back", async () => {
  Element.prototype.scrollIntoView = () => undefined;
  replies.wiki_document = () => ({
    document: ID,
    project: "alpha",
    source_kind: "document",
    repository: "모음",
    path: "a.txt",
    first_commit: "",
    observed_to: null,
    body: "첫 줄\n둘째 줄\n셋째 줄\n넷째 줄",
  });
  await start();
  await press("위키");
  await find();
  await press("합성 문서");
  await press("문서에서 보기");
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("a.txt");
  expect(document.querySelectorAll("mark")).toHaveLength(3);
  expect(screen.queryByRole("button", { name: "찾기" })).toBeNull();
  await press("검색으로");
  expect(document.activeElement).toBe(
    screen.getByRole("button", { name: "문서에서 보기" }),
  );
  expect(asked("wiki_search")).toHaveLength(1);

  // A document of the earlier wiki is not shown for another one.
  await press("문서에서 보기");
  state = {
    ...state,
    settings: { ...state.settings, wiki_address: "https://other.test" },
  };
  await settle(() => {
    changed();
  });
  expect(screen.queryByText("넷째 줄")).toBeNull();
});
