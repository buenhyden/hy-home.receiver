// @vitest-environment jsdom
import { clearMocks } from "@tauri-apps/api/mocks";
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { App } from "../src/App";
import type { AppState } from "../src/lib/app";
import { calls, mockApp, READY as SET, settle } from "./app";

const COUNTS = {
  placed: 11,
  added: 12,
  updated: 13,
  same: 14,
  absent: 15,
  acked: 16,
  replaced: 17,
  codes: {},
};
const READY: AppState = {
  ...SET,
  last: { ended_ms: 0, counts: COUNTS, failed: null, log_failed: false },
};

let changed: (() => void) | undefined;
const commands = () => calls.map(({ command }) => command);

/** `answers` gives the state of each read, the last one again and again. */
function app(
  answers: (AppState | Promise<AppState>)[],
  refusal?: string,
  listening: number | Promise<number> = 1,
) {
  changed = mockApp({
    "plugin:event|listen": () => listening,
    read_state: () => (answers.length > 1 ? answers.shift() : answers[0]),
    receive_now: () => {
      // The app answers with a code, not with an error object.
      // oxlint-disable-next-line typescript/only-throw-error
      if (refusal) throw refusal;
      return null;
    },
  });
}

const show = async () => {
  render(<App />);
  await settle();
};

afterEach(async () => {
  cleanup();
  await settle();
  clearMocks();
});

test("the counts of the last run are shown", async () => {
  app([READY]);
  const before = Date.now();
  await show();
  const table = within(screen.getByRole("table", { name: /결과와 건수/ }));
  for (const [name, count] of [
    ["새로 만든 노트", "11"],
    ["반복 보고서를 더한 노트", "12"],
    ["새 내용으로 고친 노트", "13"],
    ["이미 같은 내용인 노트", "14"],
    ["사람이 지워 다시 만들지 않은 노트", "15"],
    ["서버에 수신을 확인한 보고서", "16"],
    ["새 버전이 나와 다음에 받을 보고서", "17"],
  ] as const)
    expect(table.getByRole("row", { name: `${name} ${count}` })).toBeTruthy();
  const shown = screen.getByRole("status").textContent;
  expect(shown).toContain("켜짐");
  // Ten minutes from now, or a minute later when the clock moved on during the test.
  const minutes = [before, Date.now()].map((time) =>
    new Intl.DateTimeFormat("ko-KR", {
      hour: "numeric",
      minute: "2-digit",
    }).format(time + 600_000),
  );
  expect(minutes.some((minute) => shown.includes(minute))).toBe(true);
});

test("the state is not read before the app can send its notice", async () => {
  let ready: (id: number) => void = () => undefined;
  app([READY], undefined, new Promise<number>((resolve) => (ready = resolve)));
  await show();
  expect(commands()).toEqual(["plugin:event|listen"]);
  await settle(() => {
    ready(1);
  });
  expect(commands()).toEqual(["plugin:event|listen", "read_state"]);
});

test("the screen listens before it reads, and reads again after a notice and on focus", async () => {
  app([READY, { ...READY, running: true }, READY]);
  await show();
  expect(commands()).toEqual(["plugin:event|listen", "read_state"]);
  await settle(() => changed?.());
  expect(screen.getByRole("status").textContent).toBe("받는 중");
  await settle(() => window.dispatchEvent(new Event("focus")));
  expect(screen.getByRole("status").textContent).toContain("켜짐");
});

test("a late answer does not replace a newer one", async () => {
  let late: (state: AppState) => void = () => undefined;
  const slow = new Promise<AppState>((resolve) => (late = resolve));
  app([slow, READY]);
  await show();
  await settle(() => changed?.());
  await settle(() => {
    late({ ...READY, running: true });
  });
  expect(screen.getByRole("status").textContent).toContain("켜짐");
});

test("a failed run says why, also for a code that nobody knows", async () => {
  const last = { ended_ms: 0, counts: COUNTS, log_failed: true };
  app([
    { ...READY, last: { ...last, failed: "AUTH" } },
    { ...READY, last: { ...last, failed: "NEW_CODE" } },
  ]);
  await show();
  expect(screen.getByText(/토큰을 거절했습니다/)).toBeTruthy();
  expect(screen.getByText("로그를 쓰지 못했습니다")).toBeTruthy();
  await settle(() => changed?.());
  expect(screen.getByText(/알려지지 않은 오류/)).toBeTruthy();
});

