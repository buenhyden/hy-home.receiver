# Changelog

## [v0.8.2] - 2026-12-29
<!-- release-source: 701433bf0f5273c64ff1afe11bb9f38656d64ce9; previous-tag: v0.8.1; tree: sha256:7ec72985771b8f0a38008d1f7f0e012e5e2c0ef18ca2e93b6326f32cd3bd2557 -->

### Fixed
- JavaScript나 TypeScript 스택에 formatter를 고르지 않아 초기화가 멈출 때, 입력 파일에서 채울 설정이 `stack.formatter`라고 알려 줍니다.
- 정책과 PR 양식이 PR 제목을 검사하는 단계가 이미 있는 것처럼 말하지 않습니다. `commit-msg` 훅은 커밋 메시지만 읽으므로, PR 제목은 사람이 같은 문법으로 확인합니다.

### Changed
- `hy.design-system`을 고른 새 프로젝트가 3.16.3으로 시작합니다. 전에는 3.16.1이었습니다. 시작 파일은 두 패키지의 판만 다르고, 화면의 모습은 디자인 시스템 3.16.2와 3.16.3의 변경을 따릅니다. 글꼴 클래스가 없는 한글 제목은 테마의 글꼴 대신 페이지의 글꼴을 쓰고, `service`, `docs`, `console`, `commerce` 테마에서 `font-serif`를 쓴 한글 제목은 명조로 바뀝니다. 영어 기본 문구 일부와 `service` 테마의 낮 화면 오류 색도 바뀌며, 터치 화면에서 일부 작은 버튼과 링크가 커집니다. 이미 만든 프로젝트는 바뀌지 않습니다.
- 발행하지 않은 버전의 발행 설명과, 모든 문장의 뜻이 그대로인 수정에는 Spec Package가 필요 없다고 SDLC 정책에 적습니다. 기록은 PR 본문이 맡습니다. 규칙, 승인, 명령의 뜻이나 코드의 동작을 바꾸는 변경과 애매한 변경에는 Spec Package가 필요하다고 분명히 적습니다.
- Git 작업의 상시 위임을 기록한 프로젝트에서는, 사용자가 요청한 작은 변경에 Task가 없어도 그 위임의 범위에 들면 작업마다 다시 승인을 받지 않습니다. 전에는 Task가 없으면 위임이 적용되지 않았습니다. 위임의 기록이 없는 프로젝트는 전처럼 작업마다 승인을 받습니다.

## [v0.8.1] - 2026-12-29
<!-- release-source: 382644bab59605ede2e601e6f600d663f2406938; previous-tag: v0.8.0; tree: sha256:59445ac5dbc1767ac282d6f0120205210af69c6f41d11f2e0cd1b504fd5a47b4 -->

### Fixed
- 정책 문서 두 곳에서 `commit-msg` 훅이 PR 제목까지 검사하는 것처럼 읽히던 문장을 고쳤습니다. 이 훅은 커밋 메시지만 검사합니다. `git-flow-pr-policy` Skill은 프로젝트에 없는 PR 제목 검사를 더는 말하지 않습니다.

### Changed
- `hy.design-system`을 고른 새 프로젝트가 3.16.1로 시작합니다. 전에는 3.15.0이었습니다. 시작 파일은 두 패키지의 판만 다르고, 화면의 모습은 디자인 시스템 3.16.0과 3.16.1의 변경을 따릅니다. 제목의 줄 간격, 휴대폰의 카드 글자 크기, 라벨과 버튼의 글꼴, `blog` 테마의 강조색, 영어 기본 문구가 바뀌고, 글이 화면보다 긴 히어로는 늘어나며 움직이지 않습니다. 이미 만든 프로젝트는 바뀌지 않습니다.

## [v0.8.0] - 2026-12-29
<!-- release-source: 72121811d799f6d1712503f1649a66892650a71e; previous-tag: v0.7.0; tree: sha256:19d5a61f7499e8a4d40e02a6329398fd5bddd023e16036978d1829829623ba37 -->

