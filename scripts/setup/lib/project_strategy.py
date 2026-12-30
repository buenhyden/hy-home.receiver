"""Derived-project Git, code review, hook, and CI/CD strategy definitions.

This module governs only derived projects (`workspace_mode: derived`) created
from the clean `main` template release. Project-Template's own `dev -> main`
maintenance workflow stays fixed and unaffected by these choices.

Stdlib-only so it runs on clean `main` release clones without extra packages.
"""

import re
from typing import Any

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

DEFAULT_GIT_STRATEGY = "git-flow-lite"
VALID_GIT_STRATEGIES = ("git-flow-lite", "github-flow", "trunk-based")
VALID_DEPLOY_ENVIRONMENTS = ("none", "staging-and-production", "production-only")

GIT_STRATEGIES: dict[str, dict[str, Any]] = {
    "git-flow-lite": {
        "name": "Practical Git Flow (git-flow-lite)",
        "summary": "main (release/prod) + dev (staging integration) + feature/* + hotfix/*",
        "protected_branches": ("main", "dev"),
        "integration_branch": "dev",
        "release_branch": "main",
        "pr_branches": ("dev", "main"),
        "merge_branches": ("dev", "main"),
        "hotfix_fast_track": True,
        "recommended_pr_max_lines": 400,
        "review_sla": "within 1 business day (immediate for hotfix/*)",
        "merge_policy": "Squash merge for feature/fix/docs PRs; merge commit for dev->main release promotion or lifecycle-evidence PRs; rebase merge disabled.",
        "branch_diagram": (
            "main          <- production / release (PR-only from dev or hotfix/*)\n"
            "  +- dev      <- staging integration (PR-only from feature/*, fix/*, ...)\n"
            "       +- feat/<slug>\n"
            "       +- fix/<slug>\n"
            "       +- docs/<slug>\n"
            "       +- chore/<slug>\n"
            "       +- ci/<slug>\n"
            "\n"
            "hotfix/<slug> <- branches from main; fast-track PR to main, then back-PR to dev"
        ),
        "review_lanes": (
            "- `feature/* -> dev`: 기능·설계·도메인 로직·테스트 충분성 중심 리뷰 (권장 <= 400줄, 1영업일 이내)",
            "- `dev -> main`: 릴리스 체크리스트 경량 승인 (통합/스테이징 QA 증거·롤백 계획 중심; 기승인 기능 재리뷰 생략)",
            "- `hotfix/* -> main` (+ `dev` 역동기화): 긴급 패스트트랙 (원인·최소 수정 범위·핵심 회귀·롤백 검증 즉시 승인)",
        ),
    },
    "github-flow": {
        "name": "GitHub Flow (github-flow)",
        "summary": "main (always deployable) + short-lived feature/* / fix/* PRs",
        "protected_branches": ("main",),
        "integration_branch": "main",
        "release_branch": "main",
        "pr_branches": ("main",),
        "merge_branches": ("main",),
        "hotfix_fast_track": False,
        "recommended_pr_max_lines": 300,
        "review_sla": "same business day",
        "merge_policy": "Squash merge into main after required checks and the human integration authorization; merge commit only when preserving lifecycle evidence; rebase merge disabled.",
        "branch_diagram": (
            "main          <- always deployable production trunk (PR-only)\n"
            "  +- feat/<slug>\n"
            "  +- fix/<slug>\n"
            "  +- docs/<slug>\n"
            "  +- chore/<slug>\n"
            "  +- ci/<slug>"
        ),
        "review_lanes": (
            "- `feature/* | fix/* -> main`: 배포 직결 PR이므로 기능·설계와 운영 준비도(롤백·모니터링·하위 호환성)를 통합 리뷰 (권장 <= 300줄, 당일 리뷰)",
        ),
    },
    "trunk-based": {
        "name": "Trunk-Based Development (trunk-based)",
        "summary": "single main trunk + <1-day ultra-short branches + feature flags + fast automated gates",
        "protected_branches": ("main",),
        "integration_branch": "main",
        "release_branch": "main",
        "pr_branches": ("main",),
        "merge_branches": ("main",),
        "hotfix_fast_track": False,
        "recommended_pr_max_lines": 150,
        "review_sla": "within hours (small-batch sync/async review)",
        "merge_policy": "Fast squash merge of small (<1-day) batches into main behind feature flags; merge commit only for lifecycle evidence; rebase merge disabled.",
        "branch_diagram": (
            "main          <- single trunk (always green, feature-flagged progressive delivery)\n"
            "  +- short/<slug>  (< 1 day, <= 150 LOC batch PRs)"
        ),
        "review_lanes": (
            "- 초단기 브랜치 -> `main`: 소형 배치(<= 150줄) 신속 리뷰 + 미완성 기능의 Feature Flag 비활성 기본값 확인 + 고속 자동화 게이트 결합 (수 시간 이내)",
        ),
    },
}

