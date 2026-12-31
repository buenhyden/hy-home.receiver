import {
  ActionButton,
  FeedbackBanner,
  FieldErrorSummary,
  FieldInput,
  ModalDialogShell,
  SwitchToggle,
} from "@buenhyden/design-system";
import { type SetStateAction, useEffect, useRef, useState } from "react";
import {
  type AppState,
  type Bundle,
  codeOf,
  importSettings,
  pickPath,
  saveSettings,
  setAutostart,
  type Settings,
} from "../../lib/app";
import { explain, nameOf } from "../../lib/words";
import { type Question, Section } from "./parts";
import { Tokens } from "./Tokens";

type TextSetting = {
  [K in keyof Settings]: Settings[K] extends string ? K : never;
}[keyof Settings];

interface Notice {
  tone: "danger" | "warning" | "info";
  title: string;
  text: string;
}

/** The module refuses the other places. */
const OUTSIDE =
  "Vault와 Git 저장소의 밖이어야 하고, Vault를 담은 폴더도 쓸 수 없습니다.";

/** The switch of the design system tells it by color and place alone, faint in the dark. */
const inWords = (on: boolean) => (on ? "켜짐." : "꺼짐.");

const LABEL = { danger: "오류", warning: "주의", info: "안내" };

export function SettingsScreen({
  state,
  refresh,
  draft,
  setDraft,
}: {
  state: AppState;
  refresh: () => Promise<void>;
  /** What the person changed and did not save. `null` shows the saved settings. */
  draft: Partial<Settings> | null;
  setDraft: (next: SetStateAction<Partial<Settings> | null>) => void;
}) {
  const saved = state.settings;
  const shown = { ...saved, ...draft };
  // The defaults on the screen are not what the file holds, and the file may come back.
  const unknown = state.settings_error === "SETTINGS_FILE";
  const saving = useRef(false);
  const [saves, setSaves] = useState(0);
  const [notice, setNotice] = useState<Notice | null>(null);
  // What is wrong with a wiki that is off keeps nobody from anything.
  const problems = [
    ...state.problems,
    ...(saved.wiki ? state.wiki_problems : []),
  ];
  const [question, setQuestion] = useState<Question | null>(null);
  const [focus, setFocus] = useState<{ id: string } | null>(null);
  // After the dialog closed and gave the focus back to a button that may be gone.
  useEffect(() => {
    if (focus) document.getElementById(focus.id)?.focus();
  }, [focus]);

  const change = (next: Partial<Settings>) => {
    setNotice(null);
    setDraft((now) => ({ ...now, ...next }));
  };
  const failed = (title: string) => (error: unknown) => {
    setNotice({ tone: "danger", title, text: explain(codeOf(error)) });
  };

  const save = async (confirmed: boolean) => {
    if (saving.current) return;
    saving.current = true;
    setNotice(null);
    try {
      await saveSettings(shown, confirmed);
    } catch (error) {
      const code = codeOf(error);
      if (code === "CONFIRM_RECORDS")
        setQuestion({
          title: "쓰던 폴더를 바꿀까요?",
          text: "지금 폴더에는 받은 기록이 있습니다. 기록이 없는 폴더로 바꾸면 지운 노트가 다시 생길 수 있습니다.",
          yes: "바꾸고 저장",
          act: () => void save(true),
        });
      else
        setNotice({
          tone: code === "ADDRESS_REFUSED" ? "warning" : "danger",
          title: "저장하지 않았습니다",
          text: explain(code),
        });
      return;
    } finally {
      saving.current = false;
    }
    await refresh();
    // What was typed after the save stays.
    setDraft((now) => (now === draft ? null : now));
    setSaves((count) => count + 1);
  };

  const fill = async () => {
    const found = await importSettings(shown);
    if (!found) return;
    setDraft(found.settings);
    setNotice(
      found.study_notes
        ? {
            tone: "warning",
            title: "아직 이 앱으로 바꿀 수 없습니다",
            text: "이전 수신기가 학습 노트도 받고 있습니다. 이 앱은 아직 학습 노트를 받지 않습니다.",
          }
        : {
            tone: "info",
            title: "이전 설정을 채웠습니다",
            text: "값을 확인하고 저장해야 적용됩니다. 파일에 없는 토큰, 묶음의 research_id와 제목, 신호의 서비스 이름, 백업 확인 파일은 직접 넣으세요.",
          },
    );
  };

  /** Why a saved value is wrong. It says nothing about a value that changed since. */
  const wrong = (setting: string) => {
    const key = setting as keyof Settings;
    // By value, because each read brings a new list of bundles.
    const same = JSON.stringify(shown[key]) === JSON.stringify(saved[key]);
    const problem = problems.find((found) => found.setting === setting);
    return same && problem ? explain(problem.code) : undefined;
  };

  const text = (
    setting: TextSetting,
    hint?: string,
    pick?: "folder" | "file",
  ) => (
    <div className="flex flex-wrap items-end gap-3">
      <FieldInput
        id={setting}
        label={nameOf(setting)}
        hint={hint}
        error={wrong(setting)}
        value={shown[setting]}
        autoComplete="off"
        spellCheck={false}
        fieldClassName="min-w-0 flex-1"
        className="md:min-h-11"
        onChange={({ target }) => {
          change({ [setting]: target.value });
        }}
      />
      {pick && (
        <ActionButton
          variant="secondary"
          size="lg"
          aria-label={`${nameOf(setting)} 고르기`}
          onClick={() => {
            pickPath(pick === "folder").then((path) => {
              if (path !== null) change({ [setting]: path });
            }, failed("고르지 못했습니다"));
          }}
        >
          고르기
        </ActionButton>
      )}
    </div>
  );

  const toggle = (
    setting: "receiver" | "queue" | "signals" | "wiki",
    label: string,
    description: string,
  ) => (
    <SwitchToggle
      label={label}
      description={`${inWords(shown[setting])} ${description}`}
      checked={shown[setting]}
      onChange={(on) => {
        change({ [setting]: on });
      }}
    />
  );

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <h1 className="font-heading text-2xl font-semibold text-ink">설정</h1>
      {state.settings_error !== null && (
        <FeedbackBanner
          tone="danger"
          statusLabel="오류"
          title="설정을 읽지 못해 기본값을 보입니다"
          description={`${explain(state.settings_error)} 형식이 잘못된 파일은 새로 저장할 때 다른 이름으로 남겨 둡니다.`}
        />
      )}
      {saves > 0 && draft === null && (
        <FieldErrorSummary
          title={
            state.problems.length > 0
              ? "저장했지만 확인할 설정이 있어 아직 받지 않습니다"
              : "저장했지만 확인할 위키 설정이 있습니다"
          }
          submitCount={saves}
          errors={problems.map(({ setting, code }) => ({
            fieldId: setting,
            message: `${nameOf(setting)}: ${explain(code)}`,
          }))}
        />
      )}

      <form
        noValidate
        className="space-y-8"
        onSubmit={(event) => {
          event.preventDefault();
          void save(false);
        }}
      >
        <Section id="switches" title="켜고 끄기">
          {toggle("receiver", "보고서 받기", "보고서를 받는 기능 전체입니다.")}
          {toggle(
            "queue",
            "대기열 읽기",
            "서버의 대기열에서 보고서를 읽습니다. 위와 이것을 모두 켜야 받습니다.",
          )}
          {toggle(
            "signals",
            "신호 보내기",
            "수신이 끝날 때마다 결과를 신호 주소로 알립니다.",
          )}
        </Section>

        <Section id="connection" title="연결">
          {text(
            "gateway",
            "https로 시작하고 뒤에 경로가 없습니다. 다른 서버로 바꾸면 Windows 창에서 한 번 더 묻습니다.",
          )}
          {text(
            "ca_file",
            `서버가 사설 인증서를 쓸 때만 고릅니다. ${OUTSIDE}`,
            "file",
          )}
          <FieldInput
            id="timeout_seconds"
            type="number"
            min={1}
            label="제한 시간(초)"
            hint="1초에서 120초까지입니다."
            error={wrong("timeout_seconds")}
            value={shown.timeout_seconds}
            className="md:min-h-11"
            onChange={({ target }) => {
              // The app takes whole numbers only, and judges them.
              const seconds = Math.trunc(Number(target.value));
              const most = Number.MAX_SAFE_INTEGER;
              change({ timeout_seconds: Math.min(Math.max(seconds, 0), most) });
            }}
          />
        </Section>

        <Section id="folders" title="폴더">
          {text(
            "vault",
            "노트를 만들 Obsidian Vault의 맨 위 폴더입니다.",
            "folder",
          )}
          {text(
            "staging",
            `Vault와 같은 드라이브에 둡니다. ${OUTSIDE}`,
            "folder",
          )}
          {text("state", `받은 기록과 로그를 둡니다. ${OUTSIDE}`, "folder")}
        </Section>

        <Section
          id="bundles"
          title="묶음"
          hint="하나 이상 있어야 하고, 묶음마다 세 칸을 모두 채웁니다. 폴더 이름은 서로 달라야 하며 Windows 폴더 이름으로 쓸 수 있어야 합니다."
          error={wrong("bundles")}
        >
          {shown.bundles.map((bundle, index) => (
            <BundleFields
              // A bundle has no name of its own while someone types it.
              // oxlint-disable-next-line react/no-array-index-key
              key={index}
              number={index + 1}
              bundle={bundle}
              change={(next) => {
                change({
                  bundles: shown.bundles.map((old, at) =>
                    at === index ? { ...old, ...next } : old,
                  ),
                });
              }}
              remove={() => {
                setQuestion({
                  title: `묶음 ${index + 1}을(를) 지울까요?`,
                  text: `${bundle.folder || "이름 없는 묶음"}: 저장하면 이 묶음의 보고서를 더 받지 않습니다. 이미 만든 노트는 그대로 있습니다.`,
                  yes: "지우기",
                  act: () => {
                    change({
                      bundles: shown.bundles.filter((_, at) => at !== index),
                    });
                    setFocus({ id: "bundles" });
                  },
                });
              }}
            />
          ))}
          <ActionButton
            variant="secondary"
            size="lg"
            disabled={unknown}
            onClick={() => {
              const empty = { folder: "", research_id: "", title: "" };
              change({ bundles: [...shown.bundles, empty] });
              setFocus({ id: `bundle-${shown.bundles.length + 1}-folder` });
            }}
          >
            묶음 더하기
          </ActionButton>
        </Section>

        <Section id="signals" title="신호">
          {text(
            "signal_address",
            "https로 시작합니다. 다른 서버로 바꾸면 Windows 창에서 한 번 더 묻습니다.",
          )}
          {text("signal_service")}
          {text(
            "backup_file",
            `백업 프로그램이 신호를 남기는 파일입니다. 보낸 뒤 앱이 지웁니다. 아직 없으면 경로를 직접 적으세요. ${OUTSIDE}`,
            "file",
          )}
        </Section>

        <Section
          id="wiki"
          title="위키"
          hint="보고서 받기와 따로 동작합니다. 여기의 값이 틀려도 보고서는 계속 받습니다."
        >
          {toggle(
            "wiki",
            "위키 읽기",
            "켜면 메뉴에 위키가 생깁니다. 꺼져 있으면 위키에 아무것도 보내지 않습니다.",
          )}
          {text(
            "wiki_address",
            "https로 시작하고 뒤에 경로가 없습니다. 다른 서버로 바꾸면 Windows 창에서 한 번 더 묻습니다.",
          )}
          {text(
            "wiki_ca_file",
            "위키가 사설 인증서를 쓸 때만 고릅니다. 이 PC에 있는 파일이어야 합니다.",
            "file",
          )}
          {text(
            "wiki_project",
            "프로젝트 이름 하나를 적습니다. 비우면 전체에서 찾습니다.",
          )}
        </Section>

        {notice && (
          <FeedbackBanner
            tone={notice.tone}
            statusLabel={LABEL[notice.tone]}
            title={notice.title}
            description={notice.text}
          />
        )}
        <div className="flex flex-wrap items-center gap-3">
          <ActionButton id="save" type="submit" size="lg">
            저장
          </ActionButton>
          {draft !== null && (
            <ActionButton
              variant="secondary"
              size="lg"
              onClick={() => {
                setDraft(null);
                setNotice(null);
                setFocus({ id: "save" });
              }}
            >
              변경 취소
            </ActionButton>
          )}
          <ActionButton
            variant="secondary"
            size="lg"
            disabled={unknown}
            onClick={() => {
              fill().catch(failed("가져오지 못했습니다"));
            }}
          >
            이전 설정 가져오기
          </ActionButton>
          <output className="text-sm text-ink-secondary">
            {draft !== null && "저장하지 않은 변경이 있습니다."}
            {draft === null && saves > 0 && "저장했습니다."}
          </output>
        </div>
      </form>

      <Tokens
        state={state}
        refresh={refresh}
        wrong={wrong}
        ask={setQuestion}
        focus={(id) => {
          setFocus({ id });
        }}
      />

      <Section id="start" title="시작">
        <Autostart on={state.autostart} refresh={refresh} />
      </Section>

      <ModalDialogShell
        open={question !== null}
        onClose={() => {
          setQuestion(null);
        }}
        title={question?.title ?? ""}
        closeLabel="닫기"
        confirmation={{
          confirmLabel: question?.yes ?? "",
          cancelLabel: "취소",
          onConfirm: () => {
            setQuestion(null);
            question?.act();
          },
        }}
      >
        <p className="text-sm text-ink-secondary">{question?.text}</p>
      </ModalDialogShell>
    </div>
  );
}

