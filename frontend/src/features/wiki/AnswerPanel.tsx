import {
  ActionButton,
  FeedbackBanner,
  FieldSelect,
} from "@buenhyden/design-system";
import { useEffect, useState } from "react";
import { codeOf } from "../../lib/app";
import {
  type Answer,
  answer,
  type Ask,
  type Choice,
  type Models,
} from "../../lib/wiki";
import {
  CARD,
  EvidenceButton,
  type OpenEvidence,
  QUIET,
  Refused,
} from "./parts";
import {
  answerNotice,
  dollars,
  isCompany,
  leaving,
  NAMES,
  plain,
  plainLine,
} from "./words";

/** The app sent nothing: the choice and the answer that is there stay. */
const NOT_ASKED = ["CANCELLED", "ASKING", "ANSWERING"];

/** What other companies offer and cost this month. */
export interface Month {
  models: Models | null;
  /** Whether the newest read failed. What was read before stays. */
  failed: boolean;
}

/** Asks for an answer to what was searched. Each question begins with the own model. */
export function AnswerPanel({
  ask,
  month: { models: month, failed },
  readMonth,
  open,
  openSettings,
}: {
  ask: Ask;
  month: Month;
  readMonth: () => Promise<void>;
  open: OpenEvidence;
  openSettings: () => void;
}) {
  const [choice, setChoice] = useState<Choice>("local");
  const [made, setMade] = useState<{ answer: Answer; by: Choice } | null>(null);
  const [wrong, setWrong] = useState<string | null>(null);
  const [asking, setAsking] = useState(false);
  // Other companies are not asked about a time before: an older version may hold what
  // was taken out of it on purpose.
  const outside = ask.day === null;
  useEffect(() => {
    if (outside) void readMonth();
  }, [outside, readMonth]);

  const run = async () => {
    setAsking(true);
    setWrong(null);
    try {
      setMade({ answer: await answer(ask, choice), by: choice });
    } catch (error) {
      const code = codeOf(error);
      setAsking(false);
      if (code !== "CANCELLED") setWrong(code);
      if (NOT_ASKED.includes(code)) return;
      setMade(null);
    }
    setAsking(false);
    // One choice is good for one question.
    setChoice("local");
    // It may have cost something even when no answer came.
    if (outside) await readMonth();
  };

  const offered = outside
    ? month?.models.filter(({ company }) => isCompany(company))
    : [];
  return (
    <section aria-labelledby="answer" className={CARD}>
      <h2 id="answer" className="font-heading text-lg font-semibold text-ink">
        답 찾기
      </h2>
      <p className={QUIET}>
        모델이 문서에서 답이 되는 부분을 골라 그대로 보여 줍니다.
        {!outside && " 시점을 고른 질문은 내 모델만 답합니다."}
      </p>
      {choice !== "local" && <FeedbackBanner {...leaving(choice)} />}
      <div className="flex flex-wrap items-end gap-3">
        {offered && offered.length > 0 && (
          <FieldSelect
            label="답을 찾을 모델"
            fieldClassName="min-w-0 flex-1"
            className="md:min-h-11"
            value={choice}
            disabled={asking}
            onChange={({ target }) => {
              setChoice(isCompany(target.value) ? target.value : "local");
            }}
            options={[
              { value: "local", label: NAMES.local },
              ...offered.map(({ company, model }) => ({
                value: company,
                label: `${isCompany(company) ? NAMES[company] : ""} · ${plainLine(model)}`,
              })),
            ]}
          />
        )}
        <ActionButton size="lg" disabled={asking} onClick={() => void run()}>
          {choice === "local" ? "답 찾기" : "보내고 답 찾기"}
        </ActionButton>
      </div>
      {outside && failed && (
        <p className={QUIET}>
          다른 회사의 모델과 이번 달 비용을 읽지 못했습니다.
        </p>
      )}
      {outside &&
        month !== null &&
        month.spent_usd !== null &&
        month.limit_usd !== null && (
          <p className={QUIET}>
            {`이번 달 다른 회사의 모델 비용 ${dollars(month.spent_usd)} / 상한 ${dollars(month.limit_usd)}`}
          </p>
        )}
      <div aria-live="polite" className="flex flex-col gap-3">
        {asking && <p className={QUIET}>답을 찾는 중입니다.</p>}
        {wrong !== null && (
          <Refused
            title="답을 받지 못했습니다"
            code={wrong}
            openSettings={openSettings}
          />
        )}
        {made && <Made {...made} open={open} />}
      </div>
    </section>
  );
}

function Made({
  answer,
  by,
  open,
}: {
  answer: Answer;
  by: Choice;
  open: OpenEvidence;
}) {
  const notice = answerNotice(answer, by);
  const places = new Map(answer.evidence.map((one) => [one.evidence, one]));
  return (
    <>
      {notice && <FeedbackBanner {...notice} />}
      {answer.excerpts.length > 0 && (
        <ol className="flex flex-col gap-4">
          {answer.excerpts.map((one, index) => {
            const place = places.get(one.evidence);
            return (
              // Two parts may be alike, and the list never changes.
              // oxlint-disable-next-line react/no-array-index-key
              <li key={index} className="flex flex-col gap-2">
                <pre className="font-mono text-sm wrap-anywhere whitespace-pre-wrap text-ink">
                  {one.table_head !== null && `${plain(one.table_head)}\n`}
                  {plain(one.text)}
                </pre>
                <EvidenceButton address={one.evidence} open={open}>
                  {`${plainLine(place?.path ?? "근거")} ${one.first_line}–${one.last_line}행`}
                </EvidenceButton>
                <p className={`wrap-anywhere ${QUIET}`}>
                  {[
                    place && plainLine(place.repository),
                    one.doubted === true && "질문에 맞는지 확신하지 못함",
                    one.doubted === null && "다시 확인하지 않음",
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                </p>
              </li>
            );
          })}
        </ol>
      )}
      <p className={`wrap-anywhere ${QUIET}`}>
        {[
          NAMES[by],
          plainLine(answer.model),
          !answer.generation.attempted && "모델에 묻지 않음",
          answer.cost_usd !== null &&
            `비용 ${answer.cost_is_most ? "최대 " : ""}${dollars(answer.cost_usd)}`,
        ]
          .filter(Boolean)
          .join(" · ")}
      </p>
    </>
  );
}
