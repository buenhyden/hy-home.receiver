/** The commands of the app that the screens use. An error is a code, and no answer holds a token. */
import { invoke } from "@tauri-apps/api/core";
import { listen, type UnlistenFn } from "@tauri-apps/api/event";

export interface Counts {
  placed: number;
  added: number;
  updated: number;
  same: number;
  absent: number;
  acked: number;
  replaced: number;
  /** Why reports stay in the queue, and how many. */
  codes: Record<string, number>;
}

export interface AppState {
  settings: { receiver: boolean; queue: boolean; signals: boolean };
  settings_error: string | null;
  problems: { setting: string; code: string }[];
  running: boolean;
  next_seconds: number | null;
  last: {
    ended_ms: number;
    counts: Counts;
    failed: string | null;
    log_failed: boolean;
  } | null;
}

export const readState = (): Promise<AppState> => invoke("read_state");

export const receiveNow = (): Promise<void> => invoke("receive_now");

/** The notice carries nothing. The state is read again after it. */
export const onChange = (changed: () => void): Promise<UnlistenFn> =>
  listen("state-changed", changed);

/** Tauri itself answers with a sentence, which is no code. */
export const codeOf = (error: unknown): string =>
  typeof error === "string" && /^[A-Z_]+$/.test(error) ? error : "UNEXPECTED";