function BundleFields({
  number,
  bundle,
  change,
  remove,
}: {
  number: number;
  bundle: Bundle;
  change: (next: Partial<Bundle>) => void;
  remove: () => void;
}) {
  const field = (key: keyof Bundle, name: string) => (
    <FieldInput
      id={`bundle-${number}-${key}`}
      label={`묶음 ${number} ${name}`}
      value={bundle[key]}
      autoComplete="off"
      spellCheck={false}
      className="md:min-h-11"
      onChange={({ target }) => {
        change({ [key]: target.value });
      }}
    />
  );
  return (
    <div className="space-y-3 rounded-xl border border-rim p-4">
      {field("folder", "폴더 이름")}
      {field("research_id", "research_id")}
      {field("title", "제목")}
      <ActionButton variant="secondary" size="lg" onClick={remove}>
        묶음 {number} 지우기
      </ActionButton>
    </div>
  );
}

/** It changes at once: Windows holds the value, not the settings file. */
function Autostart({
  on,
  refresh,
}: {
  on: boolean | null;
  refresh: () => Promise<void>;
}) {
  const [refused, setRefused] = useState<string | null>(null);
  const start = async (next: boolean) => {
    setRefused(await setAutostart(next).then(() => null, codeOf));
    await refresh();
  };
  return (
    <>
      <SwitchToggle
        label="로그인할 때 시작"
        description={
          on === null
            ? "지금은 바꿀 수 없습니다. Windows가 등록 상태를 알려 주지 않거나 개발용 앱입니다."
            : `${inWords(on)} 바꾸면 바로 적용됩니다. 창 없이 트레이에서 시작합니다.`
        }
        checked={on === true}
        disabled={on === null}
        onChange={(next) => void start(next)}
      />
      {refused !== null && (
        <FeedbackBanner
          tone="danger"
          statusLabel="오류"
          title="바꾸지 못했습니다"
          description={explain(refused)}
        />
      )}
    </>
  );
}
