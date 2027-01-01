/** What a sending came to, and what became of the material, in words for a person. */
import type { StatusBadgeTone } from "@buenhyden/design-system";
import type { Material, Refusal, Stop } from "../../lib/wiki";
import { type Notice, refused, warning } from "./words";

const CODES = new Map([
  ["DENIED", "이 토큰으로는 그 프로젝트에 보낼 수 없습니다."],
  ["INVALID", "쓸 수 없는 프로젝트 이름입니다."],
  ["SENDING", "앞의 것을 아직 보내는 중입니다. 끝난 뒤에 다시 보내세요."],
  ["FILE_NAME", "파일 이름이 너무 길거나 쓸 수 없는 글자가 있습니다."],
  ["FILE_TOO_LARGE", "20MB보다 큰 파일은 보낼 수 없습니다."],
  ["FILE_NOT_A_PDF", "PDF가 아닌 파일입니다."],
  ["FILE_UNREADABLE", "고른 파일을 읽지 못했습니다."],
  [
    "CONFIG_PATH",
    "네트워크나 링크에 있는 파일은 보낼 수 없습니다. 이 PC의 폴더로 옮긴 뒤 고르세요.",
  ],
  [
    "LINK_REFUSED",
    "보낼 수 없는 주소입니다. https로 시작하고 사용자 이름이 없는 2,048자까지의 주소를 적으세요.",
  ],
  [
    "SENT_UNKNOWN",
    "위키의 답을 받지 못했습니다. 앱은 다시 보내지 않습니다. 아래 목록에 있는지 확인하세요. 늦게 나타날 수 있으니 1~2분 뒤에 한 번 더 읽어 보세요.",
  ],

  ["SEND_DENIED", "위키가 이 프로젝트에 넣을 권한이 없다고 합니다."],
  ["SEND_NO_FOLDER", "위키에 이 프로젝트의 자료 폴더가 없습니다."],
  ["SEND_LIBRARY_FULL", "위키의 자료 폴더가 가득 찼습니다."],
  ["SEND_INTAKE_OFF", "위키가 지금 자료를 받지 않게 되어 있습니다."],
  ["SEND_BUSY", "위키가 바쁩니다. 잠시 뒤에 다시 보내세요."],
  ["SEND_NOT_A_PDF", "위키가 이 파일을 PDF로 보지 않습니다."],
  ["SEND_TOO_LARGE", "위키가 받는 크기를 넘었습니다."],
  ["SEND_TOO_SLOW", "보내는 것이 너무 느려 위키가 기다리기를 멈췄습니다."],
  ["SEND_NAME_NOT_ALLOWED", "위키가 이 파일 이름을 받지 않습니다."],
  ["SEND_LINK_NOT_ALLOWED", "위키가 이 주소를 받지 않습니다."],
  [
    "SEND_LINK_IS_PDF",
    "PDF의 주소입니다. 브라우저에서 내려받아 파일로 보내세요.",
  ],
  ["SEND_PAGE_NEEDS_LOGIN", "로그인해야 볼 수 있는 페이지입니다."],
  ["SEND_PAGE_BLOCKED", "그 사이트가 위키의 읽기를 막습니다."],
  ["SEND_PAGE_EMPTY", "페이지에 읽을 글이 없습니다."],
  ["SEND_PAGE_UNREADABLE", "위키가 페이지의 글을 읽어 내지 못했습니다."],
  ["SEND_PAGE_NOT_FOUND", "그 주소에 페이지가 없습니다."],
  [
    "SEND_PAGE_BUSY",
    "그 사이트가 지금 답하지 않습니다. 잠시 뒤에 다시 보내세요.",
  ],
  [
    "SEND_READER_UNAVAILABLE",
    "위키의 페이지를 읽는 기능을 지금 쓸 수 없습니다. 잠시 뒤에 다시 보내세요.",
  ],
]);

export const explainSending = (code: string): string =>
  CODES.get(code) ?? refused(code);

export function sendNotice(code: string): Notice {
  const text = `${explainSending(code)} (${code})`;
  // An unexpected end tells nothing about how far the sending came.
  if (code === "SENT_UNKNOWN" || code === "UNEXPECTED")
    return warning("보냈는지 알 수 없습니다", text);
  return {
    statusLabel: "오류",
    tone: "danger",
    title: code.startsWith("SEND_")
      ? "위키가 보관하지 않았습니다"
      : "보내지 않았습니다",
    description: text,
  };
}

export const STATE: Record<
  Material["state"],
  { text: string; tone: StatusBadgeTone }
> = {
  WAITING: { text: "기다리는 중", tone: "neutral" },
  SEARCHABLE: { text: "찾을 수 있음", tone: "success" },
  REFUSED: { text: "거절됨", tone: "danger" },
  UNKNOWN: { text: "상태를 알 수 없음", tone: "warning" },
};

const REASONS: Record<Refusal, string> = {
  NO_TEXT: "글이 없는 PDF입니다. 글자를 알아본 판을 보내세요.",
  PAGES_WITHOUT_TEXT: "글이 없는 쪽이 있습니다.",
  ENCRYPTED: "암호가 걸린 PDF입니다.",
  UNREADABLE: "위키가 파일을 읽지 못했습니다.",
  TOO_COMPLEX: "너무 복잡해서 읽기를 멈췄습니다.",
  MATERIAL_TOO_LARGE: "글이 너무 많습니다.",
  SENSITIVE_CONTENT: "비밀 값으로 보이는 글이 있어 받지 않았습니다.",
  UNKNOWN: "이 앱이 모르는 까닭입니다.",
};
export const reasonOf = (reason: Refusal): string => REASONS[reason];

const STOPS: Record<Stop, string> = {
  FOLDER_SHRANK: "폴더의 자료가 갑자기 줄었습니다.",
  FOLDER_WAS_MISSING: "폴더가 없어진 적이 있습니다.",
  SOURCE_TOO_LARGE: "폴더의 자료가 너무 많습니다.",
  UNKNOWN: "이 앱이 모르는 까닭입니다.",
};
export const stopNotice = (stop: Stop): Notice =>
  warning(
    "수집이 멈춰 있습니다",
    `위키 관리자가 확인해야 합니다. ${STOPS[stop]}`,
  );