_DEPLOYABLE_PURPOSES = frozenset(
    {"service", "web-app", "mobile-app", "desktop-app", "monorepo"}
)
_NO_DEPLOY_TARGETS = frozenset({"", "none", "not selected", "n/a", "undecided"})


def get_strategy(strategy_id: str | None) -> dict[str, Any]:
    key = strategy_id or DEFAULT_GIT_STRATEGY
    if key not in GIT_STRATEGIES:
        raise ValueError(
            f"unknown git_strategy {key!r}; expected one of {', '.join(VALID_GIT_STRATEGIES)}"
        )
    return GIT_STRATEGIES[key]


def protected_branch_refs(strategy_id: str | None) -> frozenset[str]:
    spec = get_strategy(strategy_id)
    return frozenset(f"refs/heads/{branch}" for branch in spec["protected_branches"])


def default_deploy_environment(intake: dict[str, Any]) -> str:
    """Derive a non-speculative deployment promotion mode from purpose & strategy."""
    purpose_id = intake.get("project", {}).get("purpose_id")
    target = str(intake.get("stack", {}).get("deployment_target", "")).strip().lower()
    if purpose_id not in _DEPLOYABLE_PURPOSES or target in _NO_DEPLOY_TARGETS:
        return "none"
    strategy_id = intake.get("delivery", {}).get("git_strategy", DEFAULT_GIT_STRATEGY)
    return (
        "staging-and-production"
        if strategy_id == "git-flow-lite"
        else "production-only"
    )


def pre_commit_config_text(intake: dict[str, Any], *, has_checks: bool) -> str:
    """Generate a derived project's non-redundant local Git hook configuration."""
    strategy_id = intake["delivery"]["git_strategy"]
    spec = get_strategy(strategy_id)
    protected = ", ".join(spec["protected_branches"])
    lines = [
        "# Generated by bootstrap for this derived project.",
        f"# Git strategy: {strategy_id} (protected branches: {protected})",
        "# Non-redundant local hook contract:",
        "# - pre-commit: staged-only lightweight format/lint/secret checks (no heavy build/typecheck)",
        "# - commit-msg: Conventional Commits grammar check",
        "# - pre-push: protected-branch guard (via install-push-guard.sh) + fast local push checks",
        "default_install_hook_types:",
        "  - pre-commit",
        "  - commit-msg",
        "  - pre-push",
        "repos:",
        "  - repo: local",
        "    hooks:",
    ]
    if has_checks:
        lines += [
            "      - id: project-commit-checks",
            "        name: Staged lightweight commit checks",
            "        entry: python3 scripts/project/checks.py run --stage commit --staged",
            "        language: system",
            "        stages: [pre-commit]",
            "        pass_filenames: false",
        ]
    lines += [
        "      - id: conventional-commit-msg",
        "        name: Conventional Commit message format",
        "        entry: >-",
        '          python3 -c "import pathlib, re, sys;',
        "          line = next((l for l in pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').splitlines() if not l.startswith('#')), '');",
        "          rule = pathlib.Path('.cz.toml').read_text(encoding='utf-8').split('schema_pattern = ')[1].split(chr(39) * 3)[1];",
        "          ok = not line or line.startswith(('Merge ', 'Revert ')) or re.match(rule, line);",
        "          sys.exit(0 if ok else 'ERROR: the subject must be <type>(<scope>): <subject>; .cz.toml holds the types')\"",
        "        language: system",
        "        stages: [commit-msg]",
    ]
    if has_checks:
        lines += [
            "      - id: project-push-checks",
            "        name: Pre-push fast verification checks",
            "        entry: python3 scripts/project/checks.py run --stage push",
            "        language: system",
            "        stages: [pre-push]",
            "        pass_filenames: false",
            "        always_run: true",
        ]
    return "\n".join(lines) + "\n"


# Every generated pull request form asks who authorized the integration.
INTEGRATION_AUTHORIZATION = "- [ ] **Integration Authorization:** The human integration authorization is named here: the user's instruction for this pull request or a standing delegation. An agent's review is not that authorization. With more than one maintainer, also an approving review by a person other than the author. (통합을 승인한 사용자의 지시나 위임을 적음. 에이전트의 검토는 승인이 아님. 유지 관리자가 둘 이상이면 작성자가 아닌 사람의 승인 리뷰도 필요함)"


