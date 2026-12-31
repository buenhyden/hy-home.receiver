import { ActionButton, FeedbackBanner } from "@buenhyden/design-system";
import { useEffect, useRef, useState } from "react";
import { codeOf } from "../../lib/app";
import { evidence, openSource } from "../../lib/wiki";
import { type OpenDocument, QUIET, RAW, Refused } from "./parts";
import { moment, plain, plainLine } from "./words";

/** The document and the place in it that an address names, or `null` for no address. */
export function placeOf(address: string): [string, number] | null {
  const found = /^\/v1\/evidence\/([0-9a-f-]{36})\/(\d{1,9})$/.exec(address);
  return found?.[1] !== undefined ? [found[1], Number(found[2])] : null;
}

type Read = Awaited<ReturnType<typeof evidence>>;

/** Use a new `key` each time it is opened. */
export function EvidencePanel({
  address,
  close,
  openDocument,
  openSettings,
}: {
  address: string;
  close: () => void;
  openDocument: OpenDocument;
  openSettings: () => void;
}) {
  const [read, setRead] = useState<Read | { code: string } | null>(null);
  const [wrong, setWrong] = useState<string | null>(null);
  const panel = useRef<HTMLElement>(null);
  const place = placeOf(address);
  const document = place?.[0];
  const ordinal = place?.[1];
  useEffect(() => {
    panel.current?.focus();
  }, []);
  useEffect(() => {
    let gone = false;
    const reading =
      document === undefined || ordinal === undefined
        ? Promise.resolve({ code: "INVALID_RESPONSE" })
        : evidence(document, ordinal).catch((error: unknown) => ({
            code: codeOf(error),
          }));
    void reading.then((answer) => {
      if (!gone) setRead(answer);
    });
    return () => {
      gone = true;
    };
  }, [document, ordinal]);

  const text = read !== null && "body" in read ? read : null;
  return (
    // The panel takes the focus when it opens, and Escape closes it as a dialog does.
    // oxlint-disable-next-line jsx-a11y/no-noninteractive-element-interactions
    <section
      ref={panel}
      tabIndex={-1}
      aria-label="근거의 원문"
      onKeyDown={({ key }) => {
        if (key === "Escape") close();
      }}
      className="flex min-w-0 flex-col gap-3 rounded-xl border border-rim bg-surface p-4 xl:sticky xl:top-4 xl:max-h-144 xl:self-start xl:overflow-y-auto"
    >
      <div className="flex items-center justify-between gap-3">
        <h2 className="font-heading text-lg font-semibold text-ink">
          근거의 원문
        </h2>
        <ActionButton variant="secondary" size="lg" onClick={close}>
          닫기
        </ActionButton>
      </div>
      <output className={text ? "sr-only" : QUIET}>
        {read === null && "읽는 중입니다."}
        {text && "원문을 읽었습니다."}
      </output>
      {read !== null && "code" in read && (
        <Refused
          title="근거를 읽지 못했습니다"
          code={read.code}
          openSettings={openSettings}
        />
      )}
      {text && (
        <>
          <p className={`wrap-anywhere ${QUIET}`}>
            {plainLine(text.project)} · {plainLine(text.repository)}
            <br />
            {`${plainLine(text.path)} ${text.first_line}–${text.last_line}행`}
          </p>
          {text.heading !== "" && (
            <p className="text-sm font-semibold wrap-anywhere text-ink">
              {plainLine(text.heading)}
            </p>
          )}
          {text.observed_to !== null && (
            <FeedbackBanner
              tone="warning"
              statusLabel="주의"
              title="옛 판본의 글입니다"
              description={`${moment(text.observed_to)}부터 원본에 없습니다.`}
            />
          )}
          <pre className={RAW}>{plain(text.body)}</pre>
          {document !== undefined && (
            <ActionButton
              variant="secondary"
              size="lg"
              className="self-start"
              onClick={({ currentTarget }) => {
                openDocument(
                  {
                    document,
                    lines: [text.first_line, text.last_line],
                    heading: null,
                  },
                  currentTarget,
                );
              }}
            >
              문서에서 보기
            </ActionButton>
          )}
          {text.source_kind === "git" && document !== undefined && (
            <ActionButton
              variant="secondary"
              size="lg"
              className="self-start"
              onClick={() => {
                setWrong(null);
                openSource(document, text.first_line, text.last_line).catch(
                  (error: unknown) => {
                    setWrong(codeOf(error));
                  },
                );
              }}
            >
              GitHub에서 열기 (브라우저)
            </ActionButton>
          )}
          {wrong !== null && (
            <Refused
              title="GitHub에서 열지 못했습니다"
              code={wrong}
              openSettings={openSettings}
            />
          )}
        </>
      )}
    </section>
  );
}