### Breaking Changes
- 에이전트의 Git 가드가 `gh api`와 GraphQL로 브랜치를 바꾸는 호출을 거부합니다. PR이나 브랜치의 병합, `merge-upstream`, `contents`에 쓰기, 그리고 병합(자동 병합과 병합 대기열 포함)이나 커밋을 하거나 ref를 만들고 바꾸고 지우는 GraphQL mutation입니다. 전에는 통과했습니다. 병합은 `gh pr merge`로, 커밋은 작업 브랜치에 `git push`로 합니다.
- 명령에 질의가 보이지 않는 GraphQL 호출을 거부하고, 질의를 명령에 직접 적으라고 알립니다. `--input`, `@파일`, 셸 변수로 질의를 준 경우입니다.

### Fixed
- 세션 기록이 `PASSWORD=${PASSWORD:-값}`이나 `password: ${{ secrets.PASSWORD || '값' }}`처럼 비밀 값의 이름에 넣은 식 안의 값도 가립니다. 전에는 평범한 단어로 된 값이 남을 수 있었습니다.
- 승인을 기다리는 명령 뒤의 셸 heredoc에 `gh api`로 브랜치나 태그의 ref를 바꾸는 명령이 있어도 Git 가드가 거부합니다. 전에는 앞의 명령만 보고 판단했습니다. push와 병합은 전에도 거부했습니다.
- `scripts/README.md`가 Git 가드가 Antigravity에도 연결돼 있다고 바르게 적습니다. 정책과 안내 문서에서 프로젝트에 없는 도구를 말하던 문장 일부를 고쳤습니다.

### Changed
- 새 Expo 프로젝트가 `.expo/`, `expo-env.d.ts`, `/android/`, `/ios/`, `/ios-build/`를 무시합니다. 네이티브 코드를 직접 고쳐 관리하려면 `.gitignore`에서 `/android/`와 `/ios/`를 지웁니다.

## [v0.7.0] - 2026-12-29
<!-- release-source: 88c4cb3b01cce5caebfa481befb52cdd78c224f0; previous-tag: v0.6.1; tree: sha256:5b29280893e07c00abc0a071a9bb4c5c8bc905b6b0809058dbe3741af5328f71 -->

### Breaking Changes
- 템플릿의 스크립트와 훅, 새 Python 프로젝트에 Python 3.14 이상이 필요합니다. 전에는 3.12부터였습니다. 더 낮은 판이면 초기화와 `scripts/ws.sh`의 명령이 필요한 판을 알리고 멈춥니다. 훅도 시작하지 못해 Claude, Codex, Antigravity에서 에이전트의 명령이 거절되므로, 먼저 `python3`의 판을 확인합니다. 비공개 프로젝트는 자기 CI 실행기에도 3.14를 설치합니다.
- 새 TypeScript 프로젝트는 ES2025를 기준으로 만듭니다. 전에는 ES2022였고, Expo와 WXT는 기준을 따로 적지 않았습니다. 더 오래된 환경을 지원하려면 `tsconfig.json`의 `target`을 낮추고, 번들 결과는 Vite의 `build.target`, Next.js의 `browserslist`, `esbuild.config.mjs`의 `target`에서 따로 정합니다.

### Added
- 검사에 Node.js가 필요한 새 프로젝트의 CI가 Node.js를 직접 설치합니다. 전에는 `hy.design-system`의 시작 파일을 받은 프로젝트만 그랬습니다. 초기화에서 판을 고르지 않으면 26입니다.
- `scripts/ws.sh setup`이 `.python-version`과 `.nvmrc`에 적힌 판과 설치된 판이 다르면 알립니다.

### Fixed
- `hy.design-system`으로 시작한 Next.js 프로젝트에서 빠져 있던 `core-web-vitals`와 TypeScript 린트 규칙이 함께 돕니다. Electron과 Expo 프로젝트는 디자인 시스템의 린트 규칙도 검사합니다.
- 세션 분석이 실패하면 원인을 `success`가 아니라 비밀 값을 가린 실제 이유로 기록합니다.
- 자원 한도를 걸고 실행하는 명령의 `$`가 새 systemd에서 바뀌지 않습니다.
- 자원 한도를 걸고 실행한 작업을 정리할 때 막 시작한 프로세스를 드물게 놓치던 문제를 고쳤습니다.

