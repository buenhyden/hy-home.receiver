---
title: "데스크톱 앱의 위키 모듈 (미구현 범위 설계)"
version: "2.3.0"
type: "sdlc/architecture-description"
status: "active"
owner: "System Architect"
updated: "2027-01-01"
layer: "architecture"
artifact_id: "PROD-AD-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# 데스크톱 앱의 위키 모듈 (미구현 범위 설계)

## Context and Boundaries

[REQ-0003](../../01.requirements/0003-wiki-desktop.md)의 위키 기능 가운데 아직 구현하지 않은 부분의 설계입니다. 검색, 답변, 근거, 문서 읽기(`SPEC-0003`)와 자료 보내기(`SPEC-0008`)는 이미 구현되어 [WS-AD-0007](../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)이 현재 정본입니다. 지식 페이지, 검토함, 출처·작업·운영 관리 화면, 하늘 보기(3D 그래프)는 아직 구현되지 않아 이 문서에 남습니다. 향후 구현 시 아래 구조 영역을 확장합니다.

- System Boundary: 위키는 HTTPS 너머의 동일 운영자 시스템이며, 관리·검토·출처 제어 요청이 추가됩니다.
- Building Blocks: `modules/wiki`의 관리·페이지·검토 API 클라이언트와 `src-tauri/` 명령, `frontend/` 화면이 확장됩니다.
- Stored Data: 관리 토큰(admin token)이 Windows 자격 증명 관리자에 추가됩니다.
- Interfaces: 관리·검토·페이지·출처·작업 제어용 Tauri 명령과 위키 HTTP API 경로가 추가됩니다.
- Trust Boundaries: 관리 권한 분리(읽기·보내기·관리 토큰 격리), 출처 철회·범위 축소 및 수정안 승인 전 명시적 사용자 확인.

### System Boundary

위키는 동일 운영자의 별도 시스템입니다. 앱은 HTTPS로만 통신하며 응답 데이터를 로컬에 저장하지 않습니다. 예외는 사용자가 명시적으로 Vault에 저장하는 노트 제안 파일뿐입니다.

### Constraints

- API 규약의 소유자는 위키이며, 앱은 주 버전이 `1`인 `Wiki-Contract` 헤더를 따릅니다.
- [WS-AD-0007](../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)의 경계를 유지합니다: 토큰은 Windows 자격 증명 관리자에만 보관, 환경 변수 미사용, Git 커밋 및 Windows 서비스 미등록.

## Structure

위키는 기존 공통부 뒤의 독립 기능 모듈(`modules/wiki`)로 유지되며, 수신기(`modules/vault-receiver`)나 Tauri를 알지 못합니다.

### Building Blocks

| Block | Responsibility | Depends on |
| --- | --- | --- |
| `modules/wiki` | 위키 API 요청, `Wiki-Contract` 주 버전 검증, 크기 제한과 안정 오류 코드 변환(향후 페이지·검토·관리·출처·작업 포함) | `modules/https-client` |
| `src-tauri/` 공통부 및 명령 | 위키 설정·스위치·관리 토큰 격리, `MessageBoxW` 확인 창, 제안 파일 저장 경계 | `modules/wiki` |
| `frontend/` | 지식 페이지 편집·수정안, 검토함 승인·거절, 출처·작업·운영 관리 화면, 정적 3D/목록 하늘 보기 | Tauri 명령 |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| Wiki API | Wiki | `modules/wiki` | `Wiki-Contract` 1, Bearer 토큰(읽기·보내기·관리 분리). 기능당 명령 하나이며 API 주소를 인자로 받지 않음 | 화면에 안정 코드 표시. 자동 재시도 없음. 보고서 수신 실행을 막지 않음 |
| Links | 공통부 | Windows 기본 브라우저 | 사람이 확인한 `https` 주소 또는 공통부가 직접 조립한 문서 GitHub 주소 | 안정 코드 반환, 브라우저 미실행 |

## Runtime Behavior

### Normal Flow

1. 위키 스위치가 켜져 있고 필요한 토큰(관리 기능은 관리 토큰)이 있을 때만 해당 화면과 명령을 활성화합니다.
2. 공통부가 매 명령마다 설정과 해당 토큰을 다시 읽어 전용 작업 스레드에서 `modules/wiki`에 전달합니다.
3. 모듈이 입력 검증 후 단일 HTTPS 요청을 보내고 `Wiki-Contract` 주 버전과 응답 형식을 검사합니다.
4. 수정안 승인, 출처 철회·범위 축소, 외부 링크 열기, 외부 모델 질의 전에는 창 코드가 응답할 수 없는 Windows 확인 창(`MessageBoxW`, 기본 버튼 취소)을 거칩니다.

### Failure and Recovery

- 위키 응답 원문을 오류 코드로 노출하지 않으며, 알 수 없는 코드는 일반 코드로 매핑합니다.
- `Wiki-Contract` 주 버전이 다르거나 헤더가 없는 성공 응답은 거부합니다.
- 위키 설정·연결 오류는 보고서 수신에 영향을 주지 않으며 반대도 같습니다.
- 문서는 신뢰할 수 없는 입력으로 취급하여 HTML·스크립트를 제거하고, 이미지는 이름만 표기하며, 보이지 않는 문자를 표시합니다.

## Quality Scenarios

### Scenarios

| Scenario | Check |
| --- | --- |
| 위키가 응답하지 않거나 지연되어도 보고서 수신이 제시간에 수행됨 | 느린 모의 서버 테스트, 개발 빌드 확인 |
| 스크립트·HTML·위험 링크가 포함된 문서를 열어도 실행·외부 요청이 발생하지 않음 | 프론트엔드 워커·화면 테스트, 보안 리뷰 |
| 질문·문서·토큰이 설정·로그·웹뷰 저장소에 남지 않음 | 자동 테스트, 보안 리뷰 |

### Trade-offs

변조된 웹뷰 코드가 읽은 본문을 링크 주소에 담아 열기를 요청하거나 확인 창을 반복 호출할 수 있습니다. 사용자가 확인 창에서 전체 주소를 검토해야 하는 잔여 위험은 그대로 남습니다.

## Decisions and Adoption

### Decisions

- [WS-ADR-0001](../../00.workspace/02.architecture/02.decisions/0001-feature-modules.md): 모든 기능 모듈은 독립 Cargo crate이며 공유 `modules/https-client` 하나만 예외로 의존합니다(구 `PROD-ADR-0002` 승격 완료).

### Adoption Boundaries

`SPEC-0003`(묶음 1: 읽기)과 `SPEC-0008`(묶음 5: 보내기)은 구현 완료되어 [WS-AD-0007](../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md)로 이관되었습니다. 이 문서에는 미구현 묶음 2~4(지식 페이지·검토함·출처·작업·운영·하늘 보기)의 설계만 남습니다.

| Requirement | Owner |
| --- | --- |
| REQ-0003-FR-0005 ~ FR-0009 | `modules/wiki` 및 `frontend/` |
| REQ-0003-FR-0010(관리 토큰), NFR-0001 ~ NFR-0003 | `src-tauri/` 공통부 및 `modules/wiki` |
| REQ-0003-NFR-0004 | `frontend/` |
