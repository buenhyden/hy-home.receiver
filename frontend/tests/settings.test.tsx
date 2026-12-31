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
import { calls, mockApp, READY, settle } from "./app";

let state: AppState;
let changed: () => void;
let refuse: Record<string, string>;
let answers: Record<string, unknown>;
/** Answers of the reads to come. Without one the app gives `state` at once. */
let reads: Promise<AppState>[];

const asked = (command: string) =>
  calls.filter((call) => call.command === command).map((call) => call.payload);
const field = (name: string) => screen.getByLabelText<HTMLInputElement>(name);
const type = (name: string, value: string) =>
  settle(() => fireEvent.change(field(name), { target: { value } }));
const press = (name: string) =>
  settle(() => {
    screen.getByRole("button", { name }).click();
  });
const answer = (name: string) =>
  settle(() => {
    within(screen.getByRole("alertdialog"))
      .getByRole("button", { name })
      .click();
  });

beforeEach(async () => {
  // jsdom has no modal dialogs.
  HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  HTMLDialogElement.prototype.close = function () {
    this.open = false;
    this.dispatchEvent(new Event("close"));
  };
  state = READY;
  refuse = {};
  answers = {};
  reads = [];
  const command = (name: string) => () => {
    const code = refuse[name];
    // The app answers with a code, not with an error object.
    // oxlint-disable-next-line typescript/only-throw-error
    if (code !== undefined) throw code;
    return answers[name] ?? null;
  };
  changed = mockApp({
    read_state: () => reads.shift() ?? state,
    save_settings: (payload) => {
      if (refuse.save_settings === "CONFIRM_RECORDS" && payload.confirmed)
        refuse = {};
      const answer = command("save_settings")();
      state = { ...state, settings: payload.settings as Settings };
      return answer;
    },
    save_token: command("save_token"),
    delete_token: command("delete_token"),
    set_autostart: command("set_autostart"),
    pick_path: command("pick_path"),
    import_settings: command("import_settings"),
  });
  render(<App />);
  await settle();
  await press("설정");
});

afterEach(async () => {
  cleanup();
  await settle();
  clearMocks();
});

test("changed values are saved together, and nothing is saved before", async () => {
  await type("Gateway 주소", "https://other.test");
  await type("제한 시간(초)", "45");
  await settle(() => {
    screen.getByRole("switch", { name: "신호 보내기" }).click();
  });
  expect(screen.getByText(/^켜짐\. 수신이 끝날/)).toBeTruthy();
  expect(asked("save_settings")).toEqual([]);
  expect(screen.getByText("저장하지 않은 변경이 있습니다.")).toBeTruthy();
  await press("저장");
  expect(asked("save_settings")).toMatchObject([
    {
      confirmed: false,
      settings: {
        ...READY.settings,
        gateway: "https://other.test",
        timeout_seconds: 45,
        signals: true,
      },
    },
  ]);
  expect(screen.getByText("저장했습니다.")).toBeTruthy();
});

test("a notice does not replace what a person is typing, on either screen", async () => {
  await type("Vault 폴더", "D:\\new");
  await settle(() => {
    changed();
  });
  expect(field("Vault 폴더").value).toBe("D:\\new");
  await press("상태");
  await press("설정");
  expect(field("Vault 폴더").value).toBe("D:\\new");
  await press("변경 취소");
  expect(field("Vault 폴더").value).toBe("C:\\vault");
  expect(document.activeElement).toBe(
    screen.getByRole("button", { name: "저장" }),
  );
});

test("a save whose first read answers late never shows the old values again", async () => {
  const problems = [{ setting: "vault", code: "VAULT_MISSING" }];
  state = { ...READY, problems };
  await settle(() => {
    changed();
  });
  await type("Vault 폴더", "D:\\new");
  let late: (state: AppState) => void = () => undefined;
  let newer: (state: AppState) => void = () => undefined;
  reads = [
    new Promise((resolve) => (late = resolve)),
    new Promise((resolve) => (newer = resolve)),
  ];
  // The app saves, and tells of the change while the window still waits for its own read.
  await press("저장");
  await settle(() => {
    changed();
  });
  await settle(() => {
    late({ ...READY, problems });
  });
  expect(field("Vault 폴더").value).toBe("D:\\new");
  expect(screen.queryByText("저장했습니다.")).toBeNull();
  expect(screen.queryByRole("group", { name: /확인할 설정/ })).toBeNull();
  await settle(() => {
    newer({ ...READY, settings: { ...READY.settings, vault: "D:\\new" } });
  });
  expect(field("Vault 폴더").value).toBe("D:\\new");
  expect(screen.getByText("저장했습니다.")).toBeTruthy();
});

