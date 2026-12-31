// @vitest-environment jsdom
import { clearMocks } from "@tauri-apps/api/mocks";
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "../src/App";
import {
  reasonOf,
  sendNotice,
  STATE,
  stopNotice,
} from "../src/features/wiki/sending";
import type { AppState, Settings } from "../src/lib/app";
import type { Library, Material } from "../src/lib/wiki";
import { calls, mockApp, READY, settle } from "./app";

const ID = "0190a1b2-0000-7000-8000-000000000001";
const item = (change: Partial<Material> = {}): Material => ({
  path: "a.pdf",
  size: 20_000,
  stored_at: "2026-12-31T00:00:00Z",
  state: "SEARCHABLE",
  reason: null,
  document: ID,
  ...change,
});
const LIST: Library = { items: [item()], more: false, stopped: null };
const WAITING = item({ path: "new.pdf", state: "WAITING", document: null });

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
const press = (name: string | RegExp) =>
  settle(() => {
    screen.getByRole("button", { name }).click();
  });
const type = (label: string, value: string) =>
  settle(() =>
    fireEvent.change(screen.getByLabelText(label), { target: { value } }),
  );
const start = async (
  tokens: Partial<AppState["tokens"]> = {},
  settings: Partial<Settings> = {},
) => {
  state = {
    ...READY,
    tokens: { ...READY.tokens, wiki: "set", wiki_send: "set", ...tokens },
    settings: {
      ...READY.settings,
      wiki: true,
      wiki_address: "https://wiki.test",
      wiki_project: "alpha",
      ...settings,
    },
  };
  render(<App />);
  await settle();
};
const open = async (...given: Parameters<typeof start>) => {
  await start(...given);
  await press("위키");
  await press("보내기");
};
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
const pass = (ms: number) => act(() => vi.advanceTimersByTimeAsync(ms));

beforeEach(() => {
  // Real time still passes, so that `settle` comes to its end.
  vi.useFakeTimers({ shouldAdvanceTime: true });
  replies = {
    wiki_projects: () => ["alpha"],
    wiki_library_projects: () => ["alpha", "beta"],
    wiki_library: () => LIST,
    wiki_send_file: () => ({ already: false }),
    wiki_send_link: () => ({ already: false }),
    wiki_document: () => ({
      document: ID,
      project: "alpha",
      source_kind: "document",
      repository: "library",
      path: "a.pdf",
      first_commit: "",
      observed_to: null,
      body: "합성 원문",
    }),
  };
  changed = mockApp({
    read_state: () => state,
    ...Object.fromEntries(
      Object.keys(replies).map((name) => [
        name,
        (payload: Record<string, unknown>) => replies[name]?.(payload),
      ]),
    ),
  });
});

afterEach(async () => {
  cleanup();
  await settle();
  clearMocks();
  vi.useRealTimers();
});

test("without its token there is no screen for sending, and nothing asks for it", async () => {
  await start({ wiki_send: "missing" });
  await press("위키");
  expect(screen.queryByRole("button", { name: "보내기" })).toBeNull();
  expect(screen.getByLabelText("질문이나 낱말")).toBeTruthy();
  expect(asked("wiki_library_projects")).toEqual([]);
  expect(asked("wiki_library")).toEqual([]);
});

test("with the token for sending alone its screen comes first and opens no document", async () => {
  await start({ wiki: "missing" });
  await press("위키");
  expect(screen.getByRole("heading", { name: "위키로 보내기" })).toBeTruthy();
  expect(screen.getByText("a.pdf")).toBeTruthy();
  expect(screen.queryByRole("button", { name: /문서 열기/ })).toBeNull();
});

test("a file goes to the project that was picked, and no path is told", async () => {
  await open();
  await type("보낼 프로젝트", "beta");
  await press("PDF 골라 보내기");
  expect(asked("wiki_send_file")).toEqual([{ project: "beta", handler: 0 }]);
  expect(screen.getByText("보냈습니다")).toBeTruthy();
  expect(screen.getByText(/찾을 수 있게 되기까지 조금 걸립니다/)).toBeTruthy();
});

