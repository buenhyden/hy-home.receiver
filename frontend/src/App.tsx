import {
  ActionButton,
  FeedbackBanner,
  WorkspaceShell,
} from "@buenhyden/design-system";
import { useCallback, useEffect, useRef, useState } from "react";
import { SettingsScreen } from "./features/settings";
import { StatusScreen } from "./features/status";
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
  const asked = useRef(0);
  const refresh = useCallback(async (refused: string | null = null) => {
    const mine = ++asked.current;
    const answer = await readState().then(
      (state) => ({ state, at: Date.now(), refused }),
      () => "failed" as const,
    );
    // An older answer must not replace a newer one.
    if (mine === asked.current) setRead(answer);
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
  const [page, setPage] = useState<"status" | "settings">("status");
  // Kept here, so that looking at the other screen loses nothing that was typed.
  const [draft, setDraft] = useState<Settings | null>(null);
  const link = (to: typeof page, name: string) => (
    <ActionButton
      variant={page === to ? "secondary" : "ghost"}
      size="lg"
      aria-current={page === to ? "page" : undefined}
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
        {read !== null &&
          read !== "failed" &&
          (page === "status" ? (
            <StatusScreen read={read} refresh={refresh} />
          ) : (
            <SettingsScreen
              state={read.state}
              refresh={refresh}
              draft={draft}
              setDraft={setDraft}
            />
          ))}
      </WorkspaceShell.Main>
    </WorkspaceShell.Root>
  );
}
