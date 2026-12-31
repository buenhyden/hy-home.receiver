# Contributing

> 이 저장소에 기여하는 방법을 안내합니다. 상세 거버넌스 규칙은 `.agents/` 에 있습니다.

## Quick Start

1. **워크스페이스 규칙 숙지 및 훅 활성화**: [`AGENTS.md`](./AGENTS.md) 와 [`.agents/governance/bootstrap.md`](.agents/governance/bootstrap.md) 를 읽고, 클론 직후 `bash scripts/ws.sh setup`으로 환경을 확인한 뒤 `bash scripts/harness/install-push-guard.sh`로 로컬 Git 훅(`pre-commit`, `commit-msg`, `pre-push` 가드)을 활성화하세요.
2. **브랜치 생성**: `main` 브랜치에서 [Git Workflow](docs/00.workspace/03.process/0006-git-workflow.md)가 정한 접두사(`feat/`, `fix/`, `perf/`, `docs/`, `chore/`, `ci/` 등)로 브랜치를 만듭니다.
3. **변경 구현**: 변경에 Spec이 필요한지는 [SDLC](docs/00.workspace/03.process/0010-sdlc.md)의 Proportional Records 표가 정합니다. 필요하면 `docs/03.specs/####-*/` package에서 Spec, Plan, Task와 선택적 native contract를 함께 관리하고, 필요 없으면 PR 본문이 기록입니다.
4. **단계별 검증 (중복 실행 방지)**:
   - 개발 중: 프로젝트가 선택한 스택의 영향받는 검사를 실행하고 결과를 기록합니다. 영향 범위를 한정할 수 없을 때만 전체 검사를 실행합니다.
   - 커밋 시점: 설치된 훅이 포맷·린트(일부 패키지)·시크릿 스캔 검사와 커밋 제목 검사를 자동 수행하므로, 훅이 활성 상태라면 동일 커밋 검사를 수동 반복하지 않습니다.
   - 푸시 시점: `pre-push` 훅이 `main` 직접 푸시·force push·원격 ref 삭제를 차단합니다.
5. **PR 제출 및 병합**: `.github/PULL_REQUEST_TEMPLATE.md` 를 채워 PR을 엽니다. 작은 일반 PR은 Squash Merge, 라이프사이클 전이나 Spec 패키지의 완료 기록을 담은 PR과 다른 PR이 그 위에 쌓인 PR은 Merge Commit을 사용합니다(Rebase Merge 비활성).

## Branch Strategy

> **Selected Git Strategy:** `github-flow` — GitHub Flow (github-flow)

```
main          <- always deployable production trunk (PR-only)
  +- feat/<slug>
  +- fix/<slug>
  +- docs/<slug>
  +- chore/<slug>
  +- ci/<slug>
```

- 보호 브랜치(`main`)에는 직접 push 금지 — PR-only.
- 일반 작업 브랜치는 `main`에서 분기합니다.
- 병합 정책: Squash merge into main after required checks and the human integration authorization; merge commit only when preserving lifecycle evidence; rebase merge disabled.
- 단계별 비중복 검증 흐름:
- 개발 중: `python scripts/project/checks.py run --stage edit` (포맷·린트(일부 패키지))
- 커밋 시점: 설치된 훅이 포맷·린트(일부 패키지)·시크릿 스캔 검사와 커밋 제목 검사를 자동 수행 (동일 검사 수동 반복 금지)
- 푸시 시점: `pre-push` 훅이 보호 브랜치(`main`) 직접 푸시를 차단하고 단위 테스트·시크릿 스캔 실행(`--stage push`)
- PR 시점: `project-ci.yml`이 PR Triage와 포맷·린트·타입체크(일부 패키지)·단위 테스트·시크릿 스캔 실행(`--stage pr`)
- Merge / 배포 시점: `main` 반영 시 1회 빌드(`--stage merge`, Build Once). 배포 환경이 없어 자동 배포는 하지 않음
- Merge 뒤: 시크릿 스캔을 한 번 더 실행. 이미 올라간 값을 찾아 줄 뿐 막지는 못함
- 브랜치 상세 규칙: [`docs/00.workspace/03.process/0006-git-workflow.md`](docs/00.workspace/03.process/0006-git-workflow.md)

## Commit Convention