test("what is typed or pressed during a save is neither lost nor saved twice", async () => {
  await type("Vault 폴더", "D:\\new");
  let done: (value: null) => void = () => undefined;
  answers = { save_settings: new Promise((resolve) => (done = resolve)) };
  await press("저장");
  await press("저장");
  expect(asked("save_settings")).toHaveLength(1);
  await type("임시 폴더", "D:\\typed");
  await settle(() => {
    done(null);
  });
  expect(field("임시 폴더").value).toBe("D:\\typed");
  expect(screen.getByText("저장하지 않은 변경이 있습니다.")).toBeTruthy();
});

test("an edit keeps every other setting that the app has by then", async () => {
  await type("Vault 폴더", "D:\\new");
  state = {
    ...READY,
    settings: { ...READY.settings, gateway: "https://by-now.test" },
  };
  await settle(() => {
    changed();
  });
  await press("저장");
  expect(asked("save_settings")).toMatchObject([
    { settings: { vault: "D:\\new", gateway: "https://by-now.test" } },
  ]);
});

test("each wrong setting has its reason until a person changes it", async () => {
  state = {
    ...READY,
    problems: [
      { setting: "vault", code: "VAULT_MISSING" },
      { setting: "bundles", code: "CONFIG_INVALID" },
      { setting: "ack_token", code: "TOKEN_MISSING" },
    ],
  };
  await settle(() => {
    changed();
  });
  expect(field("Vault 폴더").getAttribute("aria-invalid")).toBe("true");
  expect(field("수신 확인 토큰").getAttribute("aria-invalid")).toBe("true");
  expect(field("Gateway 주소").getAttribute("aria-invalid")).not.toBe("true");
  expect(
    within(screen.getByRole("region", { name: "묶음" })).getByText(
      /비어 있거나/,
    ),
  ).toBeTruthy();
  // The list of what is wrong comes, with the focus, only after a save.
  expect(screen.queryByRole("group", { name: /확인할 설정/ })).toBeNull();
  await type("Vault 폴더", "D:\\new");
  expect(field("Vault 폴더").getAttribute("aria-invalid")).not.toBe("true");
  // A new read of the same bundles does not make them right.
  state = structuredClone(state);
  await settle(() => {
    changed();
  });
  expect(
    screen
      .getByRole("heading", { name: "묶음" })
      .getAttribute("aria-describedby"),
  ).toBe("bundles-error");
  await press("저장");
  const wrong = screen.getByRole("group", { name: /확인할 설정/ });
  expect(document.activeElement).toBe(wrong);
  within(wrong)
    .getByRole("link", { name: /^Vault 폴더/ })
    .click();
  expect(document.activeElement).toBe(field("Vault 폴더"));
});

test("leaving a folder with records is asked first", async () => {
  refuse = { save_settings: "CONFIRM_RECORDS" };
  await type("기록 폴더", "D:\\state");
  await press("저장");
  await answer("취소");
  expect(asked("save_settings")).toHaveLength(1);
  expect(field("기록 폴더").value).toBe("D:\\state");
  await press("저장");
  await answer("바꾸고 저장");
  expect(asked("save_settings").at(-1)).toMatchObject({
    confirmed: true,
    settings: { state: "D:\\state" },
  });
  expect(screen.getByText("저장했습니다.")).toBeTruthy();
});

test("a refused save keeps what was typed and says why", async () => {
  refuse = { save_settings: "ADDRESS_REFUSED" };
  await type("Gateway 주소", "https://other.test");
  await press("저장");
  expect(screen.getByRole("alert").textContent).toContain(
    "저장하지 않았습니다",
  );
  expect(field("Gateway 주소").value).toBe("https://other.test");
  expect(screen.queryByText("저장했습니다.")).toBeNull();
});

test("a token goes to the app once and leaves the window", async () => {
  await type("읽기 토큰", "marked-token");
  expect(field("읽기 토큰").type).toBe("password");
  await press("읽기 토큰 바꾸기");
  expect(asked("save_token")).toMatchObject([
    { kind: "read", token: "marked-token" },
  ]);
  expect(field("읽기 토큰").value).toBe("");
  expect(document.body.innerHTML).not.toContain("marked-token");
  expect(asked("save_settings")).toEqual([]);
});

test("a typed token is gone after a look at the other screen", async () => {
  await type("읽기 토큰", "marked-token");
  await press("상태");
  await press("설정");
  expect(field("읽기 토큰").value).toBe("");
});

