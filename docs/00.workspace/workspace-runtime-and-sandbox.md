---
doc_id: "WS-RUNTIME-SANDBOX-0001"
title: "3대 워크스페이스 런타임 폴더 및 4계층 AI Agent 샌드박스 거버넌스"
version: "1.0.0"
type: "governance/rule"
status: "active"
language: "ko"
owner: "Governance Architect"
created_at: "2027-01-03"
updated_at: "2027-01-03"
artifact_id: "WS-ENV-0003"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
---
# 3대 워크스페이스 런타임 폴더 및 4계층 AI Agent 샌드박스 거버넌스

## 1. 목적 및 책임 분리 (`docs/00.workspace/` vs `.agents/`)

이 문서는 레거시 `.workspace/` 폴더를 완전 폐지하고, **`hy-home.receiver`** 저장소에서 Antigravity·Claude Code·OpenAI Codex 3사 AI 에이전트가 공통으로 따르는 **3대 런타임 폴더(`.workspace-tmp`, `.workspace-memory`, `.workspace-sessions`)**, **`request-brief` 계약**, **`.worktrees/` 최상위 루트 바인딩**, **4계층 AI Agent 샌드박스**의 단일 진실 공급원(SSOT)을 정의합니다.

- `docs/00.workspace/`는 사람이 읽고 승인하는 헌법적 거버넌스·아키텍처·보안·샌드박스 정책의 정본입니다.
- `.agents/`와 `scripts/`는 이 문서의 규칙을 LLM 판단에 맡기지 않고 **100% 네이티브 Node 26 ESM(`.mjs`) + Rust 결정론적 코드**로 강제하는 실행 하네스입니다.
- AI Agent 설정 디렉토리는 `.agents/`, `.claude/`, `.codex/` 3종으로, 지침 진입 파일은 `AGENTS.md`·`CLAUDE.md` 2종으로 엄격히 제한합니다(`.agent/`, `.gemini/`, `.workspace/`, `docs/02.architecture/`, `GEMINI.md` 등은 `exit 2`로 차단).

---

## 2. 최상위 공통 루트 바인딩 (`#13`) 및 크래시 복구 (`#20`)

- 모든 작업 단위 및 병렬 `tasks.md` 구현은 `.worktrees/<worktree-id>`에서 격리 수행합니다.
- 모든 런타임 훅(`scripts/hooks/*.mjs`), 워크트리 매니저(`scripts/worktree-runner.mjs`), 샌드박스 러너(`scripts/sandbox-runner.mjs`)는 `scripts/lib/runtime-root.mjs`의 `resolveCanonicalRoot()`(`git rev-parse --git-common-dir`)를 통해 어느 워크트리에서 실행되더라도 **최상위 공통 루트의 단일 `.workspace-memory/` 및 `.workspace-sessions/`**를 참조합니다.
- `SessionStart` 훅(`scripts/hooks/session-runtime.mjs`)은 매 세션 시작 시 `recoverRuntimeOnStart()`를 실행해 죽은 PID 잠금(`!isPidAlive(pid)`)·TTL 만료 잠금·손상된 JSON 상태·활성 잠금이 없는 고아 `.workspace-tmp/*` 디렉토리를 자동 회수합니다.

---

## 3. 3대 런타임 폴더 공통 정책 · 거버넌스 · 체계

### 3.1 `.workspace-tmp/` — 휘발성 임시 파일 폴더
- **목적**: 32KB 초과 도구 출력 오프로딩, 일회성 분석·패치 아티팩트, 주문형 샌드박스 실행 스크래치(`TMP`/`TEMP`).
- **규칙**: `.gitignore` 필수 등록. 작업 중 필요할 때만 `.workspace-tmp/{session-id}/` 하위에 생성하며 저장소 내 다른 경로에 임시 파일(`tmp_*`, `*.bak`, `* copy.*`) 생성을 금지합니다.
- **수명주기**: 작업 종료 시 `Stop` 훅(`scripts/hooks/stop-self-heal.mjs`) 및 `scripts/clean-workspace-tmp.mjs`가 활성 세션의 하위 폴더와 비어 있는 `.workspace-tmp/` 폴더 자체를 완전히 삭제합니다. `npm run verify:fast`는 잔존 `.workspace-tmp/`를 발견하면 `exit 2`로 차단합니다.