def pr_templates(intake: dict[str, Any]) -> dict[str, str]:
    """Generate strategy-aligned PR template(s) for a derived project."""
    strategy_id = intake["delivery"]["git_strategy"]
    spec = get_strategy(strategy_id)
    max_lines = spec["recommended_pr_max_lines"]
    templates: dict[str, str] = {}

    if strategy_id == "git-flow-lite":
        templates[".github/PULL_REQUEST_TEMPLATE.md"] = _pr_template_body(
            title="Feature / Fix Pull Request (`feature/* -> dev`)",
            strategy_id=strategy_id,
            target_note="일반 기능·수정·문서 PR은 통합 브랜치 `dev`를 대상으로 엽니다. 릴리스 승격(`dev -> main`)은 `release.md`, 긴급 수정(`hotfix/* -> main`)은 `hotfix.md` 템플릿을 사용하세요.",
            max_lines=max_lines,
            extra_checks=(
                "- [ ] **Branch Target:** `dev` 통합 브랜치를 대상으로 열었으며, 단일 논리 변경 단위(`<= 400줄` 권장)로 범위를 유지함",
                "- [ ] **Design & Logic Review:** 아키텍처 경계, 도메인 로직, 엣지케이스 및 단위 테스트 충분성을 점검함",
            ),
        )
        templates[".github/PULL_REQUEST_TEMPLATE/release.md"] = (
            "# Release Promotion PR (`dev -> main`)\n\n"
            "> **Git Strategy (`git-flow-lite`):** `dev`에서 이미 개별 코드 리뷰와 통합 검증을 마친 변경을 `main`으로 승격하는 경량 릴리스 승인 PR입니다. 기승인 기능의 스타일 재리뷰는 생략하고 통합 QA 증거·버전·롤백 준비도에 집중합니다.\n\n"
            "## Release Summary\n\n"
            "- **Target Version / Tag:** `vX.Y.Z`\n"
            "- **Included PRs / Changes:**\n"
            "  - #\n\n"
            "## Integration & Staging QA Evidence\n\n"
            "- [ ] `dev` 통합 빌드(`merge-build`) 및 불변 아티팩트 생성 성공 확인\n"
            "- [ ] 스테이징 통합/계약/스모크 QA 통과 및 미해결 장애 없음\n"
            "- [ ] 마이그레이션·환경 변수·호환성 변경 사항 점검 완료\n\n"
            "## Rollback & Operations Plan\n\n"
            "- **Rollback Trigger:**\n"
            "- **Rollback Procedure:** 이전 검증 완료 아티팩트 재배포 또는 Revert PR\n\n"
            "## Release Approval Checklist\n\n"
            "- [ ] CI 필수 상태 체크 통과 확인\n"
            f"{INTEGRATION_AUTHORIZATION}\n"
        )
        templates[".github/PULL_REQUEST_TEMPLATE/hotfix.md"] = (
            "# Emergency Hotfix PR (`hotfix/* -> main`)\n\n"
            "> **Git Strategy (`git-flow-lite` Fast-Track):** `main`에서 분기한 긴급 수정 PR입니다. 최소 수정 범위와 핵심 회귀·롤백 검증에 집중하며, `main` 병합 직후 **`dev` 역동기화 PR**을 반드시 생성합니다.\n\n"
            "## Incident / Root Cause\n\n"
            "- **Incident / Issue Ref:** #\n"
            "- **Root Cause:**\n"
            "- **Minimal Fix Scope (`<= 150줄` 권장):**\n\n"
            "## Fast-Track Regression & Verification\n\n"
            "- [ ] 장애 재현 케이스에 대한 회귀 테스트 추가 또는 검증 완료\n"
            "- [ ] `pr` CI 게이트 통과 및 영향 범위 외 불필요한 변경 배제 확인\n\n"
            "## Hotfix Approval\n\n"
            f"{INTEGRATION_AUTHORIZATION}\n\n"
            "## Post-Merge Sync & Rollback\n\n"
            "- [ ] **Back-sync to `dev`:** `main` 병합 직후 `dev`로 재사용 가능한 수정 사항을 역동기화 PR로 반영할 계획 수립\n"
            "- [ ] **Immediate Rollback Plan:**\n"
        )
    elif strategy_id == "github-flow":
        templates[".github/PULL_REQUEST_TEMPLATE.md"] = _pr_template_body(
            title="Pull Request (`feature/* -> main`, GitHub Flow)",
            strategy_id=strategy_id,
            target_note="이 저장소는 **GitHub Flow**를 사용합니다. `main` 병합이 곧 배포 후보가 되므로 기능·설계 리뷰와 운영 준비도(모니터링·롤백·호환성)를 함께 검토합니다.",
            max_lines=max_lines,
            extra_checks=(
                "- [ ] **Production Readiness:** `main` 병합 후 즉시 배포 가능하며 롤백·모니터링·하위 호환성 영향을 점검함",
                "- [ ] **Focused Scope:** `<= 300줄` 권장 단위로 변경을 유지함",
            ),
        )
    else:  # trunk-based
        templates[".github/PULL_REQUEST_TEMPLATE.md"] = _pr_template_body(
            title="Small-Batch Pull Request (`-> main`, Trunk-Based)",
            strategy_id=strategy_id,
            target_note="이 저장소는 **Trunk-Based Development**를 사용합니다. 수명이 1일 미만인 초소형 배치(`<= 150줄` 권장)로 통합하고, 미완성 기능은 반드시 Feature Flag(기본값 비활성) 뒤에 배치합니다.",
            max_lines=max_lines,
            extra_checks=(
                "- [ ] **Small Batch (`<= 150줄` 권장):** 신속한 동기/비동기 리뷰가 가능한 최소 단위임",
                "- [ ] **Feature Flag / Dark Launch:** 미완성·점진 배포 기능은 Feature Flag 뒤에 숨겨져 있으며 기본 비활성 상태에서 `main`이 항상 green임",
            ),
        )
    return templates


