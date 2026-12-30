# Contributing

> 이 저장소에 기여하는 방법을 안내합니다. 상세 거버넌스 규칙은 `.agents/` 에 있습니다.

## Quick Start

1. **워크스페이스 규칙 숙지 및 훅 활성화**: [`AGENTS.md`](./AGENTS.md) 와 [`.agents/governance/bootstrap.md`](.agents/governance/bootstrap.md) 를 읽고, 클론 직후 `bash scripts/ws.sh setup`으로 환경을 확인한 뒤 `bash scripts/harness/install-push-guard.sh`로 로컬 Git 훅(`pre-commit`, `commit-msg`, `pre-push` 가드)을 활성화하세요.
2. **브랜치 생성**: `dev` 브랜치에서 [Git Workflow](docs/00.workspace/03.process/0006-git-workflow.md)가 정한 접두사(`feat/`, `fix/`, `perf/`, `docs/`, `chore/`, `ci/` 등)로 브랜치를 만듭니다.
3. **변경 구현**: 비사소한 변경은 `docs/03.specs/####-*/` package에서 Spec, Plan, Task와 선택적 native contract를 함께 관리합니다.
4. **단계별 검증 (중복 실행 방지)**:
   - 개발 중: 프로젝트가 선택한 스택의 영향받는 검사를 실행하고 결과를 기록합니다. 영향 범위를 한정할 수 없을 때만 전체 검사를 실행합니다.
   - 커밋 시점: 설치된 `pre-commit`·`commit-msg` 훅이 포맷·린트·시크릿·변경 영향 검사를 자동 수행하므로, 훅이 활성 상태라면 동일 커밋 검사를 수동 반복하지 않습니다.
   - 푸시 시점: `pre-push` 훅이 `main`/`dev` 직접 푸시·force push·원격 ref 삭제를 차단합니다.
5. **PR 제출 및 병합**: `.github/PULL_REQUEST_TEMPLATE.md` 를 채워 PR을 엽니다. 작은 일반 PR은 Squash Merge, 라이프사이클 전이나 Spec 패키지의 완료 기록을 담은 PR과 다른 PR이 그 위에 쌓인 PR은 Merge Commit을 사용합니다(Rebase Merge 비활성).

## Branch Strategy

```
feat/ fix/ docs/ chore/ ci/ <slug>
        │  PR
        ▼
dev    템플릿을 고도화하고 유지보수합니다
        │  검증한 배포본의 PR
        ▼
main   다른 프로젝트의 시작점. 버전을 붙여 발행합니다

hotfix/<slug> ← branches from main, PRs to main; then a separate PR carries only the reusable fix to dev
```

- `main`에서는 직접 개발하지 않습니다. 새 프로젝트에 필요한 것만 담습니다.

- `main` 과 `dev` 에는 직접 push 금지 — PR-only.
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
- 비사소한 비-문서 변경은 먼저 owning `docs/03.specs/####-*/` package와 승인된 Plan을 준비하세요.

## Code Review Guidelines

- **사람·독립 리뷰 집중 영역:** 자동 검증이 다루지 않는 **Spec 범위·인수 기준 정합성, 권한·신뢰 경계, 논리/엣지케이스, 하위 호환성·롤백 안전성**에 집중합니다.
- **PR 크기 및 리뷰 리스크(`Review risk`):** 코드와 설정 500줄(`M`) 이하의 집중된 변경 단위를 권장합니다(문서와 생성 파일은 세지 않음). 모든 변경은 [Independent Review](docs/00.workspace/04.quality/0004-independent-review.md) R2에 따라 가장 민감한 표면 기준으로 `low`(작성자 대조) / `medium`(별도 리뷰어) / `high`(독립 읽기 전용 리뷰; 1인 프로젝트는 R4 적용)로 분류합니다.
- **소유자 지정(`CODEOWNERS`):** `.github/CODEOWNERS`는 CI·검증·보안·전달 가드·계약 테스트 표면의 소유자 패턴을 유지하며, 파생 프로젝트에서 `ws bootstrap` 후 `@your-org/*`를 실제 팀/계정으로 교체해 활성화합니다.
- **병합 승인 조건:** 동일 HEAD 커밋에 대한 필수 호스트 체크 통과, 해당 `Review risk`의 의미 리뷰 완료, 그리고 사용자의 통합 승인이 모두 충족되어야 병합합니다. 그 승인은 이 PR에 대한 지시(통합 대상과 조건을 적어 미리 준 지시 포함)나 위임이며, Spec의 승인만으로는 부족합니다. 유지 관리자가 둘 이상이면 작성자가 아닌 사람의 승인 리뷰도 필요합니다(에이전트/자동 리뷰는 승인이 아님, `--admin` 강제 병합 금지).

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

## For New Projects (Derived Repositories)

이 문서의 위 규칙은 템플릿 저장소 자체(`dev → main` 2-브랜치 유지보수)에 적용됩니다.
`main`에서 새 프로젝트를 생성해 `bash scripts/ws.sh bootstrap`을 실행하면, 선택한 `delivery.git_strategy`(`git-flow-lite` 기본 / `github-flow` / `trunk-based`)와 스택에 맞춰 파생 프로젝트의 `CONTRIBUTING.md`(Branch Strategy·Code Review Guidelines), 파생 pre-commit 훅 설정, `.github/PULL_REQUEST_TEMPLATE*`, `.github/CODEOWNERS`, `project-ci.yml`이 자동으로 맞춤 구성됩니다.

- Git 전략 선택 기준·리뷰 모델: [`docs/00.workspace/03.process/0006-git-workflow.md`](docs/00.workspace/03.process/0006-git-workflow.md)
- 5단계 비중복 QA·CI/CD 매트릭스: [`docs/00.workspace/03.process/0001-ci-cd-workflow.md`](docs/00.workspace/03.process/0001-ci-cd-workflow.md)
- 파생 프로젝트 초기화: [`docs/00.workspace/03.process/0008-project-initialization-intake.md`](docs/00.workspace/03.process/0008-project-initialization-intake.md)
