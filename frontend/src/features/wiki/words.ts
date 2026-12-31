/** What the wiki says, in words for a person. */
import type { FeedbackTone, StatusBadgeTone } from "@buenhyden/design-system";
import type {
  Answer,
  Choice,
  Company,
  Found,
  Gaps,
  Standing,
} from "../../lib/wiki";
import { explain } from "../../lib/words";

// First what may stay: line ends, tabs, and the two signs that join or color a picture.
// Then, as a group, all that Unicode calls invisible, formatting, control or
// a space other than the usual one.
const HIDDEN =
  /\r(?=\n)|[\n\t]|(?<=[\p{Extended_Pictographic}\p{Emoji_Modifier}\uFE0F])\u200D(?=\p{Extended_Pictographic})|(?<=\p{Extended_Pictographic})\uFE0F|((?! )[\p{Default_Ignorable_Code_Point}\p{Cf}\p{Cc}\p{Z}\u2800])/gu;

/** Text of others, where every sign that cannot be seen is written out. */
export const plain = (text: string): string =>
  text.replace(HIDDEN, (sign, hidden: string | undefined) =>
    hidden === undefined
      ? sign
      : `[U+${(hidden.codePointAt(0) ?? 0).toString(16).toUpperCase().padStart(4, "0")}]`,
  );

/** The same for a text of one line: a name, a title or a path. */
export const plainLine = (text: string): string =>
  plain(text)
    .replace(
      /[\r\n\t]/g,
      (sign) =>
        `[U+${sign.charCodeAt(0).toString(16).toUpperCase().padStart(4, "0")}]`,
    )
    // A space at an end makes another path but cannot be seen.
    .replace(/^ | $/g, "[U+0020]");

const MOMENT = new Intl.DateTimeFormat("ko-KR", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "Asia/Seoul",
});

export function moment(iso: string): string {
  const time = new Date(iso);
  return Number.isNaN(time.getTime()) ? "알 수 없는 때" : MOMENT.format(time);
}

export interface Notice {
  statusLabel: string;
  tone: FeedbackTone;
  title: string;
  description: string;
}

const REFUSED = new Map([
  ["WIKI_OFF", "위키 읽기가 꺼져 있습니다. 설정에서 켜세요."],
  ["WIKI_SETTINGS", "위키 설정이 비어 있거나 잘못되었습니다."],
  ["UNAUTHENTICATED", "위키가 토큰을 받지 않습니다. 토큰을 확인하세요."],
  ["DENIED", "이 토큰에는 읽을 권한이 없습니다."],
  ["ORIGIN_DENIED", "위키가 이 PC에서 온 요청을 받지 않습니다."],
  [
    "AUTH_UNCONFIGURED",
    "위키의 로그인 설정이 끝나지 않았습니다. 위키의 관리자에게 알리세요.",
  ],
  ["AUTH_UNAVAILABLE", "위키가 토큰을 확인하는 서버에 연결하지 못했습니다."],
  ["NOT_FOUND", "없는 자료이거나 읽을 권한이 없습니다."],
  ["BUSY", "위키에 요청이 많습니다. 잠시 뒤에 다시 하세요."],
  ["UNAVAILABLE", "위키가 지금 자료를 읽지 못합니다. 잠시 뒤에 다시 하세요."],
  [
    "RECOVERY_UNCERTAIN",
    "위키가 복원 상태를 확인할 때까지 닫혀 있습니다. 위키의 관리자가 확인해야 합니다.",
  ],
  ["CONTRACT", "앱과 위키의 판이 맞지 않아 받은 내용을 보이지 않습니다."],
  ["ANSWERS_OFF", "위키의 답변 기능이 꺼져 있습니다."],
  ["EXTERNAL_OFF", "이 회사의 모델은 지금 쓸 수 없습니다."],
  ["ANSWERING", "앞의 답을 아직 기다리는 중입니다. 끝난 뒤에 다시 물으세요."],
  ["ASKING", "Windows 확인 창이 이미 열려 있습니다. 그 창에 먼저 답하세요."],
  ["OPENING", "앞서 누른 자료를 여는 중입니다."],
  ["NO_SOURCE", "GitHub에서 열 수 없는 자료입니다."],
  ["LINK_REFUSED", "앱이 열지 않는 주소입니다."],
  ["NO_PLACE", "이 글에서 링크가 가리키는 자리를 찾지 못했습니다."],
  ["NO_NEIGHBOR", "이 링크의 문서는 위키에 없습니다."],
  ["BROWSER", "기본 브라우저를 열지 못했습니다."],
  ["INVALID", "보낼 수 없는 값입니다. 질문은 200자까지이고 한 줄로 적습니다."],
  ["UNEXPECTED", "위키나 앱이 예상하지 못한 답을 보냈습니다."],
]);