[Conventional Commits](https://www.conventionalcommits.org/) 형식을 사용합니다.

```
<type>(<scope>): <subject>

<body — what and why>
```

허용 타입과 상세 규칙은 [Git Workflow](docs/00.workspace/03.process/0006-git-workflow.md)가 소유합니다.

1 commit = 1 logical change. 커밋 본문(body)에 변경 이유와 실제 검증 결과를 기재하세요.

## Pull Request Rules

- `.github/PULL_REQUEST_TEMPLATE.md` 의 모든 섹션을 완성하세요.
- 검증 명령어와 출력 결과를 **Validation Evidence** 섹션에 붙여넣으세요.
- PR 제목도 Conventional Commits 형식을 따릅니다.
- SDLC의 표가 Spec을 요구하는 변경은 먼저 owning `docs/03.specs/####-*/` package와 승인된 Plan을 준비하세요.

## Code Review Guidelines

- **자동화 vs 휴먼 리뷰 역할 분리:** 커밋 제목 검사는 로컬 훅이, 포맷·린트·타입체크(일부 패키지)·단위 테스트·시크릿 스캔 검사와 PR 크기 Triage는 CI가 수행합니다. PR 크기는 `<= 300줄`을 권장합니다.
- **휴먼·독립 리뷰 집중 영역:** 아키텍처·설계 경계, 도메인 로직, 보안/신뢰 경계, 하위 호환성, 롤백 안전성에 집중합니다.
- **전략별 리뷰 기준 (`github-flow`, 목표 SLA: same business day):**
- `feat/* | fix/* -> main`: 배포 직결 PR이므로 기능·설계와 운영 준비도(롤백·모니터링·하위 호환성)를 통합 리뷰 (권장 <= 300줄, 당일 리뷰)
- **소유자 지정 (`CODEOWNERS`):** `.github/CODEOWNERS`의 경로별 소유자 리뷰를 유지하고, GitHub 저장소 설정에서 보호 브랜치 Ruleset과 Required Status Checks를 활성화하세요.
- **병합 승인 조건:** 동일 HEAD 커밋에 대한 필수 CI 체크 통과 + 사용자의 통합 승인(이 PR에 대한 지시 또는 위임). 유지 관리자가 둘 이상이면 작성자가 아닌 사람의 승인 리뷰도 필요합니다(자동 리뷰·에이전트 출력은 승인이 아님, `--admin` 강제 병합 금지).

## Documentation Standards

- 새 lifecycle 문서(01, 02, 03, 05, 90)는 `docs/99.templates/registry.json`에서 profile과 form을 먼저 확인해야 합니다.
- SDLC transitions: [SDLC Gates](docs/00.workspace/03.process/0011-sdlc-gates.md)
- 문서 프로토콜: [`docs/00.workspace/03.process/0005-documentation-protocol.md`](docs/00.workspace/03.process/0005-documentation-protocol.md)

## Governance References

| 문서                                                                                                                     | 역할                                                   |
| ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| [`AGENTS.md`](./AGENTS.md)                                                                                               | 모든 provider의 공통 진입점; 폴더별 `AGENTS.md`로 라우팅 |
| [`docs/00.workspace/03.process/0006-git-workflow.md`](docs/00.workspace/03.process/0006-git-workflow.md)                     | 브랜치·커밋·PR 상세 규칙                               |
| [`docs/00.workspace/04.quality/0006-quality-standards.md`](docs/00.workspace/04.quality/0006-quality-standards.md)           | 코드 품질·테스트·커버리지 기준                         |
| [`docs/00.workspace/03.process/0005-documentation-protocol.md`](docs/00.workspace/03.process/0005-documentation-protocol.md) | 문서 권한·작성 규칙                                    |
| [`docs/00.workspace/03.process/0002-document-language-and-naming.md`](docs/00.workspace/03.process/0002-document-language-and-naming.md) | 문서 언어·이름 규칙 |
| [`docs/00.workspace/03.process/0004-document-links.md`](docs/00.workspace/03.process/0004-document-links.md) | 링크·README 색인 규칙 |
| [`docs/00.workspace/03.process/0003-document-lifecycle.md`](docs/00.workspace/03.process/0003-document-lifecycle.md) | 문서 상태·보존·처분 규칙 |
| [`docs/00.workspace/03.process/0011-sdlc-gates.md`](docs/00.workspace/03.process/0011-sdlc-gates.md)                 | lifecycle 입력·승인·handoff·증거 기준                  |
| [`.agents/roles/README.md`](.agents/roles/README.md)                               | 역할별 ownership과 handoff 경계                        |
| `docs/05.operations/README.md` | 운영 스테이지 라우터. 신규 기여자·파생 프로젝트 온보딩 가이드가 있으면 이 라우터가 안내합니다 |

## Project Setup

이 문서의 위 규칙은 이 프로젝트에 적용됩니다. 초기화가 선택한 Git 전략과 스택에 맞춰 Branch Strategy와 Code Review Guidelines, pre-commit 훅 설정, PR 템플릿, `project-ci.yml`과 `CODEOWNERS`를 구성했습니다. 선택은 `.agents/config/project-intake.json`에 기록되어 있습니다.

- Git 전략 선택 기준·리뷰 모델: [`docs/00.workspace/03.process/0006-git-workflow.md`](docs/00.workspace/03.process/0006-git-workflow.md)
- 5단계 비중복 QA·CI/CD 매트릭스: [`docs/00.workspace/03.process/0001-ci-cd-workflow.md`](docs/00.workspace/03.process/0001-ci-cd-workflow.md)
- 파생 프로젝트 초기화: [`docs/00.workspace/03.process/0008-project-initialization-intake.md`](docs/00.workspace/03.process/0008-project-initialization-intake.md)
