---
title: "메모리·세션과 런타임 상태"
version: "1.0.2"
type: "governance/workspace-architecture"
status: "active"
owner: "System Architect"
updated: "2026-12-30"
artifact_id: "WS-AD-0005"
scope: {"subject": "hy-home.receiver", "layer": "workspace"}
lifecycle: "active"
kind: "ws-architecture-description"
created: "2026-12-30"
---
# 메모리·세션과 런타임 상태

## Context and Boundaries

### System Boundary

이 뷰는 워크스페이스의 비공개 로컬 상태 영역인 공유 메모리 스토어, 세션 캡처 보관소, 예약 분석 파이프라인, 요청·질문·인계 조율 런타임 상태, 임시 작업 영역(`.workspace/**`)과 병렬 워크트리 임대의 구조와 데이터 흐름을 설명합니다. Platform Engineer, Ops Manager, Governance Architect와 Security Engineer가 읽습니다.

모든 영속 로컬 상태는 메인 워크트리의 Git 무시·소유자 전용 디렉터리인 `.workspace-memory/`에 단일 배치로 모이며, 연결된 Git 워크트리는 Git 공통 디렉터리를 거쳐 동일 스토어를 공유합니다. 독립된 클론은 별도의 워크스페이스 정체성과 빈 스토어를 가집니다. `.workspace/**`는 체크아웃별 일시적 작업·진단·미리보기 영역이며 영속 권한 근거가 아닙니다.

### Constraints

- 공유 메모리, 캡처 텍스트, 분석 후보와 임시 파일은 결코 정책, Task 상태, 승인, 인수 또는 검증 증거가 아닙니다([Memory and Context](../../../../.agents/governance/memory-and-context.md)).
- 자격 증명과 승인 목적이 없는 개인 데이터는 자르기 전, 최초 영속 기록 전에 가려지며 원문을 저장하지 않습니다([Data Handling](../../04.quality/0002-data-handling.md)).
- 공급자 네이티브 메모리(Claude, Codex)는 프로젝트 수준에서 비활성화하고 공용 로컬 메모리 스토어 하나를 사용합니다.
- 모델 호출이 수반되는 예약 분석과 외부 전송, 명시적 메모리 영구 삭제는 사용자의 승인이 필요합니다([Approval Boundaries](../../04.quality/0001-approval-boundaries.md)).
- `identity.json`도 스토어도 없는 미초기화(`uninitialized`) 워크스페이스는 프로젝트 접수의 명시적 초기화 전까지 쓰기를 거부하고 아무 파일도 생성하지 않습니다.

## Structure

런타임 상태 서브시스템은 세 개의 로컬 SQLite 스토어, 조율 런타임 디렉터리, 그리고 체크아웃별 임시·병렬 영역으로 구성됩니다.

1. **메인 워크트리 공유 상태 (`.workspace-memory/`)**:
   - `identity.json`: 워크스페이스 ID, 세대, 계약 판, 상태(`uninitialized`/`maintenance`/`fenced`/`verify_only`/`active`)와 시작 시각.
   - `memory.sqlite3`: 검토된 재사용 컨텍스트와 로컬 토큰 색인(롤백 저널 모드, 비교-후-교체 CAS 쓰기, 고정 백업 `backups/`).
   - `sessions.sqlite3` + `spool/`: 세 공급자 훅이 덧붙이는 가린 이벤트 스풀과 멱등 수집 보관소.
   - `analysis.sqlite3`: 예약 분석 실행 이력, 임대, 커서, 모델·결정적 개선 후보와 대기 승격 아웃박스.
   - `runtime/`: 요청 브리프(`native-brief/`), Task/요청 질문 원장(`tasks/`), 병렬 디스패치 패킷(`dispatch/`).
   - `locks/`, `logs/`, `tmp/`: 협력 잠금, 운영 로그와 스토어 작업 임시 공간.
2. **체크아웃별 임시 영역 (`.workspace/**`)**: 등록된 잎 폴더(`analysis`, `audit`, `dry-run`, `intelligence`, `previews`, `tmp/<task>/<session>/`, `diagnostics/{ci,hooks,validation}`)와 입력 패키지. 추적되는 `README.md`를 두지 않습니다.
3. **병렬 실행 워크트리 (`.worktrees/` 등)**: `scripts/harness/parallel-dispatch.py`가 경로 임대와 통합 검사를 조율하며, 공급자 CLI를 직접 실행하지 않습니다.