def _pr_template_body(
    *,
    title: str,
    strategy_id: str,
    target_note: str,
    max_lines: int,
    extra_checks: tuple[str, ...],
) -> str:
    extra = "\n".join(extra_checks)
    return (
        f"# {title}\n\n"
        f"> **Git Strategy:** `{strategy_id}` — PR 제목은 반드시 **Conventional Commits** 형식(`feat:`, `fix:`, `docs:`, `ci:` 등)을 따릅니다.\n"
        f"> {target_note}\n\n"
        "## Related Spec / Issue\n\n"
        "- **Spec Package:** [Link to `docs/03.specs/####-*/spec.md` or N/A]\n"
        "- **Issue (optional when known/available / 이슈, 확인 가능한 경우):** Resolves #\n\n"
        "## Summary\n\n"
        "- What & Why:\n\n"
        "## Validation Evidence\n\n"
        "실행한 명령어와 결과를 기재하세요 (로컬 검증과 CI 실행 결과를 구분).\n\n"
        "```bash\n"
        "# python scripts/project/checks.py run --stage pr\n"
        "```\n\n"
        "## Risk & Rollback\n\n"
        "- **Review Risk (`0004-independent-review.md` R2):** [low / medium / high]\n"
        "- **Rollback Plan:**\n\n"
        "## Review Checklist\n\n"
        f"> 자동으로 도는 검사는 `CONTRIBUTING.md`의 Code Review Guidelines에 있습니다. PR 크기는 `<= {max_lines}줄`을 권장합니다. 리뷰어는 **설계·권한 경계·도메인 로직·보안·롤백 안전성**에 집중합니다.\n\n"
        f"{extra}\n"
        "- [ ] **Reviewer Semantic Focus:** 엣지케이스·실패 경로·권한/신뢰 경계·하위 호환성을 실제 diff 기준으로 점검함\n"
        "- [ ] **Conditional Test Coverage:** For an active implementation stack, add the declared coverage threshold and the observed result; otherwise N/A.\n"
        f"{INTEGRATION_AUTHORIZATION}\n"
    )


