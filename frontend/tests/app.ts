/** The app as the screens see it: answers of the commands and the notice of a change. */
import { mockIPC } from "@tauri-apps/api/mocks";
import { act } from "@testing-library/react";
import type { AppState } from "../src/lib/app";

export const READY: AppState = {
  settings: {
    receiver: true,
    queue: true,
    signals: false,
    gateway: "https://gateway.test",
    ca_file: "",
    timeout_seconds: 30,
    vault: "C:\\vault",
    staging: "C:\\staging",
    state: "C:\\state",
    bundles: [{ folder: "one", research_id: "r-1", title: "One" }],
    signal_address: "",
    signal_service: "",
    backup_file: "",
    wiki: false,
    wiki_address: "",
    wiki_ca_file: "",
    wiki_project: "",
  },
  settings_error: null,
  tokens: {
    read: "set",
    ack: "missing",
    signal: "missing",
    wiki: "missing",
    wiki_send: "missing",
  },
  problems: [],
  wiki_problems: [],
  running: false,
  next_seconds: 600,
  last: null,
  autostart: false,
};

type Answer = (payload: Record<string, unknown>) => unknown;

/** What the window asked, in order. */
export const calls: { command: string; payload: unknown }[] = [];

/** Answers like the app. An answer that throws a text refuses with that code. */
export function mockApp(answers: Record<string, Answer>) {
  let handler = 0;
  calls.length = 0;
  // The mock of Tauri leaves out what removes a listener.
  Reflect.set(window, "__TAURI_EVENT_PLUGIN_INTERNALS__", {
    unregisterListener: () => undefined,
  });
  mockIPC((command, payload) => {
    const given = (payload ?? {}) as Record<string, unknown>;
    if (command === "plugin:event|listen") handler = given.handler as number;
    calls.push({ command, payload: structuredClone({ ...given, handler: 0 }) });
    const answer = answers[command];
    return answer ? answer(given) : 1;
  });
  return () => {
    const { runCallback } = Reflect.get(window, "__TAURI_INTERNALS__") as {
      runCallback: (id: number, event: unknown) => void;
    };
    runCallback(handler, { event: "state-changed", id: 1, payload: null });
  };
}

/** Does something and lets every answer arrive. */
export const settle = (action?: () => void) =>
  act(async () => {
    action?.();
    await new Promise((resolve) => setTimeout(resolve));
  });