test("an address goes as it was typed, and stays when it did not arrive", async () => {
  await open();
  const field = () => screen.getByLabelText<HTMLInputElement>("웹 주소").value;
  await type("웹 주소", " https://example.test/a ");
  replies.wiki_send_link = refuse("SEND_PAGE_EMPTY");
  await press("주소 보내기");
  expect(asked("wiki_send_link")).toEqual([
    { project: "alpha", address: "https://example.test/a", handler: 0 },
  ]);
  expect(screen.getByText("위키가 보관하지 않았습니다")).toBeTruthy();
  expect(field()).not.toBe("");
  replies.wiki_send_link = () => ({ already: true });
  await press("주소 보내기");
  expect(screen.getByText("이미 있는 자료입니다")).toBeTruthy();
  expect(field()).toBe("");
  // An address may hold a secret, so the window keeps it nowhere.
  expect(location.href).not.toContain("example");
  expect(localStorage).toHaveLength(0);
  expect(sessionStorage).toHaveLength(0);
});

test("a no changes nothing on the screen", async () => {
  await open();
  await type("웹 주소", "https://example.test/a");
  replies.wiki_send_link = refuse("CANCELLED");
  await press("주소 보내기");
  expect(
    screen.queryByText(/보내지 않았습니다|보관하지 않았습니다/),
  ).toBeNull();
  expect(screen.getByLabelText<HTMLInputElement>("웹 주소").value).not.toBe("");
});

test("one goes at a time", async () => {
  await open();
  const waiting = later();
  replies.wiki_send_file = waiting.reply;
  await type("웹 주소", "https://example.test/a");
  await press("PDF 골라 보내기");
  for (const name of ["PDF 골라 보내기", "주소 보내기"])
    expect(
      screen.getByRole<HTMLButtonElement>("button", { name }).disabled,
    ).toBe(true);
  // What came of it is told below the project that it went to.
  expect(
    screen.getByLabelText<HTMLSelectElement>("보낼 프로젝트").disabled,
  ).toBe(true);
  await waiting.give({ already: false });
  expect(
    screen.getByRole<HTMLButtonElement>("button", { name: "주소 보내기" })
      .disabled,
  ).toBe(false);
});

test("what may have arrived is not told as failed, is not sent again, and the list is read", async () => {
  await open();
  await pass(10_000);
  const before = asked("wiki_library").length;
  replies.wiki_send_file = refuse("SENT_UNKNOWN");
  await press("PDF 골라 보내기");
  expect(screen.getByText("보냈는지 알 수 없습니다")).toBeTruthy();
  expect(asked("wiki_send_file")).toHaveLength(1);
  expect(asked("wiki_library")).toHaveLength(before + 1);
});

test("only the projects that take material can be picked", async () => {
  await open({}, { wiki_project: "gone" });
  const options = within(screen.getByLabelText("보낼 프로젝트"))
    .getAllByRole("option")
    .map((one) => one.textContent);
  expect(options).toEqual(["고르세요", "alpha", "beta"]);
  const file = screen.getByRole<HTMLButtonElement>("button", {
    name: "PDF 골라 보내기",
  });
  expect(file.disabled).toBe(true);
  expect(asked("wiki_library")).toEqual([]);
});

test("no project and no list of projects are told apart, and both stop the sending", async () => {
  replies.wiki_library_projects = () => [];
  await open();
  const file = () =>
    screen.getByRole<HTMLButtonElement>("button", { name: "PDF 골라 보내기" })
      .disabled;
  expect(screen.getByText("보낼 수 있는 프로젝트가 없습니다")).toBeTruthy();
  expect(file()).toBe(true);
  replies.wiki_library_projects = refuse("OFFLINE");
  await press("상태");
  await press("위키");
  expect(screen.getByText("프로젝트 목록을 읽지 못했습니다")).toBeTruthy();
  expect(file()).toBe(true);
});

test("each state, reason and stop is told in words of its own", async () => {
  const reasons = [
    "NO_TEXT",
    "PAGES_WITHOUT_TEXT",
    "ENCRYPTED",
    "UNREADABLE",
    "TOO_COMPLEX",
    "MATERIAL_TOO_LARGE",
    "SENSITIVE_CONTENT",
    "UNKNOWN",
  ] as const;
  expect(new Set(reasons.map(reasonOf)).size).toBe(reasons.length);
  expect(new Set(Object.values(STATE).map(({ text }) => text)).size).toBe(4);
  const stops = [
    "FOLDER_SHRANK",
    "FOLDER_WAS_MISSING",
    "SOURCE_TOO_LARGE",
    "UNKNOWN",
  ] as const;
  const said = stops.map((stop) => stopNotice(stop).description);
  expect(new Set(said).size).toBe(stops.length);
  replies.wiki_library = () => ({
    items: [
      WAITING,
      item({ path: "b\u200B.pdf" }),
      item({
        path: "scan.pdf",
        state: "REFUSED",
        reason: "NO_TEXT",
        document: null,
      }),
    ],
    more: true,
    stopped: "FOLDER_SHRANK",
  });
  await open();
  expect(screen.getByText("기다리는 중")).toBeTruthy();
  expect(screen.getByText("찾을 수 있음")).toBeTruthy();
  expect(screen.getByText("거절됨")).toBeTruthy();
  expect(screen.getByText(reasonOf("NO_TEXT"))).toBeTruthy();
  expect(screen.getByText("b[U+200B].pdf")).toBeTruthy();
  expect(screen.getByText(/최근 것만/)).toBeTruthy();
  expect(screen.getByText("수집이 멈춰 있습니다")).toBeTruthy();
  expect(screen.getAllByRole("button", { name: /문서 열기/ })).toHaveLength(1);
});