test("a token that could not be stored is told", async () => {
  refuse = { save_token: "TOKEN_STORE" };
  await type("수신 확인 토큰", "marked-token");
  await press("수신 확인 토큰 넣기");
  expect(screen.getByRole("alert").textContent).toContain("자격 증명 저장소");
});

test("a token is deleted only after a yes", async () => {
  expect(
    screen.queryByRole("button", { name: "수신 확인 토큰 지우기" }),
  ).toBeNull();
  await press("읽기 토큰 지우기");
  await answer("취소");
  expect(asked("delete_token")).toEqual([]);
  await press("읽기 토큰 지우기");
  await answer("지우기");
  expect(asked("delete_token")).toMatchObject([{ kind: "read" }]);
  expect(document.activeElement).toBe(field("읽기 토큰"));
});

test("bundles are added and removed, and the focus follows", async () => {
  await press("묶음 더하기");
  expect(document.activeElement).toBe(field("묶음 2 폴더 이름"));
  await type("묶음 2 폴더 이름", "two");
  await type("묶음 2 research_id", "r-2");
  await type("묶음 2 제목", "Two");
  await press("묶음 1 지우기");
  await answer("지우기");
  expect(document.activeElement).toBe(
    screen.getByRole("heading", { name: "묶음" }),
  );
  await press("저장");
  expect(asked("save_settings")).toMatchObject([
    {
      settings: {
        bundles: [{ folder: "two", research_id: "r-2", title: "Two" }],
      },
    },
  ]);
});

test("a picked folder fills its field, and picking nothing changes nothing", async () => {
  await press("임시 폴더 고르기");
  expect(field("임시 폴더").value).toBe("C:\\staging");
  answers = { pick_path: "D:\\picked" };
  await press("임시 폴더 고르기");
  await press("CA 파일 고르기");
  expect(field("임시 폴더").value).toBe("D:\\picked");
  expect(field("CA 파일").value).toBe("D:\\picked");
  expect(asked("pick_path")).toMatchObject([
    { folder: true },
    { folder: true },
    { folder: false },
  ]);
});

test("an earlier file fills the screen, warns of study notes and saves nothing", async () => {
  await type("신호의 서비스 이름", "typed");
  const settings = { ...READY.settings, gateway: "https://earlier.test" };
  answers = { import_settings: { settings, study_notes: true } };
  await press("이전 설정 가져오기");
  expect(asked("import_settings")).toMatchObject([
    { settings: { signal_service: "typed" } },
  ]);
  expect(field("Gateway 주소").value).toBe("https://earlier.test");
  expect(screen.getByRole("alert").textContent).toContain("학습 노트");
  expect(asked("save_settings")).toEqual([]);

  refuse = { import_settings: "IMPORT_INVALID" };
  await press("이전 설정 가져오기");
  expect(field("Gateway 주소").value).toBe("https://earlier.test");
  expect(screen.getByRole("alert").textContent).toContain("이전 설정 파일");
});

test("an earlier file with the same bundles does not hide why they are wrong", async () => {
  state = {
    ...READY,
    problems: [{ setting: "bundles", code: "CONFIG_INVALID" }],
  };
  await settle(() => {
    changed();
  });
  const settings = structuredClone(READY.settings);
  answers = { import_settings: { settings, study_notes: false } };
  await press("이전 설정 가져오기");
  expect(document.getElementById("bundles-error")).toBeTruthy();
});

test("nothing is built on defaults while the file cannot be read", async () => {
  state = { ...READY, settings_error: "SETTINGS_FILE" };
  await settle(() => {
    changed();
  });
  for (const name of ["묶음 더하기", "이전 설정 가져오기"])
    expect(screen.getByRole("button", { name }).hasAttribute("disabled")).toBe(
      true,
    );
});

test("damaged settings are told, and can be saved anew", async () => {
  state = { ...READY, settings_error: "SETTINGS_DAMAGED" };
  await settle(() => {
    changed();
  });
  expect(screen.getByRole("alert").textContent).toContain("다른 이름");
  await press("저장");
  expect(asked("save_settings")).toHaveLength(1);
});

test("the start at sign-in changes at once, or says that it cannot", async () => {
  const start = () => screen.getByRole("switch", { name: "로그인할 때 시작" });
  await settle(() => {
    start().click();
  });
  expect(asked("set_autostart")).toMatchObject([{ on: true }]);
  refuse = { set_autostart: "AUTOSTART" };
  await settle(() => {
    start().click();
  });
  expect(screen.getByRole("alert").textContent).toContain("Windows");
  state = { ...READY, autostart: null };
  await settle(() => {
    changed();
  });
  expect(start().hasAttribute("disabled")).toBe(true);
});