### Changed
- `hy.design-system`을 고른 새 프로젝트가 3.15.0으로 시작합니다. 전에는 3.3.1이었습니다. 그중 Next.js 프로젝트는 ESLint 9 대신 10을 씁니다.
- README, 기여 안내와 정책이 `main`을 다른 프로젝트의 시작점으로, `dev`를 `main`을 위한 개발과 유지보수로 설명합니다.
- 정책과 안내 문서가 `main`에 없는 검사를 말하지 않습니다. 확인할 도구가 없는 규칙은 사람이 검토한다고 적습니다.
- 커버리지 기준을 강제하려면 프로젝트가 자기 검사에 추가해야 한다고 분명히 적습니다.

## [v0.6.1] - 2026-12-26
<!-- release-source: 53da2877b2d6ed8141d0c76b0adfeaf86b6c488a; previous-tag: v0.6.0; tree: sha256:4bc56381c30a496cbd1e8f753d6f16fb714eafdb45811aef84afbf0817d7d084 -->

### Fixed
- 초기화 입력 계약(`project-intake-contract.json` 1.3.1)에서 `project.design.other.name`에 `++` 기호가 들어간 디자인 시스템 이름을 허용합니다.
- 초기화 시 조건부 블록을 제거한 뒤 남던 불필요한 빈 줄을 정리하고, 디자인 시스템이 `none`일 때 README 요약을 `DESIGN.md` 기준으로 바로잡았습니다.
- 새 기준 네임스페이스에서 재발급된 문서 번호를 검증할 때 이전 삭제 Task 이력과 충돌하지 않도록 경로 바인딩 검사를 수정했습니다.

### Changed
- SDLC 절차(`0010-sdlc.md`)와 Plan·Task 양식에 Task 원자적 분할 기준과 `Reading and Handoff` 인계 지침을 추가했습니다.
- 템플릿 스켈레톤의 레거시 전환 조항·임시 목록을 제거하고 Stage 02·Stage 98 안내 문서를 현재 정책에 맞게 정리했습니다.

## [v0.6.0] - 2026-12-26
<!-- release-source: b359656f1f1dbc14f08d3ac1adb17efe62d1101c; previous-tag: v0.5.0; tree: sha256:90e855ed2243ef1e3e5e7708d7b412b41907365ff21f8d07f31a72248f670719 -->

### Breaking Changes
- Claude 설정이 커밋, 푸시, PR 생성과 검토와 병합, 워크플로 실행을 묻지 않고 허용합니다. 전에는 커밋, 푸시, PR 생성과 병합 전에 물었습니다. 프로젝트를 시작할 때 `.claude/settings.json`의 허용 목록을 확인하고 필요한 만큼 좁힙니다.
- Claude, Codex, Antigravity의 훅이 사용자의 요청, 에이전트와 하위 에이전트의 마지막 응답, 실패한 도구의 오류를 자동으로 기록합니다. 담기는 것은 공급자마다 다릅니다. 기록은 이 컴퓨터의 `.workspace-memory/`에 두고 Git에는 올리지 않으며, 본문은 30일, 그 밖의 정보는 90일이 지나면 만료됩니다. 알아볼 수 있는 형식의 비밀 값만 가리므로 비밀 값을 대화에 넣지 않습니다. 원하지 않으면 각 공급자 설정에서 `session-capture` 훅을 뺍니다.
- 새 훅이 에이전트의 일부 동작을 거절합니다. 사용자의 요청이 기록되지 않은 세션에서는 파일 수정과 명령 실행을, 작업이나 요청마다 정한 한도(기본 5개)를 넘으면 질문을 거절합니다. Codex에서는 질문을 세지 않습니다. 한도는 `.agents/config/interaction-policy.json`에 있습니다.
- 대부분의 정책 문서가 `.agents/governance/`에서 `docs/00.workspace/`로 옮겨 갔습니다. 에이전트 진입 규칙과 모델, 기억, 형식 정책, 역할, Skill은 `.agents/`에 남습니다.
- `docs/` 아래의 하위 폴더와 양식을 두는 폴더에도 번호를 붙였습니다. 양식은 `docs/99.templates/02.templates/`, 계약은 `docs/99.templates/01.contracts/`에 있습니다.
- 템플릿을 개발하는 데 쓰는 검사, 시험, 워크플로는 `main`에 싣지 않습니다. 새 프로젝트는 고른 스택에 맞는 자기 검사와 CI를 만듭니다.
- `scripts/ws.sh`에서 `validate`, `format`, `validate-derived`, `validate-distribution`, `release-prep`, `sbom` 명령이 빠졌습니다. 새 프로젝트의 검사는 `check`와 `test`로 실행합니다.
- 초기화의 `--intake-file`은 정해진 계약에 맞는 JSON 파일이어야 합니다. 전에는 있는 파일이면 무엇이든 받았습니다.
- 초기화는 커밋하지 않은 변경이나 추적하지 않는 파일이 있으면 시작하지 않습니다.
- 루트 `DESIGN.md`를 싣지 않습니다. 화면이 있는 프로젝트는 초기화할 때 자기 디자인 문서를 만듭니다.

