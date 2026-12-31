import {
  ActionButton,
  EmptyStatePanel,
  FeedbackBanner,
  FieldInput,
  FieldSelect,
  StatusBadge,
} from "@buenhyden/design-system";
import {
  type RefObject,
  useEffect,
  useRef,
  useState,
  useSyncExternalStore,
} from "react";
import { codeOf } from "../../lib/app";
import {
  type Library,
  library,
  sendFile,
  sendLink,
  type Sent,
  takers as readTakers,
} from "../../lib/wiki";
import { spotAt } from "./DocumentView";
import { CARD, type OpenDocument, QUIET, Refused } from "./parts";
import {
  explainSending,
  reasonOf,
  sendNotice,
  STATE,
  stopNotice,
} from "./sending";
import { moment, type Notice, plainLine } from "./words";

const AGAIN = 15_000;
/** The wiki asks for this much time between two readings of a project. */
const APART = 10_000;
const LONGEST = 10 * 60_000;

const watchVisible = (changed: () => void) => {
  document.addEventListener("visibilitychange", changed);
  return () => {
    document.removeEventListener("visibilitychange", changed);
  };
};
const isVisible = () => document.visibilityState === "visible";

interface Listed {
  key: string;
  /** The last list that arrived, also when a later reading failed. */
  list: Library | null;
  code: string | null;
  /** Something still waits, and the app no longer looks by itself. */
  ended: boolean;
}

/** Reads the list of a project, and again while something in it waits. */
function useLibrary(address: string, project: string | null, active: boolean) {
  const [listed, setListed] = useState<Listed | null>(null);
  const [wish, setWish] = useState(0);
  const readAt = useRef(new Map<string, number>());
  /** Whether something waited in the last list that arrived. */
  const waiting = useRef(new Map<string, boolean>());
  const seen = useSyncExternalStore(watchVisible, isVisible) && active;
  const key = project === null ? null : JSON.stringify([address, project]);
  useEffect(() => {
    if (key === null || project === null || !seen) return;
    let gone = false;
    let timer: number | undefined;
    // Not the time of day, which a person or the network can set back.
    const began = performance.now();
    const read = async () => {
      readAt.current.set(key, performance.now());
      const answer = await library(project).then(
        (list) => ({ list, code: null }),
        (error: unknown) => ({ list: null, code: codeOf(error) }),
      );
      if (gone) return;
      if (answer.list)
        waiting.current.set(
          key,
          answer.list.items.some(({ state }) => state === "WAITING"),
        );
      const waits = waiting.current.get(key) ?? false;
      const goesOn = waits && performance.now() + AGAIN - began <= LONGEST;
      setListed((now) => ({
        key,
        list: answer.list ?? (now?.key === key ? now.list : null),
        code: answer.code,
        ended: waits && !goesOn,
      }));
      if (goesOn) timer = window.setTimeout(() => void read(), AGAIN);
    };
    const before = readAt.current.get(key);
    const rest = before === undefined ? 0 : before + APART - performance.now();
    if (rest <= 0) void read();
    else timer = window.setTimeout(() => void read(), rest);
    return () => {
      gone = true;
      window.clearTimeout(timer);
    };
  }, [key, project, seen, wish]);
  return {
    // The list of another project, or of another wiki, is not shown.
    listed: listed?.key === key ? listed : null,
    readAgain: () => {
      setWish((now) => now + 1);
    },
  };
}

type Takers = ({ names: string[] } | { code: string }) & { from: string };