### Building Blocks

| 구성 요소 | 위치 | 책임과 소유자 |
| --- | --- | --- |
| 경로·세대·플랫폼 어댑터 | `scripts/lib/workspace_layout.py`, `scripts/lib/workspace_platform.py`, `scripts/harness/memory-migrate.py` | Git 공통 디렉터리 기준 단일 경로 해석, `dir_fd`/`O_NOFOLLOW`·`/proc/self/fd` 안전 열기, 세대 전환 마이그레이션 (Platform Engineer) |
| 공유 메모리 CLI | `scripts/harness/memory-store.py` | CAS 리비전 쓰기, 범위·자격 검증 조회, 토큰 색인 재구축, 검증 백업과 묘비 기반 영구 삭제 (Platform Engineer) |
| 세션 캡처·수집기 | `scripts/harness/session-capture.py`, `scripts/lib/capture_events.py`, `scripts/lib/antigravity_capture.py` | 비차단 훅 스풀 기록, 사전 가림, 멱등 수집, `complete`/`partial`/`unavailable` 판정, 30일 본문·90일 메타 만료와 세션 철회 (Platform Engineer) |
| 예약 분석·후보 검토기 | `scripts/harness/session-analysis.py`, `scripts/lib/session_analysis_support.py`, `scripts/lib/platform_scheduler.py` | 사용자 스케줄러(systemd/launchd/작업 스케줄러) 연동, 임대 기반 단일 실행, 모델·결정적 후보 생성, `decide --apply` 검토 적용과 `status --effects` 보고 (Platform Engineer / Ops Manager) |
| 병렬 디스패치·임시 정리 | `scripts/harness/parallel-dispatch.py`, `scripts/ws.sh` (`tmp new`/`tmp clean`), `scripts/harness/validate-handoff.py` | 경로 임대 기반 병렬 작업 조율, 소유 표식·잠금 기반 임시 폴더 생성·회수, 인계 패킷 검증 (Platform Engineer) |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 스풀 → 보관소 수집 | 공급자 캡처 훅 (`session-capture.py hook`) | 수집기 (`session-capture.py`) | 문서화된 훅 입력만 수용, 가림 후 16 KiB 상한 한 줄 추가, 훅 비차단 | 부분 줄은 조각 기록, 누락 턴은 `partial`/`unavailable`로 표시(추론 금지) |
| 보관소 → 분석 → 후보 | `sessions.sqlite3`, 실행 이벤트·원장·리뷰 행 | `session-analysis.py` | 시간대별 1회 실행, 입력 64 KiB·최대 3회 시도, 원인 추론은 `hypothesis: true` | 실패 시 커밋·세션 미차단, 다음 세션 시작 `notice`로 노출 |
| 후보 → 메모리/Task 승격 | 사용자의 `session-analysis.py decide --apply` | `memory-store.py` 또는 소유 Task | 검토된 후보 리비전과 아웃박스 고정 요청으로 1회 승격; 만료 후보 승격 거부 | 중단 시 아웃박스 재개로 중복·유실 방지 |
| 메모리 영구 삭제 | 승인된 `memory-store.py` 삭제 명령 | `memory.sqlite3`, `backups/`, `analysis.sqlite3` | 본문·색인·대기 승격·소유 백업 제거 후 내용 없는 묘비만 유지 | 정리 중단 시 보류 표시로 재시도·복구 부활 차단 |

## Runtime Behavior

### Normal Flow