### Added
- 초기화 때 언어, 프레임워크, 목적, 화면, Git 전략을 고르면 폴더 구조, 포맷, 린트, 형식 검사, 시험, CI, 의존성 갱신 설정을 만듭니다. TypeScript, JavaScript, Python, Rust, Java, Kotlin, Android, Expo, Tauri를 지원합니다. Electron은 의존성과 검사 설정까지 만들고, `desktop-app` 목적은 Tauri만 지원합니다.
- 고르지 않은 언어, 화면, Git 전략, 목적의 규칙과 역할, 자료는 새 프로젝트에 남지 않습니다. 스택을 고르지 않으면 모든 언어의 자료가 남습니다. 고른 값은 README에 적힙니다.
- FastAPI, Node, Spring Boot, Ktor 서비스는 서버, 설정, 상태 확인 주소와 시험을 갖추고 시작합니다.
- 화면이 있는 프로젝트는 디자인 시스템을 고릅니다. 기본인 `hy.design-system`은 비공개라 저장소와 패키지를 읽을 권한이 필요합니다. 권한이 없으면 다른 디자인 시스템을 고르거나, 원칙과 디자인 값만으로 시작합니다.
- Claude, Codex와 함께 Antigravity를 지원합니다. 세 공급자의 역할은 한 정본에서 만들고, 훅은 같은 스크립트를 부릅니다.
- `ws lineage`가 프로젝트가 시작한 배포본과 다른 배포본의 차이를 알립니다.
- `ws verify-bootstrap`은 초기화가 기록한 프로젝트 정보를 확인하고, `ws design`은 `hy.design-system`의 새 판을 확인하고 올리며, `ws tmp`는 작업의 임시 폴더를 만들고 정리합니다.

### Changed
- 이미 이 템플릿으로 시작한 프로젝트는 이 버전이 나와도 바뀌지 않습니다.
- Git 가드가 흔한 형태의 강제 병합, `main`과 `dev`에 직접 푸시, 강제 푸시, ref 삭제를 막고, 태그와 릴리스는 사람의 승인을 기다립니다. 읽지 못하는 형태도 있으므로 서버의 브랜치 보호를 대신하지 않습니다.
- 문서 양식에서 되풀이되던 절을 없앴고, 사람이 읽는 문서는 한글로, 에이전트가 읽는 문서는 영어로 씁니다.
- 공개 프로젝트와 비공개 프로젝트가 라이선스, 보안 신고 채널, CI 실행기를 다르게 갖습니다.

## [v0.5.0] - 2026-10-15
<!-- release-source: 476ebfde0d764ce1bab14a5c2ce0ad91c61c8ee9; previous-tag: v0.4.0 -->

### Breaking Changes
- **release:** Promote phase-owned QA template skeleton (`6814d3c967d4`)

### Documentation
- **release:** Prepare main release skeleton (#55) (`0ea7ec59459c`)
- **release:** Prepare main release skeleton (#59) (`9bd26dd2806e`)
- **release:** Prepare main release skeleton (#72) (`c404a1b532eb`)
- **release:** Apply isolated formatter cache producer (#95) (`6b1c7394f1e0`)
- **release:** Prepare main release skeleton (#113) (`add30d1e9fd6`)
- **release:** Prepare main release skeleton (#115) (`476ebfde0d76`)