def augment_codeowners(
    existing_text: str, intake: dict[str, Any], profiles: list[dict[str, Any]]
) -> str:
    """Name the project, and append its source & generated CI/check paths."""
    title = f"# CODEOWNERS — {intake['project']['name']}"
    existing_text = re.sub(r"\A# CODEOWNERS — .*", lambda _: title, existing_text)
    default_owner = "@your-org/maintainers"
    devops_owner = "@your-org/devops"
    rows = {}
    for line in existing_text.splitlines():
        path, *owners = line.partition("#")[0].split() or [""]
        if owners:
            rows[path] = " ".join(owners)
    devops_owner = rows.get("scripts/**", rows.get("*", devops_owner))
    default_owner = rows.get("*", default_owner)
    # `/a`, `a/` and `a/**` name one folder: a row of the user must stay the last one.
    named = {path.removesuffix("**").strip("/") for path in rows}
    marker = "# Derived project stack & strategy paths (generated by bootstrap)"
    if marker in existing_text:
        return existing_text
    extra_lines: list[str] = [
        "",
        marker,
        f"scripts/project/** {devops_owner}",
    ]
    # A release carries neither, so it has no row for them; bootstrap writes both.
    for generated in (".github/workflows/**", ".pre-commit-config.yaml"):
        if generated.removesuffix("/**") not in named:
            extra_lines.append(f"{generated} {devops_owner}")
    seen_roots: set[str] = set()
    for profile in profiles:
        pkg_root = profile.get("package_root", ".").strip("/")
        target = f"{pkg_root}/**" if pkg_root and pkg_root != "." else "src/**"
        if target not in seen_roots:
            seen_roots.add(target)
            extra_lines.append(f"{target} {default_owner}")
    if intake["delivery"]["git_strategy"] == "git-flow-lite":
        extra_lines.append(f".github/PULL_REQUEST_TEMPLATE/** {devops_owner}")
    return existing_text.rstrip("\n") + "\n" + "\n".join(extra_lines) + "\n"


PROJECT_SETUP = (
    "## Project Setup\n\n"
    "이 문서의 위 규칙은 이 프로젝트에 적용됩니다. 초기화가 선택한 Git 전략과 스택에 맞춰 Branch Strategy와 "
    "Code Review Guidelines, pre-commit 훅 설정, PR 템플릿{workflow} `CODEOWNERS`를 구성했습니다. "
    "선택은 `.agents/config/project-intake.json`에 기록되어 있습니다.\n"
)


CHECK_NAMES = {
    "format": "포맷",
    "lint": "린트",
    "typecheck": "타입체크",
    "functional-test": "기능 시험",
    "test": "단위 테스트",
}


def _check_name(check_id: str) -> str:
    kinds = (
        name for kind, name in CHECK_NAMES.items() if check_id.endswith(f"-{kind}")
    )
    return next(kinds, f"`{check_id}`")


def stage_checks(
    intake: dict[str, Any], profiles: list[dict[str, Any]], stage: str
) -> str:
    """What the project's own checks run at a stage; empty when nothing does."""
    each = [
        {
            _check_name(check["check_id"])
            for check in profile["checks"]
            if stage in check["stages"]
        }
        for profile in profiles
    ]
    found = set().union(*each)
    known = [name for name in CHECK_NAMES.values() if name in found]
    # A package of a monorepo may run at another stage what its neighbour runs here.
    names = [
        name if all(name in own for own in each) else f"{name}(일부 패키지)"
        for name in known + sorted(found - set(known))
    ]
    if stage in ("commit", "pr") and intake.get("project", {}).get("plugin"):
        names.append("플러그인 버전")
    if stage != "edit" and _scans(intake):
        names.append("시크릿 스캔")
    return "·".join(names)


def _scans(intake: dict[str, Any]) -> bool:
    chosen = intake.get("quality", {}).get("secret_scan")
    return chosen == "detect-secrets"  # pragma: allowlist secret


