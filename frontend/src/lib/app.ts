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

export interface Bundle {
  folder: string;
  research_id: string;
  title: string;
}

export interface Settings {
  receiver: boolean;
  queue: boolean;
  signals: boolean;
  gateway: string;
  ca_file: string;
  timeout_seconds: number;
  vault: string;
  staging: string;
  state: string;
  bundles: Bundle[];
  signal_address: string;
  signal_service: string;
  backup_file: string;
  wiki: boolean;
  wiki_address: string;
  wiki_ca_file: string;
  /** Where a search starts. Empty is the whole wiki. */
  wiki_project: string;
}

export type TokenKind = "read" | "ack" | "signal" | "wiki" | "wiki_send";

export interface AppState {
  settings: Settings;
  settings_error: string | null;
  /** `set`, `missing`, or why the store did not answer. */
  tokens: Record<TokenKind, string>;
  problems: { setting: string; code: string }[];
  /** Apart from the others, because they do not stop the receiver. */
  wiki_problems: { setting: string; code: string }[];
  running: boolean;
  next_seconds: number | null;
  last: {
    ended_ms: number;
    counts: Counts;
    failed: string | null;
    log_failed: boolean;
  } | null;
  /** Whether the app starts at sign-in. `null` when it cannot be known or changed. */
  autostart: boolean | null;
}

export const readState = (): Promise<AppState> => invoke("read_state");

export const receiveNow = (): Promise<void> => invoke("receive_now");

/** `confirmed` is the yes of a person to leave a folder that has records. */
export const saveSettings = (
  settings: Settings,
  confirmed: boolean,
): Promise<void> => invoke("save_settings", { settings, confirmed });

export const saveToken = (kind: TokenKind, token: string): Promise<void> =>
  invoke("save_token", { kind, token });

export const deleteToken = (kind: TokenKind): Promise<void> =>
  invoke("delete_token", { kind });

export const setAutostart = (on: boolean): Promise<void> =>
  invoke("set_autostart", { on });

/** `null` when the person chose nothing. */
export const pickPath = (folder: boolean): Promise<string | null> =>
  invoke("pick_path", { folder });

/** Returns `settings` with the values of an earlier file. It saves nothing. */
export const importSettings = (
  settings: Settings,
): Promise<{ settings: Settings; study_notes: boolean } | null> =>
  invoke("import_settings", { settings });

/** The notice carries nothing. The state is read again after it. */
export const onChange = (changed: () => void): Promise<UnlistenFn> =>
  listen("state-changed", changed);

/** Tauri itself answers with a sentence, which is no code. */
export const codeOf = (error: unknown): string =>
  typeof error === "string" && /^[A-Z_]+$/.test(error) ? error : "UNEXPECTED";