export const refused = (code: string): string =>
  REFUSED.get(code) ?? explain(code);

/** The refusals that a person can repair in the settings. */
export const inSettings = (code: string): boolean =>
  ["WIKI_OFF", "WIKI_SETTINGS", "UNAUTHENTICATED", "DENIED", "TLS"].includes(
    code,
  );

export const STANDING: Record<
  Standing,
  { text: string; tone: StatusBadgeTone }
> = {
  SUPPORTED: { text: "근거 있음", tone: "success" },
  DISPUTED: { text: "반대 근거 있음", tone: "warning" },
  UNSUPPORTED: { text: "근거 없음", tone: "danger" },
  UNKNOWN: { text: "근거의 상태를 알 수 없음", tone: "neutral" },
};

const GAP: Record<Gaps["gaps"][number]["reason"], string> = {
  NOT_COLLECTED: "아직 수집하지 않음",
  BEHIND: "최신 판본이 아님",
  NOT_OBSERVED_YET: "그 시점의 자료가 없음",
  NOT_EMBEDDED: "의미 검색 준비가 덜 됨",
  UNKNOWN: "이유를 알 수 없음",
};

/** Which sources were left out, and why. */
export function gapsOf(found: Gaps): string {
  const names = new Map(found.sources.map((s) => [s.source, s.repository]));
  return found.gaps
    .map(
      ({ source, reason }) =>
        `${plainLine(names.get(source) ?? "원천")}: ${GAP[reason]}`,
    )
    .join(", ");
}

const info = (title: string, description: string): Notice => ({
  statusLabel: "안내",
  tone: "info",
  title,
  description,
});
export const warning = (title: string, description: string): Notice => ({
  statusLabel: "주의",
  tone: "warning",
  title,
  description,
});

/** What a reader must know about a search before relying on it. */
export function searchNotices(found: Found): Notice[] {
  const { status, meaning, knowledge, time_scope } = found;
  const said: Notice[] = [];
  if (status === "NO_EVIDENCE" && knowledge.pages.length === 0)
    said.push(
      info(
        "맞는 근거를 찾지 못했습니다",
        "다른 낱말이나 제품 이름으로 찾아 보세요.",
      ),
    );
  if (status === "WEAK_EVIDENCE")
    said.push(
      warning(
        "질문과 거리가 먼 결과입니다",
        "답이 없는 질문일 수 있습니다. 원문을 읽고 판단하세요.",
      ),
    );
  if (status === "TIME_SCOPE_UNRESOLVED")
    said.push(
      warning(
        "질문의 시점을 정하지 못했습니다",
        "오늘이나 지난 날짜를 고르세요.",
      ),
    );
  if ([status, meaning, knowledge.meaning].includes("UNKNOWN"))
    said.push(
      warning(
        "이 앱이 모르는 상태가 있습니다",
        "위키가 앱보다 새 판일 수 있습니다. 원문을 읽고 판단하세요.",
      ),
    );
  if (time_scope.resolved !== null)
    said.push(
      info(
        `${moment(time_scope.resolved)}까지 위키가 본 내용입니다`,
        "그날 원본에 있었더라도 위키가 아직 읽지 않은 것은 없습니다. 지식 페이지는 지금 것만 있어 찾지 않습니다.",
      ),
    );
  if (meaning === "UNAVAILABLE")
    said.push(
      warning(
        "단어로만 찾았습니다",
        "뜻으로 찾는 기능이 지금 답하지 않습니다. 잠시 뒤에 다시 찾으면 결과가 달라질 수 있습니다.",
      ),
    );
  if (meaning === "OFF")
    said.push(
      info("단어로만 찾았습니다", "위키의 뜻으로 찾는 기능이 꺼져 있습니다."),
    );
  if (found.gaps.length > 0)
    said.push(info("빠진 자료가 있습니다", gapsOf(found)));
  else if (!found.complete && meaning !== "UNAVAILABLE")
    said.push(
      info("모든 자료를 비교하지는 못했습니다", "더 있을 수 있습니다."),
    );
  if (
    !knowledge.complete &&
    knowledge.meaning !== "NOT_ASKED" &&
    meaning !== "UNAVAILABLE"
  )
    said.push(
      info(
        "지식 페이지를 모두 비교하지는 못했습니다",
        "맞는 페이지가 더 있을 수 있습니다.",
      ),
    );
  return said;
}