/** Sends a file or an address, and shows what became of it. */
export function SendPanel({
  shown,
  address,
  start,
  canRead,
  heading,
  openDocument,
  openSettings,
}: {
  shown: boolean;
  /** Of the wiki. */
  address: string;
  start: string;
  /** Whether there is a token to open documents with. */
  canRead: boolean;
  heading: RefObject<HTMLHeadingElement | null>;
  openDocument: OpenDocument;
  openSettings: () => void;
}) {
  const [read, setRead] = useState<Takers | null>(null);
  const [picked, setPicked] = useState<string | null>(null);
  const [link, setLink] = useState("");
  const [sending, setSending] = useState(false);
  const [end, setEnd] = useState<(Notice & { from: string }) | null>(null);
  const pressed = useRef<HTMLButtonElement | null>(null);

  useEffect(() => {
    // A button that is disabled loses the focus.
    if (sending || document.activeElement !== document.body) return;
    const button = pressed.current;
    // The one of the address stays disabled while its field is empty.
    if (button?.disabled) button.form?.querySelector("input")?.focus();
    else button?.focus();
    pressed.current = null;
  }, [sending]);

  useEffect(() => {
    if (!shown) return;
    let old = false;
    void readTakers()
      .then(
        (names) => ({ names }),
        (error: unknown) => ({ code: codeOf(error) }),
      )
      .then((answer) => {
        if (!old) setRead({ ...answer, from: address });
      });
    return () => {
      old = true;
    };
  }, [shown, address]);

  const takers = read?.from === address ? read : null;
  const names = takers && "names" in takers ? takers.names : [];
  const wanted = picked ?? start;
  const project = names.includes(wanted) ? wanted : null;
  const { listed, readAgain } = useLibrary(address, project, shown);
  const list = listed?.list ?? null;

  const send = async (action: () => Promise<Sent>, sent: () => void) => {
    pressed.current =
      document.activeElement instanceof HTMLButtonElement
        ? document.activeElement
        : null;
    setSending(true);
    setEnd(null);
    const said = await action().then(
      ({ already }): Notice => {
        sent();
        return {
          statusLabel: "완료",
          tone: "success",
          title: already ? "이미 있는 자료입니다" : "보냈습니다",
          description: already
            ? "내용이 같아서 위키가 새로 보관하지 않았습니다."
            : "찾을 수 있게 되기까지 조금 걸립니다.",
        };
      },
      (error: unknown) => {
        const code = codeOf(error);
        // The person said no in a dialog of Windows.
        return code === "CANCELLED" ? null : sendNotice(code);
      },
    );
    setSending(false);
    setEnd(said && { ...said, from: address });
    if (said) readAgain();
  };
  const blocked = project === null || sending;
  return (
    <div className="flex min-w-0 flex-col gap-6">
      <header className="space-y-2">
        <h1
          ref={heading}
          tabIndex={-1}
          className="font-heading text-2xl font-semibold text-ink"
        >
          위키로 보내기
        </h1>
        <p className={QUIET}>
          PDF 하나나 웹 주소 하나를 보냅니다. 보내기 전에 Windows 창에서 한 번
          더 묻습니다.
        </p>
      </header>
      {takers && "code" in takers && (
        <Refused
          title="프로젝트 목록을 읽지 못했습니다"
          code={takers.code}
          explain={explainSending}
          openSettings={openSettings}
        />
      )}
      {takers && "names" in takers && names.length === 0 && (
        <EmptyStatePanel
          title="보낼 수 있는 프로젝트가 없습니다"
          titleAs="h2"
          description="이 토큰에는 자료를 넣을 권한이 있는 프로젝트가 없습니다."
        />
      )}
      <FieldSelect
        label="보낼 프로젝트"
        className="md:min-h-11"
        disabled={sending}
        value={project ?? ""}
        onChange={({ target }) => {
          setPicked(target.value);
          setEnd(null);
        }}
        options={[
          ...(project === null
            ? [
                {
                  value: "",
                  label: takers === null ? "목록을 읽는 중" : "고르세요",
                },
              ]
            : []),
          ...names.map((one) => ({ value: one, label: plainLine(one) })),
        ]}
      />
      <div className="space-y-2">
        <ActionButton
          size="lg"
          disabled={blocked}
          onClick={() => {
            if (project !== null)
              void send(
                () => sendFile(project),
                () => undefined,
              );
          }}
        >
          PDF 골라 보내기
        </ActionButton>
        <p className={QUIET}>20MB까지입니다.</p>
      </div>
      <form
        noValidate
        aria-label="웹 주소 보내기"
        className="flex flex-wrap items-end gap-3"
        onSubmit={(event) => {
          event.preventDefault();
          if (blocked || link.trim() === "") return;
          void send(
            () => sendLink(project, link.trim()),
            () => {
              // What was typed meanwhile stays.
              setLink((now) => (now === link ? "" : now));
            },
          );
        }}
      >
        <FieldInput
          label="웹 주소"
          hint="https로 시작하는 주소입니다. 위키가 이 주소를 열어 글을 보관합니다."
          type="url"
          value={link}
          autoComplete="off"
          fieldClassName="min-w-0 flex-1"
          className="md:min-h-11"
          onChange={({ target }) => {
            setLink(target.value);
          }}
        />
        <ActionButton
          type="submit"
          size="lg"
          disabled={blocked || link.trim() === ""}
        >
          주소 보내기
        </ActionButton>
      </form>
      <output className={QUIET}>
        {sending && "보내는 중입니다. Windows 창이 열려 있으면 먼저 답하세요."}
      </output>
      <div aria-live="polite">
        {end && (
          <FeedbackBanner
            tone={end.tone}
            statusLabel={end.statusLabel}
            title={end.title}
            description={
              end.from === address
                ? end.description
                : `위키의 주소를 바꾸기 전에 시작한 보내기입니다. ${end.description}`
            }
          />
        )}
      </div>
      {project !== null && (
        <section aria-labelledby="sent" className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2
              id="sent"
              className="font-heading text-lg font-semibold text-ink"
            >
              보낸 자료
            </h2>
            <ActionButton variant="secondary" size="lg" onClick={readAgain}>
              목록 새로 읽기
            </ActionButton>
          </div>
          <p className={QUIET}>
            위키의 폴더에 직접 넣은 파일도 나옵니다. 같은 목록은 10초에 한 번만
            읽습니다.
          </p>
          {listed === null && <p className={QUIET}>목록을 읽는 중입니다.</p>}
          {listed !== null && listed.code !== null && (
            <Refused
              title={
                list ? "목록을 새로 읽지 못했습니다" : "목록을 읽지 못했습니다"
              }
              code={listed.code}
              explain={(code) =>
                `${explainSending(code)}${list ? " 아래는 앞서 읽은 것입니다." : ""}`
              }
              openSettings={openSettings}
            />
          )}
          {listed?.ended && (
            <p className={QUIET}>
              10분이 지나 저절로 읽기를 멈췄습니다. 단추를 눌러 새로 읽으세요.
            </p>
          )}
          {list !== null && list.stopped !== null && (
            <FeedbackBanner {...stopNotice(list.stopped)} />
          )}
          {list?.items.length === 0 && (
            <EmptyStatePanel title="보낸 자료가 없습니다" titleAs="h3" />
          )}
          <ul className="space-y-3">
            {list?.items.map((one) => {
              const { document, path, reason } = one;
              return (
                <li key={path} className={CARD}>
                  <h3 className="font-semibold wrap-anywhere text-ink">
                    {plainLine(path)}
                  </h3>
                  <div className="flex flex-wrap items-center gap-2">
                    <StatusBadge tone={STATE[one.state].tone}>
                      {STATE[one.state].text}
                    </StatusBadge>
                    <p className={QUIET}>
                      {`${Math.ceil(one.size / 1000).toLocaleString("ko-KR")}KB · ${moment(one.stored_at)}`}
                    </p>
                  </div>
                  {reason !== null && (
                    <p className="text-ink">{reasonOf(reason)}</p>
                  )}
                  {canRead &&
                    one.state === "SEARCHABLE" &&
                    document !== null && (
                      <ActionButton
                        variant="secondary"
                        size="lg"
                        className="self-start"
                        aria-label={`${plainLine(path)} 문서 열기`}
                        onClick={({ currentTarget }) => {
                          openDocument(spotAt(document, null), currentTarget);
                        }}
                      >
                        문서 열기
                      </ActionButton>
                    )}
                </li>
              );
            })}
          </ul>
          {list?.more && (
            <p className={QUIET}>
              최근 것만 보입니다. 더 오래된 자료는 여기 나오지 않습니다.
            </p>
          )}
        </section>
      )}
    </div>
  );
}
