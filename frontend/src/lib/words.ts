/** What the codes and the names of the settings mean to a person. */
const CODES = new Map([
  ["ALREADY_RUNNING", "이미 받는 중입니다."],
  ["NOT_READY", "아직 받을 준비가 되지 않았습니다. 설정을 확인하세요."],
  ["UNEXPECTED", "예상하지 못한 오류입니다. 되풀이되면 로그를 확인하세요."],

  ["SAVING", "앞선 저장이 아직 끝나지 않았습니다. 잠시 뒤에 다시 저장하세요."],
  [
    "ADDRESS_REFUSED",
    "새 서버 주소를 확인하지 않았거나 주소가 너무 깁니다. 이전 설정이 그대로 있습니다.",
  ],
  ["PATH", "이 앱이 쓸 수 없는 이름의 경로입니다. 다른 곳을 고르세요."],
  ["IMPORT_FILE", "고른 파일을 읽지 못했습니다."],
  ["IMPORT_INVALID", "고른 파일이 이전 설정 파일의 형식이 아닙니다."],
  ["AUTOSTART", "Windows의 시작 등록을 바꾸지 못했습니다."],

  ["SETTINGS_DAMAGED", "설정 파일의 형식이 잘못되었습니다."],
  ["SETTINGS_FILE", "설정 파일을 읽거나 쓰지 못했습니다."],
  ["CONFIG_INVALID", "값이 비어 있거나 허용되는 값이 아닙니다."],
  ["CONFIG_PATH", "쓸 수 없는 경로입니다."],
  ["CONFIG_TOKEN", "토큰의 형식이 잘못되었습니다."],
  [
    "CONFIG_URL",
    "쓸 수 없는 주소입니다. https로 시작하고, Gateway와 위키 주소에는 경로가 없어야 합니다.",
  ],
  ["CONFIG_PROJECT", "프로젝트 이름으로 쓸 수 없는 값입니다."],
  ["TOKEN_MISSING", "토큰이 없습니다."],
  ["TOKEN_STORE", "Windows 자격 증명 저장소를 이용하지 못했습니다."],
  ["UNSAFE_PATH", "링크가 있거나 허용되지 않는 경로입니다."],
  ["VAULT_MISSING", "Vault에서 자료 폴더를 찾지 못했습니다."],

  ["AUTH", "서버가 토큰을 거절했습니다. 토큰을 확인하세요."],
  ["OFFLINE", "서버에 연결하지 못했습니다."],
  ["TIMEOUT", "서버가 제한 시간 안에 답하지 않았습니다."],
  ["TLS", "서버의 인증서를 믿을 수 없습니다. CA 파일을 확인하세요."],
  ["SERVER", "서버에 오류가 났습니다."],
  ["RESTORE_HOLD", "서버가 복원 중이라 수신이 멈춰 있습니다."],
  ["TOO_LARGE", "서버의 답이 너무 큽니다."],
  ["INVALID_RESPONSE", "서버의 답을 읽을 수 없습니다."],
  ["UNEXPECTED_STATUS", "서버가 예상하지 못한 답을 보냈습니다."],
  ["FILESYSTEM", "파일을 읽거나 쓰지 못했습니다."],
  ["STAGING_OTHER_VOLUME", "임시 폴더가 Vault와 다른 드라이브에 있습니다."],

  ["INVALID_EXPORT", "보고서의 형식이 잘못되었습니다."],
  ["UNKNOWN_BUNDLE", "설정에 없는 묶음의 보고서입니다."],
  ["HASH_MISMATCH", "보고서의 내용이 전송 중에 달라졌습니다."],
  ["PARSE_FAILED", "보고서의 출처를 읽지 못해 다시 기다립니다."],
  ["BUNDLE_MISSING", "Vault에 묶음의 폴더가 없습니다."],
  ["FIRST_RUN_MISSING", "앞선 보고서의 노트가 아직 없습니다."],
  ["NOTE_EXISTS", "같은 이름의 다른 노트가 이미 있습니다."],
  ["NOTE_BUSY", "노트가 방금 바뀌어 다음에 다시 씁니다."],
  ["BLOCK_CHANGED", "노트의 보고서 부분을 사람이 고쳤습니다."],
  ["FRONTMATTER_CHANGED", "노트의 속성을 사람이 고쳐 더할 수 없습니다."],
  ["ROUND_MOVED", "이 보고서의 노트가 다른 자리에 기록되어 있습니다."],
  ["STATE_INVALID", "수신 기록 파일을 읽을 수 없습니다."],
]);

export const explain = (code: string): string =>
  CODES.get(code) ?? "알려지지 않은 오류입니다. 로그를 확인하세요.";

/** A run that ends with this code met the lock of another receiver, not a run of this app. */
export const explainRun = (code: string): string =>
  code === "ALREADY_RUNNING"
    ? "다른 수신기가 이 Vault를 쓰고 있거나 멈춘 수신기의 잠금 파일이 남아 있습니다."
    : explain(code);

const SETTINGS = new Map([
  ["gateway", "Gateway 주소"],
  ["read_token", "읽기 토큰"],
  ["ack_token", "수신 확인 토큰"],
  ["vault", "Vault 폴더"],
  ["staging", "임시 폴더"],
  ["state", "기록 폴더"],
  ["ca_file", "CA 파일"],
  ["backup_file", "백업 확인 파일"],
  ["bundles", "묶음"],
  ["timeout_seconds", "제한 시간"],
  ["signal_address", "신호 주소"],
  ["signal_token", "신호 토큰"],
  ["signal_service", "신호의 서비스 이름"],
  ["wiki_address", "위키 주소"],
  ["wiki_ca_file", "위키 CA 파일"],
  ["wiki_project", "처음 찾을 프로젝트"],
  ["wiki_token", "위키 읽기 토큰"],
  ["wiki_send_token", "위키 보내기 토큰"],
]);

export const nameOf = (setting: string): string =>
  SETTINGS.get(setting) ?? "그 밖의 설정";