### 3.2 `.workspace-memory/` — 3사 공유 AI Agent 로컬 메모리 폴더 (`#1`, `#4`, `#9`)
- **목적**: Antigravity·Claude·Codex가 공통 스키마로 공유하는 로컬 메모리 저장소입니다(각 공급자 네이티브 자동 메모리는 비활성화).
- **9대 적용 범위 및 하위 구조**:
  1. `provider-native-memory-bridge` (`.agents/config/shared-memory-contract.json` 동기화 계약)
  2. `shared/` — 검증 후 승격된 공용 학습 사실
  3. `captures/` — 시크릿 마스킹(`redactSecrets`) 적용 세션 캡처(`.gitignore` 격리)
  4. `conversation-context` 검증 승격 게이트 (`curator` 역할 전용 RBAC)
  5. 레거시 `.workspace/**` 차단 및 이관 금지
  6. `diagnostics/` — 로컬 진단 및 스테일 메모리 격리(`diagnostics/stale-gc/`)
  7. `handoffs/` — 2,000토큰 이내 세션 인계 요약
  8. `facts/` — 검증된 불변 사실 및 공개 계약 매니페스트(`.workspace-memory/facts/contracts.json`)
  9. `Stage 90 evidence` — `docs/90.references/` 감사·평가 증적 포인터
- **근거 바인딩·부패 GC·원자적 쓰기 (`#1`)**: `promoteToSharedMemory()`는 `evidence_paths`의 실제 파일 SHA-256 해시(`evidence_hashes`)를 기록하고 temp-write-then-rename(`atomicWriteFileSync`)으로 저장합니다. `gcStaleMemory()`는 대상 파일 삭제 또는 해시 불일치 시 해당 기억을 자동 무효화해 `diagnostics/stale-gc/`로 격리합니다.

### 3.3 `.workspace-sessions/` — 세션 수명 · 재개 · 병렬 조정 폴더
- **목적**: 작업물·규칙과 런타임 세션 상태를 물리적으로 분리합니다(`.gitignore` 필수 등록).
- **핵심 기능 체계**:
  - **체크포인트 재개 (`state.json`)**: `saveSessionCheckpoint()` / `loadSessionCheckpoint()` 원자적 저장.
  - **역할별 RBAC**: `explorer`/`evaluator`(읽기 전용), `implementer`(워크스페이스 쓰기), `curator`(공유 메모리 승격).
  - **구조화 컴팩션 (`PreCompact`)**: 컨텍스트 ~80% 도달 시 초기 제약·확정 결정·미해결 버그·구현 세부·활성 `RB-{seq}.md` 참조를 `.workspace-sessions/{session-id}/compactions/`에 보존.
  - **동시성 및 병합 직렬화 잠금 (`locks/`)**: PID·TTL 기반 `acquireSessionLock()` 및 자율 병합 직렬화용 `merge-queue.lock.json` (`#16`).
  - **1:N `request-brief` (`briefs/RB-{seq}.md`)**: 무제한 질문 구체화로 목표·비목표·확정 기능·허용/금지 경로·결정론적 완료 기준·위험도(`Tier 0~3`)·4축 예산 상한을 기록.
  - **루프 단위 OTel 트레이싱 (`traces.jsonl`)**: `gen_ai.*` 스팬·지연·종료 코드·재시도 횟수 기록.

---

## 4. 4계층 AI Agent 샌드박스 거버넌스 및 규칙 (`§2.5`, `#2`, `#12`, `#15`, `#22`)

OWASP Top 10 for Agentic Applications (`ASI01`–`ASI10`) 및 NIST AI RMF에 근거하여 아래 4계층 샌드박스를 `scripts/sandbox-runner.mjs`와 `scripts/hooks/pre-tool-use.mjs`로 코드 강제합니다.

