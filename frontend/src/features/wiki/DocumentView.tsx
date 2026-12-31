import { ActionButton, FeedbackBanner } from "@buenhyden/design-system";
import { useCallback, useEffect, useRef, useState } from "react";
import { codeOf } from "../../lib/app";
import {
  beside,
  document as readDocument,
  openLink,
  openSource,
  type SourceDocument,
} from "../../lib/wiki";
import { BESIDE, fileOf, isFile, OUTSIDE, rootOf } from "./links";
import { QUIET, Refused } from "./parts";
import { Reader } from "./Reader";
import { moment, plain, plainLine } from "./words";

/** A document, and where in it: lines, or a heading as GitHub names it. */
export interface Spot {
  document: string;
  lines: [number, number] | null;
  heading: string | null;
}

/** What stands after the `#` of a link: `L3`, `L3-L9`, or the name of a heading. */
export function spotAt(document: string, at: string | null): Spot {
  const found = /^L(\d{1,7})(?:-L(\d{1,7}))?$/.exec(at ?? "");
  if (!found) return { document, lines: null, heading: at };
  const first = Number(found[1]);
  const last = found[2] === undefined ? first : Number(found[2]);
  return {
    document,
    lines: first >= 1 && last >= first ? [first, last] : null,
    heading: null,
  };
}

function go(place: HTMLElement | null) {
  if (!place) return;
  place.tabIndex = -1;
  place.focus({ preventScroll: true });
  place.scrollIntoView();
}

/** Use a new `key` for each document that is opened. */
export function DocumentView({
  spot,
  backTo,
  back,
  open,
  openSettings,
}: {
  spot: Spot;
  backTo: string;
  back: () => void;
  open: (spot: Spot) => void;
  openSettings: () => void;
}) {
  const [read, setRead] = useState<SourceDocument | { code: string } | null>(
    null,
  );
  const [asLines, setAsLines] = useState(spot.lines !== null);
  /** Whether the readable text hides a sign. `null`: it is not shown. */
  const [written, setWritten] = useState<boolean | null>(false);
  const [wrong, setWrong] = useState<{ title: string; code: string } | null>(
    null,
  );
  const [following, setFollowing] = useState(false);
  const title = useRef<HTMLHeadingElement>(null);
  // Counts what a person follows. An answer to an earlier link, or after leaving, opens nothing.
  const newest = useRef(0);
  useEffect(() => {
    title.current?.focus();
    return () => {
      newest.current += 1;
    };
  }, []);
  useEffect(() => {
    let gone = false;
    void readDocument(spot.document)
      .catch((error: unknown) => ({ code: codeOf(error) }))
      .then((answer) => {
        if (!gone) setRead(answer);
      });
    return () => {
      gone = true;
    };
  }, [spot.document]);
  const { heading } = spot;
  const ready = useCallback(
    (hidden: boolean | null) => {
      setWritten(hidden);
      if (heading !== null) go(document.getElementById(`md-${heading}`));
    },
    [heading],
  );

  const one = read !== null && "body" in read ? read : null;
  const root = one && rootOf(one);
  const readable = one !== null && /\.(md|markdown)$/i.test(one.path);
  const lines = one?.body.split("\n") ?? [];

  /** Does what a person asked for last. What an earlier wish says then is not shown. */
  async function attempt(
    name: string,
    action: (isNewest: () => boolean) => Promise<void> | void,
  ) {
    const number = ++newest.current;
    const isNewest = () => number === newest.current;
    setWrong(null);
    setFollowing(true);
    try {
      await action(isNewest);
    } catch (error) {
      const code = codeOf(error);
      // The person said no in the dialog of Windows.
      if (isNewest() && code !== "CANCELLED") setWrong({ title: name, code });
    }
    if (isNewest()) setFollowing(false);
  }
  const follow = (href: string) =>
    attempt("링크를 열지 못했습니다", async (isNewest) => {
      if (href.startsWith(OUTSIDE)) {
        await openLink(decodeURIComponent(href.slice(OUTSIDE.length)));
        return;
      }
      if (!href.startsWith(BESIDE)) {
        const place = document.getElementById(named(href));
        const lines = spotAt(spot.document, named(href).replace(/^md-/, ""));
        if (place) go(place);
        else if (lines.lines) open(lines);
        else refuse("NO_PLACE");
        return;
      }
      const asked = new URLSearchParams(href.slice(BESIDE.length));
      const [path, at] = [asked.get("path") ?? "", asked.get("at")];
      if (path.length > 4096) refuse("LINK_REFUSED");
      const found = await beside(spot.document, path);
      if (!isNewest()) return;
      if (found.document !== null) {
        open(spotAt(found.document, at));
        return;
      }
      const top = rootOf(found);
      if (top === null || !isFile(path)) return refuse("NO_NEIGHBOR");
      await openLink(
        fileOf(top, path) + (at === null ? "" : `#${encodeURIComponent(at)}`),
      );
    });

  return (
    <section
      aria-labelledby="document"
      className="relative flex min-w-0 flex-col gap-4"
    >
      <ActionButton
        variant="secondary"
        size="lg"
        className="self-start"
        onClick={back}
      >
        {backTo}
      </ActionButton>
      <h1
        ref={title}
        id="document"
        tabIndex={-1}
        className="font-heading text-2xl font-semibold wrap-anywhere text-ink"
      >
        {one ? plainLine(one.path.split("/").at(-1) ?? one.path) : "문서 읽기"}
      </h1>
      <output className={read === null || following ? QUIET : "sr-only"}>
        {read === null && "문서를 읽는 중입니다."}
        {one && !following && "문서를 읽었습니다."}
        {following && "링크를 여는 중입니다."}
      </output>
      {read !== null && "code" in read && (
        <Refused
          title="문서를 읽지 못했습니다"
          code={read.code}
          openSettings={openSettings}
        />
      )}
      {wrong && <Refused {...wrong} openSettings={openSettings} />}
      {one && (
        <>
          <p className={`wrap-anywhere ${QUIET}`}>
            {`${plainLine(one.project)} · ${plainLine(one.repository)} · ${plainLine(one.path)}`}
          </p>
          {one.observed_to !== null && (
            <FeedbackBanner
              tone="warning"
              statusLabel="주의"
              title="옛 판본의 글입니다"
              description={`${moment(one.observed_to)}부터 원본에 없습니다.`}
            />
          )}
          {!asLines &&
            readable &&
            written !== null &&
            (written || plain(one.body) !== one.body) && (
              <FeedbackBanner
                tone="warning"
                statusLabel="주의"
                title="보이지 않는 글자가 있는 문서입니다"
                description="읽기 좋게 바꾼 글에서는 그 글자가 보이지 않습니다. 원문에서는 [U+200B]처럼 적습니다."
                action={
                  <ActionButton
                    variant="secondary"
                    size="lg"
                    onClick={() => {
                      // This button goes away with its notice.
                      title.current?.focus();
                      setAsLines(true);
                    }}
                  >
                    원문에서 확인
                  </ActionButton>
                }
              />
            )}
          <div className="flex flex-wrap gap-3">
            {readable && (
              <ActionButton
                variant="secondary"
                size="lg"
                onClick={() => {
                  setAsLines(!asLines);
                }}
              >
                {asLines ? "읽기 좋게 보기" : "줄 번호와 함께 원문 보기"}
              </ActionButton>
            )}
            {root !== null && (
              <ActionButton
                variant="secondary"
                size="lg"
                onClick={() => {
                  void attempt("GitHub에서 열지 못했습니다", () =>
                    openSource(spot.document, 1, lines.length),
                  );
                }}
              >
                GitHub에서 열기 (브라우저)
              </ActionButton>
            )}
          </div>
          {asLines || !readable ? (
            <Lines text={lines} asked={spot.lines} />
          ) : (
            <Reader
              text={one.body}
              path={one.path}
              root={root}
              follow={(href) => {
                void follow(href);
              }}
              ready={ready}
            />
          )}
        </>
      )}
    </section>
  );
}