test("reports that stay on the server are told with the reason", async () => {
  const counts = { ...COUNTS, codes: { NOTE_EXISTS: 2 } };
  app([
    {
      ...READY,
      last: { ended_ms: 0, counts, failed: null, log_failed: false },
    },
  ]);
  await show();
  const row = screen.getByRole("row", { name: /NOTE_EXISTS/ });
  expect(row.textContent).toContain("이미 있습니다");
  expect(row.textContent).toContain("2");
});

test("missing settings are named, and nothing can be received", async () => {
  const problems = [{ setting: "read_token", code: "TOKEN_MISSING" }];
  // The schedule still has its next time until it looks at the settings again.
  app([{ ...READY, problems, last: null }]);
  await show();
  expect(screen.getByRole("status").textContent).toBe("설정 필요");
  const row = screen.getByRole("row", { name: /읽기 토큰/ });
  expect(row.textContent).toContain("토큰이 없습니다");
  expect(screen.queryByRole("button", { name: "지금 받기" })).toBeNull();
});

test("a receiver that is off says so and lists no faults", async () => {
  const settings = { ...READY.settings, receiver: false, queue: false };
  const problems = [{ setting: "gateway", code: "CONFIG_URL" }];
  app([{ ...READY, settings, problems, next_seconds: null, last: null }]);
  await show();
  expect(screen.getByRole("status").textContent).toBe("꺼짐");
  expect(screen.getByRole("heading", { level: 2 }).textContent).toBe(
    "수신이 꺼져 있습니다",
  );
  expect(screen.queryByRole("table")).toBeNull();
});

test("damaged settings are told", async () => {
  app([{ ...READY, settings_error: "SETTINGS_DAMAGED", last: null }]);
  await show();
  expect(screen.getByRole("alert").textContent).toContain(
    "형식이 잘못되었습니다",
  );
  expect(screen.queryByText("수신이 꺼져 있습니다")).toBeNull();
});

test("receiving now asks the app, and a refusal is explained until the state changes", async () => {
  app([READY, { ...READY, running: true }, READY], "ALREADY_RUNNING");
  await show();
  const button = screen.getByRole("button", { name: "지금 받기" });
  await settle(() => {
    button.click();
  });
  expect(commands().slice(2)).toEqual(["receive_now", "read_state"]);
  expect(screen.getByRole("alert").textContent).toContain("이미 받는 중입니다");
  await settle(() => changed?.());
  expect(screen.queryByRole("alert")).toBeNull();
});

test("a refusal of a run that ended meanwhile is not shown", async () => {
  app([READY], "ALREADY_RUNNING");
  await show();
  await settle(() => {
    screen.getByRole("button", { name: "지금 받기" }).click();
  });
  expect(screen.queryByRole("alert")).toBeNull();
});

test("a run goes on after the switch went off, and the screen says so", async () => {
  const settings = { ...READY.settings, receiver: false };
  app([{ ...READY, settings, running: true }]);
  await show();
  expect(screen.getByRole("status").textContent).toBe("받는 중");
  expect(screen.getByText(/끝까지 가고/)).toBeTruthy();
});

test("a run beside damaged settings does not say that someone switched it off", async () => {
  app([{ ...READY, settings_error: "SETTINGS_DAMAGED", running: true }]);
  await show();
  expect(screen.queryByText(/수신을 껐습니다/)).toBeNull();
});

test("a run that another receiver kept out does not say that it receives", async () => {
  const last = { ended_ms: 0, counts: COUNTS, log_failed: false };
  app([{ ...READY, last: { ...last, failed: "ALREADY_RUNNING" } }]);
  await show();
  const told = screen.getByRole("alert").textContent;
  expect(told).toContain("다른 수신기");
  expect(told).not.toContain("받는 중");
});

test("an app that does not answer is told", async () => {
  const gone = () => {
    throw new Error("gone");
  };
  mockApp({ "plugin:event|listen": gone, read_state: gone });
  await show();
  expect(screen.getByRole("alert").textContent).toContain("읽지 못했습니다");
});