| 계층 | 통제 대상 | 결정론적 강제 메커니즘 | 장애 정책 (`#22`) |
| :--- | :--- | :--- | :--- |
| **Layer 1: Filesystem Boundary** | 쓰기 가능 경로를 활성 체크아웃(`.worktrees/<id>` 포함) 및 최상위 공통 루트의 3대 런타임 폴더로 한정 | `assertWorkspaceWriteScope()` + `pre-tool-use.mjs` (`..`, `~`, 시스템 경로, `.git/config`, `.env*`, `secrets/`, `*.pem`, `*.key`, `*credentials*`, 레거시 에이전트 경로 `exit 2` 차단) | **Fail-Closed** |
| **Layer 2: Network · Env(`Secret-Blind`) · Syntax Guard** | 실 시크릿 미노출(`#12`), 비인가 외부 유출 차단, 구문 우회 차단(`#2`), 비신뢰 오염 격리(`#15`) | `buildSecretBlindEnv()`(최소 허용 화이트리스트만 주입, `*TOKEN*`/`*SECRET*`/`*KEY*`/`*PASSWORD*` 제거), `detectDangerousShellSyntax()`(`curl\|sh`, `powershell -enc`, 인라인 파괴 스크립트, 외부 `curl -d` 유출 차단), `UNTRUSTED_TAINT_MODE=1` 쓰기·푸시 차단 | **Fail-Closed** |
| **Layer 3: On-Demand `Sandbox-as-a-Tool`** | 비신뢰 명령·격리 검증·마이그레이션 드라이런을 상시 컨테이너 지연 없이 필요 시점에만 격리 실행 | `node scripts/sandbox-runner.mjs exec -- <cmd>` (격리 `.workspace-tmp/{sid}/run-*` `TEMP`/`TMP` + `Secret-Blind` env + 타임아웃 + 종료 즉시 삭제; Linux `bwrap` 감지, Windows 제한 환경 + `.claude/settings.json` sandbox + `.codex/config.toml` `workspace-write`) | **Fail-Closed** |
| **Layer 4: Mandatory Self-Test (`sandbox:check`)** | 샌드박스 경계와 `Secret-Blind`가 실제 작동하는지 매 검증 시 증명 | `npm run sandbox:check` (`runSandboxSelfTest()`) — 루트 외부/홈/`.git/config`/`.env` 쓰기 거부(음성), 워크스페이스/`.env.example` 허용(양성), 가짜 시크릿 env 차단 및 `.workspace-tmp` 잔존 0건 검증. `npm run verify:fast` 필수 게이트로 통합 | **Fail-Closed (`exit 2`)** |

---

## 5. 자가 치유 · 보상 해킹 차단 (`#17`) · Provider 카나리 승격 (`#6`)

- **보안 `Fail-Closed` vs 편의 `Fail-Safe` (`#22`)**: `PreToolUse` 보안·샌드박스 훅 예외 시 즉시 차단하고, `PostToolUse` 포매팅 훅(`oxfmt`/`cargo fmt`)은 3초 타임아웃과 예외 포획 후 경고를 남기며 `Stop` 게이트에서 재검증합니다(`.agents/config/harness-routing.json` `hook_policy`).
- **진동 중단 및 보상 해킹 차단 (`#17`)**: `scripts/hooks/stop-self-heal.mjs`는 동일 실패 SHA-256 지문이 2회 반복되면 루프를 중단하고 상위 모델 티어로 승격(`fast → implementation → planning → frontier`)하며, `inspectDiffForTampering()`으로 `.skip`/`.only`/`#[ignore]`/`oxlint-disable`/`eslint-disable`/`@ts-ignore`/`#[allow(clippy::...)]` 추가를 감지하면 즉시 중단합니다.
- **Provider 최신 모델·지침 카나리 승격 (`#6`)**: 모델 및 지침 변경은 `npm run eval:run`(회귀 Eval) 단일 변수 비교 통과 후에만 `.agents/config/harness-routing.json`에 승격하며, 상위 모델 세대에서 불필요해진 과잉 제약은 `De-scaffolding`으로 제거합니다.

## 6. 관련 거버넌스 및 검증

- 검증 명령: `npm run verify:fast`, `npm run sandbox:check`, `npm run test:harness`, `npm run eval:run`, `npm run manifest:check`
- 관련 문서: [Approval Boundaries](./04.quality/0001-approval-boundaries.md), [Agent Environment](./05.environment/0001-agent-environment.md), [Data Handling](./04.quality/0002-data-handling.md), [Root AGENTS](../../AGENTS.md)
