import {
  ActionButton,
  DataSpecTable,
  EmptyStatePanel,
  FeedbackBanner,
  StatusBadge,
  type StatusBadgeTone,
} from "@buenhyden/design-system";
import { CircleCheck, CirclePause, RefreshCw, Settings } from "lucide-react";
import { type AppState, codeOf, type Counts, receiveNow } from "../../lib/app";
import { explain, explainRun, nameOf } from "../../lib/words";

const COUNTS: [Exclude<keyof Counts, "codes">, string][] = [
  ["placed", "새로 만든 노트"],
  ["added", "반복 보고서를 더한 노트"],
  ["updated", "새 내용으로 고친 노트"],
  ["same", "이미 같은 내용인 노트"],
  ["absent", "사람이 지워 다시 만들지 않은 노트"],
  ["acked", "서버에 수신을 확인한 보고서"],
  ["replaced", "새 버전이 나와 다음에 받을 보고서"],
];

const time = new Intl.DateTimeFormat("ko-KR", {
  month: "long",
  day: "numeric",
  hour: "numeric",
  minute: "2-digit",
});

const ICON = "h-3.5 w-3.5";

function summary(state: AppState): {
  tone: StatusBadgeTone;
  word: string;
  icon: React.ReactNode;
} {
  if (state.running)
    return {
      tone: "info",
      word: "받는 중",
      icon: <RefreshCw className={ICON} />,
    };
  if (!isOn(state))
    return {
      tone: "neutral",
      word: "꺼짐",
      icon: <CirclePause className={ICON} />,
    };
  if (state.problems.length > 0)
    return {
      tone: "warning",
      word: "설정 필요",
      icon: <Settings className={ICON} />,
    };
  return {
    tone: "success",
    word: "켜짐",
    icon: <CircleCheck className={ICON} />,
  };
}

const isOn = ({ settings, settings_error }: AppState) =>
  settings_error === null && settings.receiver && settings.queue;

export function StatusScreen({
  read,
  refresh,
}: {
  read:
    | { state: AppState; at: number; refused: string | null }
    | "failed"
    | null;
  refresh: (refused: string | null) => Promise<void>;
}) {
  const receive = async () => {
    // Shown with the state read now. The next read drops it.
    await refresh(await receiveNow().then(() => null, codeOf));
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <h1 className="font-heading text-2xl font-semibold text-ink">
        수신 상태
      </h1>
      {read === "failed" && (
        <FeedbackBanner
          tone="danger"
          statusLabel="오류"
          title="앱의 상태를 읽지 못했습니다"
          description="트레이에서 앱을 종료하고 다시 시작하세요."
        />
      )}
      {read !== null && read !== "failed" && (
        <Known
          state={read.state}
          at={read.at}
          refused={read.refused}
          receive={() => void receive()}
        />
      )}
    </div>
  );
}

function Known({
  state,
  at,
  refused,
  receive,
}: {
  state: AppState;
  at: number;
  refused: string | null;
  receive: () => void;
}) {
  const { tone, word, icon } = summary(state);
  const on = isOn(state);
  const ready = on && state.problems.length === 0;
  const next = state.next_seconds;
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-4">
        <output className="flex flex-wrap items-center gap-3 text-sm text-ink-secondary">
          <StatusBadge tone={tone} size="md" icon={icon}>
            {word}
          </StatusBadge>
          {ready && !state.running && next !== null && (
            <span>다음 수신: {time.format(at + next * 1000)}쯤</span>
          )}
        </output>
        {ready && (
          <ActionButton size="lg" onClick={receive}>
            지금 받기
          </ActionButton>
        )}
      </div>
      {refused !== null && (
        <FeedbackBanner
          tone="warning"
          statusLabel="알림"
          title="지금 받지 못했습니다"
          description={explain(refused)}
        />
      )}
      {state.settings_error !== null && (
        <FeedbackBanner
          tone="danger"
          statusLabel="오류"
          title="설정을 읽지 못해 수신을 멈췄습니다"
          description={explain(state.settings_error)}
        />
      )}
      {on && state.problems.length > 0 && (
        <DataSpecTable
          minWidthClass="min-w-0"
          title="확인할 설정"
          caption="확인할 설정과 이유"
          columns={[
            { key: "setting", header: "설정", nowrap: true },
            { key: "why", header: "이유" },
          ]}
          rows={state.problems.map(({ setting, code }) => ({
            key: setting,
            setting: nameOf(setting),
            why: explain(code),
          }))}
          getRowKey={(row) => row.key}
        />
      )}
      {(state.last !== null || state.settings_error === null) && (
        <LastRun last={state.last} on={on} signals={state.settings.signals} />
      )}
    </>
  );
}

function LastRun({
  last,
  on,
  signals,
}: {
  last: AppState["last"];
  on: boolean;
  signals: boolean;
}) {
  if (last === null)
    return (
      <EmptyStatePanel
        titleAs="h2"
        icon={<CirclePause aria-hidden="true" className="h-5 w-5" />}
        title={on ? "아직 받은 결과가 없습니다" : "수신이 꺼져 있습니다"}
        description={
          on
            ? "앱을 시작한 뒤 처음 받으면 결과가 여기에 나옵니다."
            : "수신을 켜면 정해진 시각마다 보고서를 받아 Vault의 노트로 만듭니다."
        }
      />
    );
  const waiting = Object.entries(last.counts.codes);
  return (
    <section aria-labelledby="last" className="space-y-4">
      <h2 id="last" className="font-heading text-lg font-semibold text-ink">
        마지막 수신
      </h2>
      <p className="text-sm text-ink-secondary">
        {time.format(last.ended_ms)}에 끝났습니다.
      </p>
      {last.failed !== null && (
        <FeedbackBanner
          tone="danger"
          statusLabel="실패"
          title="받다가 멈췄습니다"
          description={`${explainRun(last.failed)} (${last.failed})`}
        />
      )}
      {last.log_failed && (
        <FeedbackBanner
          tone="warning"
          statusLabel="주의"
          title="로그를 쓰지 못했습니다"
          description="기록 폴더에 쓸 수 있는지 확인하세요."
        />
      )}
      {waiting.length > 0 && (
        <DataSpecTable
          minWidthClass="min-w-0"
          title="서버에 남은 보고서"
          caption="서버에 남은 보고서의 이유와 건수"
          columns={[
            { key: "why", header: "이유" },
            { key: "code", header: "코드", nowrap: true },
            { key: "count", header: "건수", align: "right" },
          ]}
          rows={waiting.map(([code, count]) => ({
            code,
            why: explain(code),
            count,
          }))}
          getRowKey={(row) => row.code}
        />
      )}
      <DataSpecTable
        minWidthClass="min-w-0"
        title="결과"
        caption="마지막 수신의 결과와 건수"
        columns={[
          { key: "name", header: "항목" },
          { key: "count", header: "건수", align: "right" },
        ]}
        rows={COUNTS.map(([key, name]) => ({
          key,
          name,
          count: last.counts[key],
        }))}
        getRowKey={(row) => row.key}
      />
      {signals && (
        <p className="text-sm text-ink-secondary">
          신호를 보내지 못한 일은 여기에 나오지 않습니다. 기록 폴더의 로그를
          확인하세요.
        </p>
      )}
    </section>
  );
}
