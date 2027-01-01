import {
  ActionButton,
  EmptyStatePanel,
  FeedbackBanner,
  FieldInput,
  FieldSelect,
  StatusBadge,
} from "@buenhyden/design-system";
import {
  useCallback,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
} from "react";
import { codeOf } from "../../lib/app";
import {
  answerModels,
  type Ask,
  type Found,
  type Place,
  projects as readProjects,
  search,
} from "../../lib/wiki";
import { AnswerPanel, type Month } from "./AnswerPanel";
import { DocumentView, type Spot } from "./DocumentView";
import { EvidencePanel } from "./EvidencePanel";
import {
  CARD,
  EvidenceButton,
  type OpenDocument,
  type OpenEvidence,
  QUIET,
  Refused,
} from "./parts";
import { SendPanel } from "./SendPanel";
import { moment, plain, plainLine, searchNotices, STANDING } from "./words";

/** The names of projects get a mark before them, so that none can pass for the whole wiki. */
const ALL = "everything";
const NONE = "";
const valueOf = (project: string) => `project:${project}`;

type Projects = ({ names: string[] } | { code: string }) & { from: string };

interface Asked {
  /** Counts the searches, so that nothing of an earlier one stays. */
  number: number;
  /** The address that was searched. What another wiki said is not shown. */
  from: string;
  ask: Ask;
  answer: { found: Found } | { code: string } | null;
}

