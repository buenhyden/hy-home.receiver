// @vitest-environment jsdom
import { clearMocks, mockIPC } from "@tauri-apps/api/mocks";
import { act, cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test } from "vitest";
import { App } from "../src/App";
import type { AppState } from "../src/lib/app";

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
  settings: { receiver: true, queue: true, signals: false },
  settings_error: null,
  problems: [],
  running: false,
  next_seconds: 600,
  last: { ended_ms: 0, counts: COUNTS, failed: null, log_failed: false },
};

let calls: string[];
let changed: (() => void) | undefined;

/** Answers like the app. `answers` gives the state of each read, the last one again and again. */
function app(
  answers: (AppState | Promise<AppState>)[],
  refusal?: string,
  listening: number | Promise<number> = 1,
) {
  mockIPC((command, payload) => {
    calls.push(command);
    if (command === "plugin:event|listen") {
      const { handler } = payload as { handler: number };
      changed = () => {
        const { runCallback } = Reflect.get(window, "__TAURI_INTERNALS__") as {
          runCallback: (id: number, event: unknown) => void;
        };
        runCallback(handler, { event: "state-changed", id: 1, payload: null });
      };
      return listening;
    }
    if (command === "read_state")
      return answers.length > 1 ? answers.shift() : answers[0];
    // The app answers with a code, not with an error object.
    // oxlint-disable-next-line typescript/only-throw-error
    if (command === "receive_now" && refusal) throw refusal;
    return undefined;
  });
}

/** Does something and lets every answer arrive. */
const settle = (action?: () => void) =>
  act(async () => {
    action?.();
    await new Promise((resolve) => setTimeout(resolve));
  });

const show = async () => {
  render(<App />);
  await settle();
};

beforeEach(() => {
  calls = [];
  changed = undefined;
  // The mock of Tauri leaves out what removes a listener.
  Reflect.set(window, "__TAURI_EVENT_PLUGIN_INTERNALS__", {
    unregisterListener: () => undefined,
  });
});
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
  expect(calls).toEqual(["plugin:event|listen"]);
  await settle(() => {
    ready(1);
  });
  expect(calls).toEqual(["plugin:event|listen", "read_state"]);
});

test("the screen listens before it reads, and reads again after a notice and on focus", async () => {
  app([READY, { ...READY, running: true }, READY]);
  await show();
  expect(calls).toEqual(["plugin:event|listen", "read_state"]);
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
  const settings = { receiver: false, queue: false, signals: false };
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
  expect(calls.slice(2)).toEqual(["receive_now", "read_state"]);
  expect(screen.getByRole("alert").textContent).toContain("이미 받는 중입니다");
  await settle(() => changed?.());
  expect(screen.queryByRole("alert")).toBeNull();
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
  mockIPC(() => {
    throw new Error("gone");
  });
  await show();
  expect(screen.getByRole("alert").textContent).toContain("읽지 못했습니다");
});