def customize_contributing(
    existing_text: str, intake: dict[str, Any], *, profiles: list[dict[str, Any]]
) -> str:
    """Adapt derived CONTRIBUTING.md Branch Strategy & Review sections to git_strategy."""
    strategy_id = intake["delivery"]["git_strategy"]
    spec = get_strategy(strategy_id)
    protected = " · ".join(f"`{b}`" for b in spec["protected_branches"])
    base_branch = spec["integration_branch"]
    review_lanes = "\n".join(spec["review_lanes"])
    size = f"PR 크기는 `<= {spec['recommended_pr_max_lines']}줄`을 권장합니다."
    has_checks = bool(profiles) or _scans(intake)
    private = intake.get("project", {}).get("visibility") == "private"
    edit, commit, push, pr = (
        stage_checks(intake, profiles, stage)
        for stage in ("edit", "commit", "push", "pr")
    )
    steps = []
    if edit:
        steps.append(
            f"- 개발 중: `python scripts/project/checks.py run --stage edit` ({edit})"
        )
    at_commit = (
        f"설치된 훅이 {commit} 검사와 커밋 제목 검사를"
        if commit
        else "설치된 `commit-msg` 훅이 커밋 제목 검사를"
    )
    steps.append(f"- 커밋 시점: {at_commit} 자동 수행 (동일 검사 수동 반복 금지)")
    steps.append(
        f"- 푸시 시점: `pre-push` 훅이 보호 브랜치({protected}) 직접 푸시를 차단"
        + (f"하고 {push} 실행(`--stage push`)" if push else "")
    )
    automated = "커밋 제목 검사는 로컬 훅이 자동 수행합니다."
    if has_checks:
        steps.append(
            f"- PR 시점: `project-ci.yml`이 PR Triage와 {pr} 실행(`--stage pr`)"
            + (
                ". 실행기를 등록하고 그 파일의 트리거를 켜기 전에는 수동으로 시작하며, "
                "그때 Triage는 돌지 않음"
                if private
                else ""
            )
        )
        automated = (
            f"커밋 제목 검사는 로컬 훅이, {pr} 검사와 PR 크기 Triage는 CI가 수행합니다."
        )
    if has_merge_work(profiles):
        steps.append(
            "- Merge / 배포 시점: 통합 브랜치 반영 시 1회 빌드(`--stage merge`, Build Once) 후 "
            "검증된 아티팩트를 승격 배포(중복 단위 테스트 생략)"
        )
    if _scans(intake):
        steps.append(
            "- Merge 뒤: 시크릿 스캔을 한 번 더 실행"
            + ("(트리거를 켠 뒤부터)" if private else "")
            + ". 이미 올라간 값을 찾아 줄 뿐 막지는 못함"
        )
    checks_note = "\n".join(steps)
    # Quick Start speaks of the template's branches and hooks until here.
    for told, own in (
        ("`dev` 브랜치에서 [", f"`{base_branch}` 브랜치에서 ["),
        (
            "설치된 `pre-commit`·`commit-msg` 훅이 포맷·린트·시크릿·변경 영향 검사를",
            at_commit,
        ),
        ("훅이 `main`/`dev` 직접 푸시", f"훅이 {protected} 직접 푸시"),
    ):
        existing_text = existing_text.replace(told, own, 1)

    branch_block = (
        "## Branch Strategy\n\n"
        f"> **Selected Git Strategy:** `{strategy_id}` — {spec['name']}\n\n"
        "```\n"
        f"{spec['branch_diagram']}\n"
        "```\n\n"
        f"- 보호 브랜치({protected})에는 직접 push 금지 — PR-only.\n"
        f"- 일반 작업 브랜치는 `{base_branch}`에서 분기합니다.\n"
        f"- 병합 정책: {spec['merge_policy']}\n"
        "- 단계별 비중복 검증 흐름:\n"
        f"{checks_note}\n"
        "- 브랜치 상세 규칙: [`docs/00.workspace/03.process/0006-git-workflow.md`](docs/00.workspace/03.process/0006-git-workflow.md)\n"
    )
    review_block = (
        "## Code Review Guidelines\n\n"
        f"- **자동화 vs 휴먼 리뷰 역할 분리:** {automated} {size}\n"
        "- **휴먼·독립 리뷰 집중 영역:** 아키텍처·설계 경계, 도메인 로직, 보안/신뢰 경계, 하위 호환성, 롤백 안전성에 집중합니다.\n"
        f"- **전략별 리뷰 기준 (`{strategy_id}`, 목표 SLA: {spec['review_sla']}):**\n"
        f"{review_lanes}\n"
        "- **소유자 지정 (`CODEOWNERS`):** `.github/CODEOWNERS`의 경로별 소유자 리뷰를 유지하고, GitHub 저장소 설정에서 보호 브랜치 Ruleset과 Required Status Checks를 활성화하세요.\n"
        "- **병합 승인 조건:** 동일 HEAD 커밋에 대한 필수 CI 체크 통과 + 사용자의 통합 승인(이 PR에 대한 지시 또는 위임). 유지 관리자가 둘 이상이면 작성자가 아닌 사람의 승인 리뷰도 필요합니다(자동 리뷰·에이전트 출력은 승인이 아님, `--admin` 강제 병합 금지).\n"
    )

    updated = re.sub(
        r"(?ms)^## Branch Strategy\n.*?(?=^## Commit Convention\n)",
        branch_block + "\n",
        existing_text,
        count=1,
    )
    updated = re.sub(
        r"(?ms)^## Code Review Guidelines\n.*?(?=^## Documentation Standards\n)",
        review_block + "\n",
        updated,
        count=1,
    )
    # The template says there that its rules are its own; here they are the project's.
    return re.sub(
        r"(?ms)^## For New Projects \(Derived Repositories\)\n.*?(?=^- )",
        PROJECT_SETUP.format(workflow=", `project-ci.yml`과" if has_checks else "과")
        + "\n",
        updated,
        count=1,
    )