1. **단방향 데이터 흐름**: 공급자 세션 훅이 가려진 이벤트를 `spool/`에 덧붙이면 수집기가 `sessions.sqlite3`에 멱등 저장합니다. 예약 스케줄러가 `analysis.sqlite3`의 임대를 획득해 새 이벤트와 운영 관측(중복 검사, 반복 실패, 반복 질문, 반복 리뷰 지적)을 분석해 개선 후보를 생성합니다. 사용자가 `decide --apply`로 검토·결정한 후보만 `memory.sqlite3` 또는 새 Task 범위로 진입합니다.
2. **메모리 읽기·쓰기**: 읽기는 현재 워크스페이스와 호출자의 Task 범위, 원본 파일의 현재 해시 자격을 확인하며, 철회·만료·충돌·변경된 항목은 구분된 사유와 함께 제외합니다. 쓰기는 기대 리비전·정규화 요청 다이제스트·멱등 키·할당량 검사를 하나의 원자적 트랜잭션으로 처리합니다.
3. **만료와 임시 정리**: 캡처 본문은 최초 관측 후 30일(메타데이터 90일, 본문 저장 한도 256 MiB), 분석 후보는 생성 90일·결정 30일·인용 원본 만료 중 가장 이른 시점에 만료됩니다. 임시 영역 아래 `tmp/<task>/<session>/`은 작업 종료 시 `ws.sh tmp clean --apply`로 소유 표식과 잠금을 확인한 뒤 제거합니다.

### Failure and Recovery

- **SQLite 롤백 저널**: WAL 재설정 결함이 남아 있는 호스트 SQLite 판을 피하기 위해 롤백 저널 모드를 유지하며, 쓰기 잠금 중에는 외부 호출이나 해시 계산을 수행하지 않습니다.
- **중단된 분석·승격 복구**: 강제 종료된 분석 실행은 버려진 상태(`abandoned`)로 탐지되어 다음 실행에서 입력을 재분석하며, 두 SQLite 파일 간 승격은 분석 스토어의 대기 아웃박스 상태로 멱등 재개합니다.
- **세대 전환과 백업**: 스키마 마이그레이션과 세대 전환은 `maintenance` → `fenced` → `verify_only` → `active` 순서로 진행하며, 검증 통과 전까지 이전 백업을 보존하고 구세대의 늦은 쓰기를 차단합니다. 단, 명시적 영구 삭제 이후의 기존 백업은 복원 원본으로 쓰지 못하게 울타리 처리합니다.

## Quality Scenarios

### Scenarios

- **다중 공급자·워크트리 일관성**: Claude, Codex, Antigravity와 연결된 워크트리가 동일 메모리 ID·리비전과 제외 사유를 일관되게 관측하고, 동시 리비전 경합에서 승자 1건만 반영됩니다.
- **투명한 캡처 완전성**: 세션 종료 훅 유무로 완전성을 추론하지 않고 짝지은 턴 기준으로 `complete`, `partial`, `unavailable`을 정직하게 보고합니다.
- **안전한 임시 정리**: `ws.sh tmp clean`은 살아 있는 타 세션 폴더, 표식 없는 폴더, 심볼릭 링크와 마운트 지점을 건너뛰어 데이터 손실을 막습니다.

### Trade-offs

- **로컬 경계의 한계**: 스토어들은 동일 OS 사용자의 다른 프로세스로부터의 격리나 호스트 간 동기화를 보장하지 않습니다. 디스크립터 고정(`/proc/self/fd`)이 없는 OS에서는 경로 재검증에 의존하므로 비공개 루트 권한이 경계입니다.
- **토큰 색인 대 의미 검색**: 외부 임베딩·벡터 DB 없이 로컬 토큰 색인을 써서 운영 의존성을 없앤 대신, 의미 기반 검색 품질은 제한됩니다.
- **수동 검토와 주기적 정리**: 후보 자동 승격을 금지하고 세션 종료 훅 자동 삭제를 아직 묶지 않았으므로, 개선 후보 검토와 임시 폴더 정리는 명시적 명령에 의존합니다.

## Decisions and Adoption

### Decisions

- [워크스페이스 결정 색인](../02.decisions/README.md)

### Adoption Boundaries

- [워크스페이스 통제 평면](./0001-workspace-control-plane.md)
- [Memory and Context](../../../../.agents/governance/memory-and-context.md)
- [Workspace Maintenance](../../06.maintenance/0001-workspace-maintenance.md)
- [Data Handling](../../04.quality/0002-data-handling.md)
- [Agent Environment](../../05.environment/0001-agent-environment.md)
- [Approval Boundaries](../../04.quality/0001-approval-boundaries.md)
