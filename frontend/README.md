---
doc_id: "DIR-README-FRONTEND"
title: "frontend 디렉토리 역할 및 목적"
doc_type: "directory-readme"
status: "active"
version: "1.0.0"
language: "ko"
owner: "hy-home.receiver"
created_at: "2027-01-03"
updated_at: "2027-01-03"
supersedes: []
related_specs: []
related_adrs: []
---
# `frontend/`

## 1. Purpose & Responsibility (역할 및 목적)

`hy-home.receiver` Windows 11 Tauri 2 데스크톱 앱의 React 19 / TypeScript(`~7.1`) / Vite 8 / Tailwind CSS 4 프론트엔드 UI 서페이스입니다. `@buenhyden/design-system`의 `console` 스킨과 WCAG 2.2 AA 접근성 기준을 준수합니다.

## 2. Scope & SSOT Boundaries (포함 대상 및 배제 경계)

- **포함 대상 (In Scope)**:
  - 상태·설정·위키 열람/전송 화면 컴포넌트 (`src/`)
  - 비신뢰 위키 마크다운 정제 워커 (`src/features/wiki/render.worker.ts`)
  - Vitest/jsdom 단위 테스트 및 번들 워커 검증 테스트 (`tests/`)
  - Vite 8 빌드·워처 설정 (`vite.config.ts`, `.worktrees/` 및 3대 런타임 폴더 워처 제외)
- **배제 경계 (Out of Scope)**:
  - 토큰 검증·저장, Windows Credential Manager 접근, 파일 경로 해석, 외부 HTTPS 통신은 `src-tauri/` 및 `modules/`가 소유합니다.
  - `localStorage`·`sessionStorage`·에러 배너에 토큰·로컬 경로·비공개 URL·원본 노트를 저장하거나 출력하지 않습니다.

## 3. Key Entry Points & Structure (핵심 진입점 및 하위 구성)

| Path | Responsibility |
| :--- | :--- |
| [AGENTS.md](./AGENTS.md) | 프론트엔드 영역 AI 에이전트 라우터 (`EXTENDS /AGENTS.md`) |
| `package.json` | `verify:fast` (`oxlint`, `oxfmt --check`, `tsc --noEmit`, `vitest run`), `build`, `test:build`, `test:coverage` |
| `vite.config.ts` | Vite 8 + Tailwind 4 + `console` 테마 부트스트랩 + 런타임 워처 제외 설정 |
| `src/` | React 19 애플리케이션 화면 및 마크다운 정제 워커 |
| `tests/` | 단위 테스트(`worker.test.mjs`) 및 번들 워커 테스트(`worker.build.test.mjs`) |

## 4. Verification & Governance Links (검증 명령 및 관련 거버넌스 문서)

- **로컬 검증 명령** (`frontend/` 내부): `npm run verify:fast`, `npm run test:build`, `npm run test:coverage`
- **관련 거버넌스**: [frontend/AGENTS.md](./AGENTS.md), [DESIGN.md](../DESIGN.md), [Design System Policy](../docs/00.workspace/04.quality/0003-design-system.md)
