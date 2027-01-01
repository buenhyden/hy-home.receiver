import {
  ActionButton,
  FeedbackBanner,
  WorkspaceShell,
} from "@buenhyden/design-system";
import { useCallback, useEffect, useRef, useState } from "react";
import { SettingsScreen } from "./features/settings";
import { StatusScreen } from "./features/status";
import { WikiScreen } from "./features/wiki";
import { type AppState, onChange, readState, type Settings } from "./lib/app";

export interface Read {
  state: AppState;
  /** When it was read. The time to the next run counts from here. */
  at: number;
  /** Why the app refused what was asked just before this read. */
  refused: string | null;
}

/** `null` until the first answer, `"failed"` when the app does not answer. */
function useAppState() {
  const [read, setRead] = useState<Read | "failed" | null>(null);
  const newest = useRef<Promise<void>>(undefined);
  const refresh = useCallback(async (refused: string | null = null) => {
    const reading: Promise<void> = readState()
      .then(
        (state) => ({ state, at: Date.now(), refused }),
        () => "failed" as const,
      )
      .then((answer) => {
        // An older answer must not replace a newer one.
        if (newest.current === reading) setRead(answer);
      });
    newest.current = reading;
    // Who asked goes on only when the newest state is there, not when its own answer was late.
    let seen;
    do {
      seen = newest.current;
      await seen;
    } while (seen !== newest.current);
  }, []);

  useEffect(() => {
    const changed = () => void refresh();
    // Listens first: a change between the first read and the listening would be lost.
    const listening = onChange(changed);
    listening.then(changed, changed);
    window.addEventListener("focus", changed);
    return () => {
      window.removeEventListener("focus", changed);
      listening.then(
        (stop) => {
          stop();
        },
        () => undefined,
      );
    };
  }, [refresh]);

  return { read, refresh };
}

export function App() {
  const { read, refresh } = useAppState();
  const [page, setPage] = useState<"status" | "wiki" | "settings">("status");
  // Only the settings that changed, so that all others stay those that the app has. Kept here, so
  // that looking at the other screen loses none of them. A typed token is not kept.
  const [draft, setDraft] = useState<Partial<Settings> | null>(null);
  // While the settings cannot be read the last ones hold, so that the wiki screen loses nothing.
  const [known, setKnown] = useState<AppState | null>(null);
  const good =
    read === null || read === "failed" || read.state.settings_error !== null
      ? null
      : read.state;
  if (good !== null && good !== known) setKnown(good);
  const last = good ?? known;
  const settings = last?.settings;
  const wiki = settings?.wiki === true;
  // Switched off meanwhile: its screen is gone.
  const screen = page === "wiki" && !wiki ? "status" : page;
  const link = (to: typeof page, name: string) => (
    <ActionButton
      variant={screen === to ? "secondary" : "ghost"}
      size="lg"
      aria-current={screen === to ? "page" : undefined}
      onClick={() => {
        setPage(to);
      }}
    >
      {name}
    </ActionButton>
  );
  return (
    <WorkspaceShell.Root skipLabel="본문으로 건너뛰기">
      <WorkspaceShell.TopBar
        breadcrumbSlot={
          <nav aria-label="화면" className="flex gap-2">
            {link("status", "상태")}
            {wiki && link("wiki", "위키")}
            {link("settings", "설정")}
          </nav>
        }
      />
      <WorkspaceShell.Main>
        {read === "failed" && (
          <FeedbackBanner
            tone="danger"
            statusLabel="오류"
            title="앱의 상태를 읽지 못했습니다"
            description="트레이에서 앱을 종료하고 다시 시작하세요."
          />
        )}
        {read !== null && read !== "failed" && screen === "status" && (
          <StatusScreen read={read} refresh={refresh} />
        )}
        {read !== null && read !== "failed" && screen === "settings" && (
          <SettingsScreen
            state={read.state}
            refresh={refresh}
            draft={draft}
            setDraft={setDraft}
          />
        )}
        {last && settings && wiki && (
          <WikiScreen
            shown={screen === "wiki"}
            address={settings.wiki_address}
            start={settings.wiki_project}
            canRead={last.tokens.wiki !== "missing"}
            canSend={last.tokens.wiki_send !== "missing"}
            openSettings={() => {
              setPage("settings");
            }}
          />
        )}
      </WorkspaceShell.Main>
    </WorkspaceShell.Root>
  );
}