def has_merge_work(profiles: list[dict[str, Any]]) -> bool:
    return any(
        "merge" in check["stages"]
        for profile in profiles
        for check in profile["checks"]
    ) or any(profile.get("build_outputs") for profile in profiles)


def artifact_paths(profiles: list[dict[str, Any]]) -> list[str]:
    """Every build output; a binding holds them relative to the repository."""
    return list(dict.fromkeys(p for b in profiles for p in b.get("build_outputs", ())))


def workflow_preamble(
    intake: dict[str, Any],
    profiles: list[dict[str, Any]],
    *,
    private: bool,
    gradle_jdk: str,
) -> list[str]:
    delivery = intake["delivery"]
    strategy_id = delivery.get("git_strategy", DEFAULT_GIT_STRATEGY)
    deploy_env = delivery.get("deploy_environment", "none")
    spec = get_strategy(strategy_id)
    pr_branches = list(spec["pr_branches"])
    merge_branches = list(spec["merge_branches"])
    after = [
        "# The merge-stage secret scan runs after the push: it detects a leaked secret and",
        "# does not prevent it; the commit and push hooks prevent.",
    ]
    header = [
        "# Generated by bootstrap from .agents/config/project-intake.json.",
        f"# Git strategy: {strategy_id} (PR: {', '.join(pr_branches)}; merge: {', '.join(merge_branches)}; deploy: {deploy_env})",
        "# Non-redundant 5-stage separation:",
        "# - pull_request: pr-triage + checks-<os> (--stage pr: the checks the binding lists)",
        "# - push (merge): merge-build (--stage merge: Build Once + upload immutable artifact)",
        "# - deploy-promote: downloads the artifact and checks that it is present.",
        "#   Nothing is deployed until the project adds its own deploy step.",
        *(after if _scans(intake) else []),
        "# Limits: merge-build only builds; nothing tests the merged result, and a burst",
        "# of pushes can skip intermediate commits (concurrency keeps one pending run).",
    ]
    if private:
        header += [
            "# Private project: jobs use this repository's own self-hosted runners and",
            "# start only by manual dispatch. After registering a runner with the labels",
            "# below, enable the strategy triggers commented here:",
            "#   pull_request:",
            f"#     branches: [{', '.join(pr_branches)}]",
            "#   push:",
            f"#     branches: [{', '.join(merge_branches)}]",
        ]
        if any("jdk" in p["toolchain"] for p in profiles):
            header += [
                f"# JVM profiles: every runner needs JDK {gradle_jdk} or later on PATH for",
                "# Gradle itself; Gradle provisions the build toolchain it names.",
            ]
    trigger = (
        ["on:", "  workflow_dispatch:"]
        if private
        else [
            "on:",
            "  pull_request:",
            "    branches:",
            *[f"      - {branch}" for branch in pr_branches],
            "  push:",
            "    branches:",
            *[f"      - {branch}" for branch in merge_branches],
            "  workflow_dispatch:",
        ]
    )
    return [
        *header,
        "name: Project CI",
        *trigger,
        "concurrency:",
        "  group: ${{ github.workflow }}-${{ github.event_name }}-${{ github.event.pull_request.number || github.ref }}",
        "  cancel-in-progress: ${{ github.event_name == 'pull_request' }}",
        "permissions:",
        "  contents: read",
        "jobs:",
    ]


