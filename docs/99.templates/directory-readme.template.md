---
doc_id: "DIR-README-TEMPLATE"
title: "<폴더명> 디렉토리 역할 및 목적"
doc_type: "directory-readme"
status: "active"
version: "1.0.0"
language: "ko"
owner: "<repo-name>"
created_at: "2027-01-03"
updated_at: "2027-01-03"
supersedes: []
related_specs: []
related_adrs: []
---
# `<폴더명>/`

## 1. Purpose & Responsibility (역할 및 목적)

이 디렉토리가 저장소 내에서 담당하는 단일 책임과 주요 독자(개발자·리뷰어·AI 에이전트)를 명시합니다.

## 2. Scope & SSOT Boundaries (포함 대상 및 배제 경계)

- **포함 대상 (In Scope)**: 이 디렉토리가 단일 진실 공급원(SSOT)으로 소유하는 소스·문서·설정 자산.
- **배제 경계 (Out of Scope)**: 인접 폴더나 다른 계층이 소유하는 자산과 수정 금지 경로.

## 3. Key Entry Points & Structure (핵심 진입점 및 하위 구성)

| Path | Responsibility |
| :--- | :--- |
| `<entry>` | `<핵심 역할 설명>` |

## 4. Verification & Governance Links (검증 명령 및 관련 거버넌스 문서)

- **로컬 검증 명령**: `npm run verify:fast` (및 해당 폴더 전용 테스트/린트 명령)
- **관련 거버넌스**: `../AGENTS.md`, `../workspace-profile.yaml` (루트 폴더 기준 상대 경로)