/** The app knows errors as codes, and these are the ones of the screen. */
function refuse(code: string): never {
  // oxlint-disable-next-line typescript/only-throw-error
  throw code;
}

function named(hash: string): string {
  try {
    return decodeURIComponent(hash.slice(1));
  } catch {
    return "";
  }
}

// ponytail: every line is one element. Show them in parts if a document of many thousand lines is slow.
function Lines({
  text,
  asked,
}: {
  text: string[];
  asked: [number, number] | null;
}) {
  // Only what is there can be marked, and said to be.
  const first = asked && asked[0] <= text.length ? asked[0] : null;
  const last = Math.min(asked?.[1] ?? 0, text.length);
  const start = useRef<HTMLLIElement>(null);
  useEffect(() => {
    go(start.current);
  }, []);
  return (
    <>
      {first !== null && (
        <p className={QUIET}>{`${first}–${last}행을 표시했습니다.`}</p>
      )}
      <ol className="rounded-lg border border-rim bg-canvas-subtle py-3 font-mono text-sm">
        {text.map((line, index) => {
          const number = index + 1;
          const on = first !== null && first <= number && number <= last;
          const Text = on ? "mark" : "span";
          return (
            <li
              // The lines of one document never move.
              // oxlint-disable-next-line react/no-array-index-key
              key={number}
              ref={number === first ? start : undefined}
              className={`flex scroll-mt-4 gap-4 px-3 ${on ? "bg-accent-soft" : ""}`}
            >
              <span
                aria-hidden
                className="w-12 shrink-0 text-end text-ink-secondary select-none"
              >
                {number}
              </span>
              <Text className="min-w-0 bg-transparent wrap-anywhere whitespace-pre-wrap text-ink">
                {plain(line.replace(/\r$/, "")) || " "}
              </Text>
            </li>
          );
        })}
      </ol>
    </>
  );
}