test("a document opens in the place of the list, and the way back leads there", async () => {
  await open();
  await press("a.pdf 문서 열기");
  expect(asked("wiki_document")).toMatchObject([{ document: ID }]);
  await press("보낸 자료로");
  expect(document.activeElement).toBe(
    screen.getByRole("button", { name: "a.pdf 문서 열기" }),
  );
});

test("the list is read again while something waits, and that ends after ten minutes", async () => {
  replies.wiki_library = () => ({ ...LIST, items: [WAITING] });
  await open();
  const times = () => asked("wiki_library").length;
  expect(times()).toBe(1);
  await pass(14_000);
  expect(times()).toBe(1);
  await pass(2_000);
  expect(times()).toBe(2);
  await pass(10 * 60_000);
  const last = times();
  expect(last).toBeLessThan(43);
  expect(last).toBeGreaterThan(38);
  await pass(60_000);
  expect(times()).toBe(last);
  expect(screen.getByText(/저절로 읽기를 멈췄습니다/)).toBeTruthy();
  await press("목록 새로 읽기");
  expect(times()).toBe(last + 1);
});

test("nothing is read again when nothing waits or the screen is not seen", async () => {
  await open();
  await pass(60_000);
  expect(asked("wiki_library")).toHaveLength(1);
  replies.wiki_library = () => ({ ...LIST, items: [WAITING] });
  await press("목록 새로 읽기");
  await press("상태");
  await pass(60_000);
  expect(asked("wiki_library")).toHaveLength(2);
});

test("a window in the tray reads nothing until it is seen again", async () => {
  replies.wiki_library = () => ({ ...LIST, items: [WAITING] });
  await open();
  const seen = vi.spyOn(document, "visibilityState", "get");
  seen.mockReturnValue("hidden");
  await settle(() => fireEvent(document, new Event("visibilitychange")));
  await pass(60_000);
  expect(asked("wiki_library")).toHaveLength(1);
  seen.mockRestore();
  await settle(() => fireEvent(document, new Event("visibilitychange")));
  expect(asked("wiki_library")).toHaveLength(2);
});

test("a refused reading does not end the reading of what still waits", async () => {
  replies.wiki_library = () => ({ ...LIST, items: [WAITING] });
  await open();
  await press("상태");
  await pass(20_000);
  replies.wiki_library = refuse("OFFLINE");
  await press("위키");
  expect(asked("wiki_library")).toHaveLength(2);
  replies.wiki_library = () => LIST;
  await pass(16_000);
  expect(asked("wiki_library")).toHaveLength(3);
  expect(screen.queryByText("목록을 새로 읽지 못했습니다")).toBeNull();
});

test("a clock that is set back stops no reading", async () => {
  await open();
  vi.setSystemTime(Date.now() - 3_600_000);
  await pass(10_000);
  await press("목록 새로 읽기");
  expect(asked("wiki_library")).toHaveLength(2);
});

test("what came of a sending is told, also when the wiki was changed meanwhile", async () => {
  const waiting = later();
  replies.wiki_send_file = waiting.reply;
  await open();
  await press("PDF 골라 보내기");
  state = {
    ...state,
    settings: { ...state.settings, wiki_address: "https://other.test" },
  };
  await settle(changed);
  await waiting.give({ already: false });
  expect(screen.getByText("보냈습니다")).toBeTruthy();
  expect(screen.getByText(/주소를 바꾸기 전에/)).toBeTruthy();
});