def triage_job_lines(
    *,
    runs_on: str,
    private: bool,
    python: str,
    checkout: str,
    setup_python: str,
    triage_cmd: str,
) -> list[str]:
    steps = [
        f"      - uses: {checkout}",
        "        with:",
        "          persist-credentials: false",
        "          fetch-depth: 0",
    ]
    if not private:
        steps += [
            f"      - uses: {setup_python}",
            "        with:",
            '          python-version: "3.14"',
        ]
    # The check and its policy run from a checkout of the base, never from the bot's
    # own commit; the script reads the event from its environment.
    event = "github.event.pull_request"
    steps += [
        "      - name: Check out the base for the bot PR check",
        f"        uses: {checkout}",
        "        with:",
        "          persist-credentials: false",
        f"          ref: ${{{{ {event}.base.sha }}}}",
        "          path: .base",
        "      - name: Bot PR check",
        "        env:",
        f"          BASE_SHA: ${{{{ {event}.base.sha }}}}",
        f"          HEAD_SHA: ${{{{ {event}.head.sha }}}}",
        f"          PR_AUTHOR: ${{{{ {event}.user.login }}}}",
        f"          PR_AUTHOR_ID: ${{{{ {event}.user.id }}}}",
        f"          PR_AUTHOR_TYPE: ${{{{ {event}.user.type }}}}",
        f"          PR_HEAD_REPO: ${{{{ {event}.head.repo.full_name }}}}",
        "          PR_BASE_REPO: ${{ github.repository }}",
        "          PR_HEAD_REF: ${{ github.head_ref }}",
        "          PR_BASE_REF: ${{ github.base_ref }}",
        f"          PR_UPDATED_AT: ${{{{ {event}.updated_at }}}}",
        f"        run: {python} -I .base/scripts/lib/dependency_bot_pr.py",
        "      - name: PR Review Triage Summary",
        f"        run: {triage_cmd}",
    ]
    return [
        "  pr-triage:",
        "    name: PR Review Triage",
        "    if: github.event_name == 'pull_request'",
        f"    runs-on: {runs_on}",
        "    timeout-minutes: 10",
        "    permissions:",
        "      contents: read",
        "    steps:",
        *steps,
    ]


def merge_and_deploy_job_lines(
    intake: dict[str, Any],
    profiles: list[dict[str, Any]],
    *,
    runs_on: str,
    private: bool,
    merge_steps: list[str],
    merge_cmd: str,
    deploy_cmd: str,
    checkout: str,
    setup_python: str,
    upload_artifact: str,
    download_artifact: str,
    packages: bool = False,
) -> list[str]:
    scan = intake["quality"]["secret_scan"] != "none"
    build = has_merge_work(profiles)
    if not (build or scan):
        return []
    # A scan-only job claims no build: it runs after the push and detects a leak.
    title = (
        "Merge Build (Build Once)"
        if build
        else "Merge Secret Scan (detects after the push)"
    )
    artifacts = artifact_paths(profiles)
    steps = [
        *merge_steps,
        f"      - name: {title}",
        # A failed installation must not hide what the secret scan finds.
        *(["        if: ${{ !cancelled() }}"] if packages else []),
        f"        run: {merge_cmd}",
    ]
    if artifacts:
        steps += [
            f"      - uses: {upload_artifact}",
            "        with:",
            "          name: build-artifact-${{ github.sha }}",
            "          path: |",
            *[f"            {path}" for path in artifacts],
            "          retention-days: 7",
            "          if-no-files-found: error",
        ]
        if any(part.startswith(".") for p in artifacts for part in p.split("/")):
            # The action leaves a folder such as .next/ out unless asked.
            steps.append("          include-hidden-files: true")
            # Next.js rebuilds its cache; the build runs without it.
            caches = [f"!{p}cache" for p in artifacts if p.endswith(".next/")]
            at = steps.index("          retention-days: 7")
            steps[at:at] = [f"            {path}" for path in caches]
    lines = [
        "  merge-build:",
        f"    name: {title}",
        "    if: github.event_name == 'push' || github.event_name == 'workflow_dispatch'",
        f"    runs-on: {runs_on}",
        "    timeout-minutes: 120",
        "    permissions:",
        "      contents: read",
        *(["      packages: read"] if packages else []),
        "    steps:",
        *steps,
    ]
    deploy_env = intake["delivery"].get("deploy_environment", "none")
    if deploy_env != "none" and artifacts:
        env_expr = (
            "${{ github.ref_name == 'main' && 'production' || 'staging' }}"
            if deploy_env == "staging-and-production"
            else "production"
        )
        deploy_steps = [
            f"      - uses: {checkout}",
            "        with:",
            "          persist-credentials: false",
        ]
        if not private:
            deploy_steps += [
                f"      - uses: {setup_python}",
                "        with:",
                '          python-version: "3.14"',
            ]
        deploy_steps += [
            f"      - uses: {download_artifact}",
            "        with:",
            "          name: build-artifact-${{ github.sha }}",
            "          path: .deploy-artifact",
            "      - name: Check Artifact Presence (nothing is deployed)",
            f"        run: {deploy_cmd}",
        ]
        lines += [
            "  deploy-promote:",
            "    name: Artifact Check (nothing is deployed)",
            "    needs: merge-build",
            "    if: github.event_name == 'push'",
            f"    environment: {env_expr}",
            f"    runs-on: {runs_on}",
            "    timeout-minutes: 30",
            "    permissions:",
            "      contents: read",
            "    steps:",
            *deploy_steps,
        ]
    return lines