export const NAMES: Record<Choice, string> = {
  local: "내 모델",
  anthropic: "Claude (Anthropic)",
  openai: "OpenAI",
  google: "Gemini (Google)",
};

export const isCompany = (name: string): name is Company =>
  name !== "local" && Object.hasOwn(NAMES, name);

// As the companies said on 2026-12-31: privacy.claude.com (article 7996866), the guide "Your data"
// of OpenAI, and the usage policies of the Gemini API.
const KEPT: Record<Company, string> = {
  anthropic: "Anthropic은 보통 30일 안에 지운다고 적고 있습니다.",
  openai: "OpenAI는 악용 감시용으로 최대 30일 보관한다고 적고 있습니다.",
  google: "Google은 악용 감시용으로 55일 보관한다고 적고 있습니다.",
};

/** What leaves for a company. Whoever chooses it has to see this first. */
export const leaving = (choice: Company): Notice =>
  warning(
    `적은 질문도 함께 갑니다: ${NAMES[choice]}`,
    `질문과, 공개로 등록한 자료에서만 찾은 부분을 보냅니다. 비공개 내용을 질문에 적지 마세요. ${KEPT[choice]} 보내기 전에 Windows 창에서 한 번 더 묻습니다.`,
  );

const ENDS: Record<Exclude<Answer["status"], "ANSWERED">, [string, string]> = {
  NO_EVIDENCE: [
    "답이 되는 근거를 찾지 못했습니다",
    "아래 검색 결과를 직접 확인하세요.",
  ],
  ANSWER_REJECTED: [
    "찾은 부분이 질문에 맞는지 확신하지 못했습니다",
    "아래 검색 결과를 직접 확인하세요.",
  ],
  TIME_SCOPE_UNRESOLVED: [
    "질문의 시점을 정하지 못했습니다",
    "오늘이나 지난 날짜를 고르세요.",
  ],
  MODEL_UNAVAILABLE: [
    "모델이 지금 답하지 않습니다",
    "내 모델이 꺼져 있으면 다른 회사의 모델도 쓰지 않습니다.",
  ],
  GENERATION_ERROR: [
    "모델의 답을 쓸 수 없습니다",
    "답이 잘렸거나 정한 형식이 아닙니다.",
  ],
  EXTERNAL_LIMIT: [
    "이번 달 비용 상한에 닿아 보내지 않았습니다",
    "다음 달에 다시 쓸 수 있습니다. 내 모델은 지금도 쓸 수 있습니다.",
  ],
  UNKNOWN: [
    "이 앱이 모르는 답의 상태입니다",
    "위키가 앱보다 새 판일 수 있습니다. 아래 검색 결과를 직접 확인하세요.",
  ],
};

/** What a reader must know about an answer before relying on it. */
export function answerNotice(answer: Answer, asked: Choice): Notice | null {
  if (answer.status === "ANSWERED")
    return asked === "local" &&
      answer.excerpts.every(({ doubted }) => doubted !== null)
      ? null
      : warning(
          "다시 확인하지 않은 답입니다",
          "모델이 고른 부분을 그대로 보여 줍니다. 근거를 열어 확인하세요.",
        );
  const [title, hint] = ENDS[answer.status];
  const said = [hint];
  if (asked !== "local" && answer.status === "NO_EVIDENCE")
    said.unshift("공개된 자료에서만 찾았습니다.");
  if (answer.gaps.length > 0) said.push(`빠진 자료 - ${gapsOf(answer)}`);
  return info(title, said.join(" "));
}

export function dollars(amount: number): string {
  if (amount > 0 && amount < 0.0001) return "$0.0001 미만";
  return `$${Number(amount.toFixed(4))}`;
}