/** It stays there while another screen is open, so that nothing typed is lost. */
export function WikiScreen({
  shown,
  address,
  start,
  canRead,
  canSend,
  openSettings,
}: {
  shown: boolean;
  address: string;
  /** The project where a search starts. Empty is the whole wiki. */
  start: string;
  /** Which tokens there are. Each has its own view. */
  canRead: boolean;
  canSend: boolean;
  openSettings: () => void;
}) {
  const [view, setView] = useState<"find" | "send" | null>(null);
  const sends = canSend && (view === null ? !canRead : view === "send");
  const [text, setText] = useState("");
  const [day, setDay] = useState("");
  const [picked, setPicked] = useState<string | null>(null);
  const [dayWrong, setDayWrong] = useState(false);
  const [read, setRead] = useState<Projects | null>(null);
  const [month, setMonth] = useState<(Month & { from: string }) | null>(null);
  const [last, setLast] = useState<Asked | null>(null);
  const [evidence, setEvidence] = useState<{
    address: string;
    /** Opening the same one again reads it again. */
    time: number;
  } | null>(null);
  /** The documents a person went through, the open one last. */
  const [trail, setTrail] = useState<{ from: string; spots: Spot[] } | null>(
    null,
  );
  const reader = useRef<HTMLElement>(null);
  const opener = useRef<HTMLElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const sendHeading = useRef<HTMLHeadingElement>(null);
  const dayField = useRef<HTMLInputElement>(null);
  const count = useRef(0);
  const newestMonth = useRef(0);

  // Again each time the screen opens: a person may come from the settings.
  useEffect(() => {
    if (!shown) return;
    let old = false;
    void readProjects()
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

  // Kept here, because a late answer to an earlier question costs something too.
  const current = useRef(address);
  // Before the effects of the answer panel, which ask for the cost.
  useLayoutEffect(() => {
    current.current = address;
  }, [address]);
  const readMonth = useCallback(async () => {
    // An answer of another wiki says nothing about the cost of this one.
    if (current.current !== address) return;
    const reading = ++newestMonth.current;
    const models = await answerModels().catch(() => null);
    if (reading !== newestMonth.current) return;
    setMonth((now) => ({
      from: address,
      models: models ?? (now?.from === address ? now.models : null),
      failed: models === null,
    }));
  }, [address]);

  // The names of another wiki are none of this one.
  const projects = read?.from === address ? read : null;
  // Without the list there is only the start, and it never becomes the whole wiki.
  const listed = projects !== null && "names" in projects;
  const names = listed ? projects.names : start === "" ? [] : [start];
  const wanted = picked ?? (start === "" ? ALL : valueOf(start));
  const name = names.find((one) => valueOf(one) === wanted);
  const whole = listed || start === "";
  let place: Place | null = null;
  if (wanted === ALL && whole) place = ALL;
  else if (name !== undefined && projects !== null) place = { project: name };

  const find = async () => {
    // A date that is not complete reads as none, and none would mean now.
    const incomplete = dayField.current?.validity.badInput === true;
    setDayWrong(incomplete);
    if (incomplete || place === null || text.trim() === "") return;
    const number = ++count.current;
    const ask = {
      text: text.trim(),
      project: place,
      day: day === "" ? null : day,
    };
    const asked = { number, from: address, ask };
    setEvidence(null);
    setLast({ ...asked, answer: null });
    const answer = await search(ask).then(
      (found) => ({ found }),
      (error: unknown) => ({ code: codeOf(error) }),
    );
    // The answer to an earlier question must not replace a newer one.
    if (number === count.current) setLast({ ...asked, answer });
  };

  const open: OpenEvidence = (which, from) => {
    opener.current = from;
    setEvidence((now) => ({ address: which, time: (now?.time ?? 0) + 1 }));
  };
  const close = () => {
    const back = opener.current;
    // What is hidden cannot take the focus.
    const there = back?.isConnected && !back.closest("[hidden]");
    (there ? back : heading.current)?.focus();
    setEvidence(null);
  };

  const openDocument: OpenDocument = (spot, from) => {
    reader.current = from;
    setTrail({ from: address, spots: [spot] });
  };
  // A document of another wiki is not shown.
  const spots = trail?.from === address ? trail.spots : [];
  const spot = spots.at(-1);
  const reading = spot !== undefined;
  useLayoutEffect(() => {
    if (reading || !reader.current) return;
    const back = sends ? sendHeading : heading;
    (reader.current.isConnected ? reader : back).current?.focus();
    reader.current = null;
  }, [reading, sends]);

  const now = last?.from === address ? last : null;
  // An answer belongs to what was searched, so it is not shown once the form says something else.
  const changed =
    now !== null &&
    (now.ask.text !== text.trim() ||
      JSON.stringify(now.ask.project) !== JSON.stringify(place) ||
      now.ask.day !== (day === "" ? null : day));
  const beside = now !== null && evidence !== null;
  const form = (
    <div
      hidden={reading || sends}
      className={
        beside
          ? "mx-auto grid max-w-7xl gap-6 xl:grid-cols-3"
          : "mx-auto max-w-4xl"
      }
    >
      <div
        className={`flex min-w-0 flex-col gap-6 ${beside ? "xl:col-span-2" : ""}`}
      >
        <header className="space-y-2">
          <h1
            ref={heading}
            tabIndex={-1}
            className="font-heading text-2xl font-semibold text-ink"
          >
            위키
          </h1>
          <p className={QUIET}>
            승인된 지식 페이지와 원본 문서를 함께 찾습니다.
          </p>
        </header>
        <form
          noValidate
          aria-label="위키에서 찾기"
          className="space-y-4"
          onSubmit={(event) => {
            event.preventDefault();
            void find();
          }}
        >
          <FieldInput
            label="질문이나 낱말"
            hint="200자까지 적습니다."
            type="search"
            maxLength={200}
            value={text}
            autoComplete="off"
            className="md:min-h-11"
            onChange={({ target }) => {
              setText(target.value);
            }}
          />
          <div className="flex flex-wrap items-end gap-3">
            <FieldSelect
              label="프로젝트"
              fieldClassName="min-w-0 flex-1"
              className="md:min-h-11"
              error={
                place === null && projects !== null
                  ? "정해 둔 곳을 지금 쓸 수 없습니다. 찾을 곳을 고르세요."
                  : undefined
              }
              value={place === null ? NONE : wanted}
              onChange={({ target }) => {
                setPicked(target.value);
              }}
              options={[
                ...(place === null
                  ? [
                      {
                        value: NONE,
                        label:
                          projects === null ? "목록을 읽는 중" : "고르세요",
                      },
                    ]
                  : []),
                ...(whole ? [{ value: ALL, label: "전체" }] : []),
                ...names.map((one) => ({
                  value: valueOf(one),
                  label: plainLine(one),
                })),
              ]}
            />
            <FieldInput
              ref={dayField}
              label="시점"
              error={
                dayWrong ? "날짜를 끝까지 적거나 모두 지우세요." : undefined
              }
              hint="고르면 그날 끝까지의 문서에서만 찾습니다."
              type="date"
              value={day}
              autoComplete="off"
              fieldClassName="min-w-0 flex-1"
              className="md:min-h-11"
              onChange={({ target }) => {
                setDay(target.value);
                setDayWrong(false);
              }}
            />
            <ActionButton
              type="submit"
              size="lg"
              disabled={place === null || text.trim() === ""}
            >
              찾기
            </ActionButton>
          </div>
        </form>
        {projects !== null && "code" in projects && (
          <Refused
            title="프로젝트 목록을 읽지 못했습니다"
            code={projects.code}
            openSettings={openSettings}
          />
        )}
        <output className={QUIET}>
          {now && (now.answer === null ? "찾는 중입니다: " : "찾은 질문: ")}
          {now && describe(now.ask)}
        </output>
        {now?.answer && "code" in now.answer && (
          <Refused
            title="찾지 못했습니다"
            code={now.answer.code}
            openSettings={openSettings}
          />
        )}
        {now?.answer && "found" in now.answer && (
          <>
            {changed && (
              <p className={QUIET}>
                지금 적힌 질문이나 찾을 곳이 찾은 것과 다릅니다. 답을 받으려면
                다시 찾으세요.
              </p>
            )}
            <div hidden={changed}>
              <AnswerPanel
                key={now.number}
                ask={now.ask}
                month={
                  month?.from === address
                    ? month
                    : { models: null, failed: false }
                }
                readMonth={readMonth}
                open={open}
                openSettings={openSettings}
              />
            </div>
            <Results found={now.answer.found} open={open} />
          </>
        )}
      </div>
      {beside && (
        <EvidencePanel
          key={evidence.time}
          address={evidence.address}
          close={close}
          openDocument={openDocument}
          openSettings={openSettings}
        />
      )}
    </div>
  );
  return (
    <div hidden={!shown}>
      {canSend && !reading && (
        <nav
          aria-label="위키 화면"
          className="mx-auto mb-6 flex max-w-4xl gap-2"
        >
          {(
            [
              ["find", "찾기 화면"],
              ["send", "보내기"],
            ] as const
          ).map(([to, name]) => {
            const here = sends === (to === "send");
            return (
              <ActionButton
                key={to}
                variant={here ? "secondary" : "ghost"}
                size="lg"
                aria-current={here ? "page" : undefined}
                onClick={() => {
                  setView(to);
                }}
              >
                {name}
              </ActionButton>
            );
          })}
        </nav>
      )}
      {form}
      {canSend && (
        <div hidden={reading || !sends} className="mx-auto max-w-4xl">
          <SendPanel
            shown={shown && sends && !reading}
            address={address}
            start={start}
            canRead={canRead}
            heading={sendHeading}
            openDocument={openDocument}
            openSettings={openSettings}
          />
        </div>
      )}
      {spot && (
        <div className="mx-auto max-w-7xl">
          <DocumentView
            key={spots.length}
            spot={spot}
            backTo={
              spots.length > 1
                ? "앞 문서로"
                : sends
                  ? "보낸 자료로"
                  : "검색으로"
            }
            back={() => {
              setTrail({ from: address, spots: spots.slice(0, -1) });
            }}
            open={(next) => {
              setTrail({ from: address, spots: [...spots, next] });
            }}
            openSettings={openSettings}
          />
        </div>
      )}
    </div>
  );
}

const describe = ({ text, project, day }: Ask) =>
  [
    `‘${plainLine(text)}’`,
    project === ALL ? "전체" : plainLine(project.project),
    day !== null && `${day}까지`,
  ]
    .filter(Boolean)
    .join(" · ");

function Results({ found, open }: { found: Found; open: OpenEvidence }) {
  const { pages } = found.knowledge;
  return (
    <>
      {searchNotices(found).map((notice) => (
        <FeedbackBanner key={notice.title} {...notice} />
      ))}
      {pages.length > 0 && (
        <section aria-labelledby="knowledge" className="space-y-3">
          <h2
            id="knowledge"
            className="font-heading text-lg font-semibold text-ink"
          >
            지식 페이지
          </h2>
          <ul className="space-y-3">
            {pages.map((page) => (
              <li key={page.page} className={CARD}>
                <h3 className="font-semibold wrap-anywhere text-ink">
                  {plainLine(page.title)}
                </h3>
                <p className="wrap-anywhere text-ink">
                  {plain(page.claim)}
                  {page.claim_cut && "…"}
                </p>
                <div className="flex flex-wrap items-center gap-2">
                  <StatusBadge tone={STANDING[page.standing].tone}>
                    {STANDING[page.standing].text}
                  </StatusBadge>
                  <p className={QUIET}>
                    {`${plainLine(page.project)} · ${moment(page.approved_at)} 승인`}
                  </p>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}
      {found.results.length > 0 && (
        <section aria-labelledby="documents" className="space-y-3">
          <h2
            id="documents"
            className="font-heading text-lg font-semibold text-ink"
          >
            원본 문서
          </h2>
          <ul className="space-y-3">
            {found.results.map((one) => (
              <li key={one.evidence} className={CARD}>
                <EvidenceButton address={one.evidence} open={open}>
                  {plainLine(one.heading === "" ? one.path : one.heading)}
                </EvidenceButton>
                <p className={`wrap-anywhere ${QUIET}`}>
                  {`${plainLine(one.project)} · ${plainLine(one.repository)} · ${plainLine(one.path)} ${one.first_line}–${one.last_line}행`}
                </p>
                <p className="line-clamp-4 text-sm wrap-anywhere whitespace-pre-wrap text-ink-secondary">
                  {plain(one.text)}
                  {one.text_cut && "…"}
                </p>
              </li>
            ))}
          </ul>
        </section>
      )}
      {pages.length === 0 && found.results.length === 0 && (
        <EmptyStatePanel title="보여 줄 결과가 없습니다" titleAs="h2" />
      )}
    </>
  );
}