test("the button that was pressed has the focus again after the sending", async () => {
  const waiting = later();
  replies.wiki_send_file = waiting.reply;
  await open();
  const button = screen.getByRole("button", { name: "PDF 골라 보내기" });
  button.focus();
  await press("PDF 골라 보내기");
  // A browser takes the focus from a button that is disabled.
  button.blur();
  await waiting.give({ already: false });
  expect(document.activeElement).toBe(button);
});

test("after an address was sent the empty field has the focus", async () => {
  await open();
  await type("웹 주소", "https://example.test/a");
  const button = screen.getByRole("button", { name: "주소 보내기" });
  button.focus();
  const waiting = later();
  replies.wiki_send_link = waiting.reply;
  await press("주소 보내기");
  button.blur();
  await waiting.give({ already: false });
  expect(document.activeElement).toBe(screen.getByLabelText("웹 주소"));
});

test("a project is not read twice within ten seconds, however it is asked for", async () => {
  await open();
  await press("목록 새로 읽기");
  await press("목록 새로 읽기");
  await press("찾기 화면");
  await press("보내기");
  await press("PDF 골라 보내기");
  await pass(8_000);
  expect(asked("wiki_library")).toHaveLength(1);
  await pass(3_000);
  expect(asked("wiki_library")).toHaveLength(2);
});

test("a late list of another project is not shown", async () => {
  const slow = later();
  replies.wiki_library = ({ project }) =>
    project === "alpha" ? slow.reply() : { ...LIST, items: [] };
  await open();
  await type("보낼 프로젝트", "beta");
  await slow.give(LIST);
  expect(screen.queryByText("a.pdf")).toBeNull();
  expect(screen.getByText("보낸 자료가 없습니다")).toBeTruthy();
});

test("a list that cannot be read leaves the last one and says that it is old", async () => {
  await open();
  await pass(10_000);
  replies.wiki_library = refuse("OFFLINE");
  await press("목록 새로 읽기");
  expect(screen.getByText("a.pdf")).toBeTruthy();
  expect(screen.getByText("목록을 새로 읽지 못했습니다")).toBeTruthy();
  expect(screen.getByText(/앞서 읽은 것/)).toBeTruthy();
});

test("what another wiki said is not shown", async () => {
  await open();
  const waiting = later();
  replies.wiki_library = waiting.reply;
  state = {
    ...state,
    settings: { ...state.settings, wiki_address: "https://other.test" },
  };
  await settle(changed);
  expect(screen.queryByText("a.pdf")).toBeNull();
});

test("every code of a sending has words of its own, and an unknown one is not shown as said", () => {
  const codes = [
    "SENT_UNKNOWN",
    "SENDING",
    "FILE_NAME",
    "FILE_TOO_LARGE",
    "FILE_NOT_A_PDF",
    "FILE_UNREADABLE",
    "CONFIG_PATH",
    "LINK_REFUSED",
    "DENIED",
    "INVALID",
    "ASKING",
    "SEND_DENIED",
    "SEND_NO_FOLDER",
    "SEND_LIBRARY_FULL",
    "SEND_INTAKE_OFF",
    "SEND_BUSY",
    "SEND_NOT_A_PDF",
    "SEND_TOO_LARGE",
    "SEND_TOO_SLOW",
    "SEND_NAME_NOT_ALLOWED",
    "SEND_LINK_NOT_ALLOWED",
    "SEND_LINK_IS_PDF",
    "SEND_PAGE_NEEDS_LOGIN",
    "SEND_PAGE_BLOCKED",
    "SEND_PAGE_EMPTY",
    "SEND_PAGE_UNREADABLE",
    "SEND_PAGE_NOT_FOUND",
    "SEND_PAGE_BUSY",
    "SEND_READER_UNAVAILABLE",
  ];
  const said = codes.map((code) => sendNotice(code).description);
  expect(new Set(said).size).toBe(codes.length);
  for (const text of said) expect(text).not.toContain("알려지지 않은");
  for (const code of codes.filter((one) => one.startsWith("SEND_")))
    expect(sendNotice(code).title).toBe("위키가 보관하지 않았습니다");
  for (const code of ["SENT_UNKNOWN", "UNEXPECTED"])
    expect(sendNotice(code).title).toBe("보냈는지 알 수 없습니다");
  expect(sendNotice("SENT_UNKNOWN").tone).toBe("warning");
  expect(sendNotice("SEND_LINK_IS_PDF").description).toContain("파일로");
  expect(sendNotice("SEND_BUSY").description).toContain("잠시 뒤에");
});
