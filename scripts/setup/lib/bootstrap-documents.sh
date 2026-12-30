#!/usr/bin/env bash
# SOURCE_TREES: tests scripts/lib
# Source-only bootstrap-documents responsibilities for bootstrap-project.sh.

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  echo "Error: bootstrap-documents is source-only; run scripts/setup/bootstrap-project.sh." >&2
  exit 2
fi

introduce() {
  local file="$REPO_ROOT/$1" old="$2" new="$3"
  if [[ ! -f "$file" || "$(< "$file")" != *"$old"* ]]; then
    return 0
  fi
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] $file: introduce the project, not the template"
  else
    replace_file_literal "$file" "$old" "$new"
  fi
}

# A project created from the template is not a template.
introduce_project() {
  introduce AGENTS.md \
    "is a language-agnostic, AI-native template for governed autonomous SDLC work." \
    "is a project run as governed autonomous SDLC work."
  introduce README.md \
    "> 언어와 프레임워크를 강제하지 않는 AI-native 프로젝트 거버넌스 템플릿." \
    "> 문서와 검증을 갖춘 자율 SDLC로 운영하는 프로젝트."
  introduce README.md \
    "- 이 템플릿에서 새 저장소를 시작하는 프로젝트 소유자" \
    "- 이 프로젝트의 소유자"
  introduce README.md \
    "는 새 프로젝트가 복제해 사용할 수 있는 language-agnostic,
governed autonomous SDLC workspace입니다. 애플리케이션 스택 대신 문서 생명주기, AI agent
진입점, 검증 명령, Git/CI 경계, 재사용 가능한 문서 양식을 제공합니다.

| 브랜치 | 역할 | 담는 것 |
| --- | --- | --- |
| \`main\` | 다른 프로젝트의 시작점 | 새 프로젝트에 필요한 것만 담고 버전을 붙여 발행합니다. 여기서 직접 개발하지 않습니다. |
| \`dev\` | \`main\`을 위한 개발과 유지보수 | 템플릿의 기능을 고도화하고 유지보수하며, 그 기록과 검사를 갖습니다. 검증한 배포본으로만 \`main\`에 갑니다. |

새 프로젝트는 \`main\`에서 시작합니다. product와 stack intake를 완료한 뒤 Stage 01 요구사항부터 씁니다." \
    "는 거버넌스 템플릿에서 시작한 프로젝트입니다. 제품의 목적과
범위는 Stage 01 요구사항(\`docs/01.requirements/\`)에, 선택한 스택은 초기화 기록
(\`.agents/config/project-intake.json\`)에 있습니다. 문서 생명주기, AI agent 진입점, 검증
명령, Git/CI 경계, 재사용 가능한 문서 양식은 템플릿에서 물려받았습니다."
  introduce README.md \
    "새 프로젝트에서는 [Project Initialization Intake](docs/00.workspace/03.process/0008-project-initialization-intake.md)를
완료하고 [Repo Bootstrap](.agents/skills/repo-bootstrap/SKILL.md)의 순서대로 초기화를 미리 실행해 검토한 뒤
실제로 실행합니다. 생성된 Stage 01 draft를 프로젝트 사실로 채우고, upstream 문서가 승인될 때만
다음 stage 문서를 만듭니다.

\`main\`에서 새 프로젝트를 생성·초기화(\`bootstrap\`)할 때는 워크스페이스 목적(\`purpose_id\`)과 팀 환경에 맞춰 \`delivery.git_strategy\`(\`git-flow-lite\` 기본 / \`github-flow\` / \`trunk-based\`)를 선택할 수 있으며, 선택한 전략에 연동된 로컬 pre-commit 훅 설정, 전략별 PR 템플릿·\`CODEOWNERS\`, 5단계 비중복 CI/CD(\`edit\` → \`commit --staged\` → \`push\`/\`pr\` → \`merge\` Build-Once → \`deploy\` 승격)가 일관되게 생성됩니다. 선택 기준과 단계별 매트릭스는 [Git Workflow](docs/00.workspace/03.process/0006-git-workflow.md)와 [CI/CD Workflow](docs/00.workspace/03.process/0001-ci-cd-workflow.md)를 따릅니다." \
    "이 저장소의 초기화는 끝났으며 다시 실행하지 않습니다. 고른 값은 초기화 기록
(\`.agents/config/project-intake.json\`)에 있습니다. Stage 01 요구사항의 초안을 프로젝트의 사실로 채우고,
상위 문서가 승인될 때만 다음 단계의 문서를 만듭니다. 스택을 골랐다면 처음 한 번 \`python scripts/project/checks.py lock\`으로
잠금 파일을 만들어 커밋합니다. 브랜치와 검사의 순서는 [CONTRIBUTING.md](CONTRIBUTING.md)를 따릅니다."
  introduce .agents/knowledge/project-map.md \
    "A language-agnostic template for governed agent work. Its product is the
governance system and its checks, not an application. The maintenance toolchain
is Python and Bash; that is what maintains the template and is not a declared
application stack for a project derived from it." \
    "A project created from a governance template. Its product is described by its
requirements (\`docs/01.requirements/\`) and its stack by the intake record
(\`.agents/config/project-intake.json\`). The Python and Bash tools under
\`scripts/\` maintain the governance system and are not the application stack."
  introduce mkdocs.yml \
    "site_description: Language-agnostic AI-native project governance template with no default application stack" \
    "site_description: Requirements, design, decisions and operations of this project"
  introduce .github/repository-surface.md \
    "이 디렉터리는 최소 구성의 언어 중립 governance template을 위한 GitHub 전용
metadata를 보관합니다. 기본 application stack을 전제하지 않고 저장소
governance를 설명하고 검증합니다." \
    "이 디렉터리는 이 프로젝트의 GitHub 전용 metadata를 보관하며, 저장소
governance를 설명하고 검증합니다."
  introduce scripts/README.md \
    "는 이 언어 무관(language-agnostic) 프로젝트 템플릿의 활성 자동화 서페이스입니다." \
    "는 이 프로젝트의 활성 자동화 서페이스입니다."
}

replace_project_name() {
  local target_file="$1"
  bootstrap_assert_no_symlink_components "$target_file"
  if ! grep -qF "Project-Template" "$target_file"; then
    return 0
  fi
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] $target_file: Project-Template -> $PROJECT_NAME"
  else
    echo "  Processing $target_file"
    replace_file_literal "$target_file" "Project-Template" "$PROJECT_NAME"
  fi
}

codeowner_value() {
  local value="$1"
  if [[ "$value" == @* ]]; then
    printf '%s' "$value"
  else
    printf '%s/%s' "${CODEOWNERS_PREFIX%/}" "$value"
  fi
}

replace_github_metadata() {
  local owner_repo=""
  local maintainers=""
  local architects=""
  local planners=""
  local devops=""
  local security=""

  if [[ -z "$GITHUB_OWNER" && -z "$SECURITY_EMAIL" && -z "$CODEOWNERS_PREFIX" ]]; then
    echo "GitHub metadata placeholders retained by explicit --allow-template-github-placeholders."
    return 0
  fi

  echo "Replacing GitHub metadata placeholders..."
  if [[ -n "$GITHUB_OWNER" ]]; then
    owner_repo="$GITHUB_OWNER/$GITHUB_REPO"
  fi
  if [[ -n "$CODEOWNERS_PREFIX" ]]; then
    maintainers=$(codeowner_value "$MAINTAINERS_TEAM")
    architects=$(codeowner_value "$ARCHITECTS_TEAM")
    planners=$(codeowner_value "$PLANNERS_TEAM")
    devops=$(codeowner_value "$DEVOPS_TEAM")
    security=$(codeowner_value "$SECURITY_TEAM")
  fi

  while IFS= read -r -d '' f; do
    if [[ -n "$owner_repo" ]]; then
      replace_literal "$f" "OWNER/REPO" "$owner_repo"
      replace_literal "$f" "<owner>/<repo>" "$owner_repo"
      replace_literal "$f" "<org>/<repo>" "$owner_repo"
    fi
    if [[ -n "$SECURITY_EMAIL" ]]; then
      replace_literal "$f" "security@example.com" "$SECURITY_EMAIL"
    fi
    if [[ -n "$CODEOWNERS_PREFIX" ]]; then
      replace_literal "$f" "@your-org/maintainers" "$maintainers"
      replace_literal "$f" "@your-org/architects" "$architects"
      replace_literal "$f" "@your-org/planners" "$planners"
      replace_literal "$f" "@your-org/devops" "$devops"
      replace_literal "$f" "@your-org/security" "$security"
      replace_literal "$f" "@your-org/" "${CODEOWNERS_PREFIX%/}/"
      replace_literal "$f" "your-github-username-or-team" "${maintainers#@}"
    fi
  done < <(find "$REPO_ROOT/.github" -type f -print0)
}
bootstrap_replace_project_documents() {
# find -path reads the root as a pattern, so its glob characters are escaped.
local root_pattern
root_pattern=$(printf '%s' "$REPO_ROOT" | sed 's/[][*?\\]/\\&/g')
# Find all relevant files (ignoring .git, node_modules, .venv)
echo "Replacing project identity placeholders..."
introduce_project
while IFS= read -r -d '' f; do
  replace_project_name "$f"
done < <(find "$REPO_ROOT" -type f \
  -not -path "*/.git/*" \
  -not -path "*/node_modules/*" \
  -not -path "*/.next/*" \
  -not -path "*/dist/*" \
  -not -path "*/build/*" \
  -not -path "*/.venv/*" \
  -not -path "*/.workspace/*" \
  -not -path "*/graphify-out/*" \
  -not -path "*/.agent-work/*" \
  -not -path "*/.claude/*" \
  -not -path "$root_pattern/.agents/*" \
  -not -path "$root_pattern/docs/00.workspace/*" \
  -not -path "$root_pattern/scripts/*" \
  -not -path "*/docs/99.templates/*" \
  -not -path "*/bootstrap-project.sh" \
  -not -path "$root_pattern/.project-template.json" \
  \( -name "*.md" -o -name "*.json" -o -name "*.yaml" -o -name "*.yml" -o -name "*.toml" -o -name "*.py" -o -name "*.dart" -o -name "Dockerfile" \) \
  -print0)

rebind_workspace_scopes
initialize_local_glossary
replace_github_metadata
}

rebind_workspace_scopes() {
  local target
  local records=()
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] docs/00.workspace: bind workspace scope headers to $PROJECT_NAME"
    return 0
  fi
  while IFS= read -r -d '' target; do
    bootstrap_assert_no_symlink_components "$target" || return
    records+=("$target" "workspace-scope" 1 "$PROJECT_NAME")
  done < <(find "$REPO_ROOT/docs/00.workspace" -type f -name "*.md" -print0)
  bootstrap_publish_many "${records[@]}"
}

initialize_local_glossary() {
  local glossary="$REPO_ROOT/docs/00.workspace/01.project/0002-glossary.md"
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] docs/00.workspace/01.project/0002-glossary.md: bind $PROJECT_NAME as a derived workspace"
    return 0
  fi
  python3 -B - "$REPO_ROOT" "$PROJECT_NAME" <<'PY' | bootstrap_write_stream "$glossary"
import json
import re
import sys
from pathlib import Path

root, name = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(root / "scripts/lib"))
from common_document import profile_binding, role_view

registry = json.loads((root / "docs/99.templates/registry.json").read_text())
profile = next(row for row in registry["profiles"] if row["id"] == "governance:workspace-glossary")
relative = "docs/00.workspace/01.project/0002-glossary.md"
logical_form = role_view((root / profile["template"]).read_text(encoding="utf-8"))
original = (root / relative).read_text(encoding="utf-8")
metadata = re.match(r"\A---\n(?P<fields>.*?)\n---\n", original, re.S)
if metadata is None or profile["targets"] != [relative]:
    sys.exit("Error: local glossary owner does not match its registered profile")
title = f"{name} Workspace Glossary"
fields, changed = re.subn(r"^title: .+$", lambda _: "title: " + json.dumps(title), metadata["fields"], flags=re.M)
if changed != 1:
    sys.exit("Error: local glossary title is missing or ambiguous")
# Source-Task authorization belongs to the maintained instance, not this new binding.
fields = re.sub(r"^initial_authorization:.*(?:\n|\Z)", "", fields, flags=re.M).rstrip("\n")
scope = json.dumps({"subject": name, "layer": profile_binding(root, profile["id"], relative)["scope_layer"]}, ensure_ascii=False)
fields, changed = re.subn(r"^scope:.*$", lambda _: "scope: " + scope, fields, flags=re.M)
if changed != 1:
    sys.exit("Error: local glossary scope is missing or ambiguous")

def cell(value):
    return " ".join(value.split()).replace("|", "\\|")

header = "| Term ID | Term | Korean | Definition | Not to Confuse | Policy Owner | Contract Version |"
if header not in logical_form:
    sys.exit("Error: registered local glossary table is unsupported by bootstrap")
policy = "[Project Initialization Intake](../03.process/0008-project-initialization-intake.md)"
sections = {
    "Purpose": "이 파생 워크스페이스의 정체성 바인딩을 기록합니다. 공통 의미는 [Repository Vocabulary](../../../.agents/knowledge/glossary.md)가 소유하며, 이 지역 바인딩은 그것을 다시 정의하지 않습니다.",
    "Scope": f"프로젝트 {cell(name)}과(와) 그 [정체성 매니페스트](../../../.project-template.json)에 적용합니다. 초기화가 검토된 프로젝트 이름과 파생 작업환경 모드를 결속합니다. 제품 요구사항과 애플리케이션 스택의 결정은 그 소유자에게 남습니다.",
    "Local Extensions": (
        header + "\n| --- | --- | --- | --- | --- | --- | --- |\n"
        f"| LOCAL-WORKSPACE-NAME | Workspace identity name | 작업환경 식별 이름 | 범위: 이 파생 워크스페이스. 정체성 매니페스트가 project_name을 {cell(name)}에 결속합니다. | 공통 제품 정의; 브랜치 이름 | {policy} | None |\n"
        f"| LOCAL-ACTIVE-MODE | Active workspace binding mode | 현재 작업환경 바인딩 모드 | 범위: 이 워크스페이스의 정체성 매니페스트. `workspace_mode=derived`는 초기화와 접수를 마친 개별화를 기록합니다. | Derived project(LOCAL-DERIVED-PROJECT); 채택한 애플리케이션 스택 | {policy} | None |"
    ),
    "Maintenance": "이 지역 바인딩은 Governance Architect가 소유합니다. 정책 소유자와 [Versioning 정책](../03.process/0012-versioning.md)을 거쳐 고칩니다. 지역 행은 Contract Version에 None을 쓰고, 공통 정의는 Repository Vocabulary에서 바꿉니다.",
    "References": "- [Repository Vocabulary](../../../.agents/knowledge/glossary.md)\n- [Project Initialization Intake](../03.process/0008-project-initialization-intake.md)\n- [Workspace Project Map](README.md)",
}
if set(profile["required_sections"]) != set(sections) or re.findall(r"^## (.+)$", logical_form, re.M) != profile["required_sections"]:
    sys.exit("Error: registered local glossary sections are unsupported by bootstrap")
output = ["---", fields, "---", "", f"# {title}", ""]
for section in profile["required_sections"]:
    output.extend([f"## {section}", "", sections[section], ""])
pending = "\n".join(output).rstrip() + "\n"
sys.stdout.write(pending)
PY
}

reset_stage_history() {
  echo "Resetting template stage history for derived project..."
  local skeleton_readmes
  skeleton_readmes=$(bootstrap_distribution_inventory allowed-files) || return
  local kept_files
  kept_files=$(bootstrap_distribution_inventory kept-files) || return
  local stage_dirs
  stage_dirs=$(bootstrap_distribution_inventory content-dirs) || return

  local content_dir
  while IFS= read -r content_dir; do
    local stage="${content_dir#docs/}"
    local stage_dir="$REPO_ROOT/docs/$stage"
    bootstrap_assert_no_symlink_components "$stage_dir"
    [[ -d "$stage_dir" ]] || continue

    if [[ "$DRY_RUN" == "true" ]]; then
      echo "  [DRY] Reset docs/$stage to README-only stage state"
      continue
    fi

    while IFS= read -r -d '' file_path; do
      rel_path="${file_path#"$REPO_ROOT"/}"
      if [[ "$rel_path" == "docs/$stage/README.md" || $'\n'"$kept_files"$'\n' == *$'\n'"$rel_path"$'\n'* ]]; then
        continue
      fi
      bootstrap_assert_no_symlink_components "$file_path"
      rm -f "$file_path"
    done < <(find "$stage_dir" -type f -print0)

    find "$stage_dir" -depth -type d -empty ! -path "$stage_dir" -delete
    # Refresh all retained guides together after history removal.
  done <<< "$stage_dirs"
  if [[ "$DRY_RUN" != "true" ]]; then
    local guide_stages=()
    while IFS= read -r readme; do
      readme="${readme#docs/}"
      guide_stages+=("${readme%/README.md}")
    done <<< "$skeleton_readmes"
    run_readme_updater --reset-history "${guide_stages[@]}"
  fi
}

write_intake_document() {
  local intake_doc registry_path
  intake_doc="$REPO_ROOT/docs/01.requirements/0001-project-intake.md"
  registry_path="$REPO_ROOT/docs/99.templates/registry.json"
  bootstrap_assert_no_symlink_components "$intake_doc"

  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] Create docs/01.requirements/0001-project-intake.md from the registered sdlc:requirement profile"
    echo "  [DRY] docs/99.templates/registry.json: issued high-water -> REQ 1"
    return 0
  fi

  [[ -f "$registry_path" ]] || {
    echo "ERROR: document registry is missing: $registry_path" >&2
    return 1
  }
  python3 - \
    "$REPO_ROOT" "$registry_path" \
    "docs/01.requirements/0001-project-intake.md" "$PROJECT_NAME" \
    "$DESCRIPTION" "$PRODUCT_PURPOSE" "$TARGET_USERS" "$CORE_FEATURES" \
    "$SUCCESS_CRITERIA" "$DATA_CONSTRAINTS" "$SECURITY_CONSTRAINTS" \
    "$EXTERNAL_SERVICES" "$ENVIRONMENTS" "$OBSERVABILITY" "$SLO_NEEDED" \
    "$APP_TYPE" "$LANGUAGE_STACK" "$FRAMEWORK_STACK" "$RUNTIME_STACK" \
    "$PACKAGE_MANAGER" "$DATABASE_STACK" "$DEPLOYMENT_TARGET" "$CI_TARGET" \
    "$RELEASE_MODEL" "${GIT_STRATEGY:-git-flow-lite}" "${DEPLOY_ENVIRONMENT:-none}" \
    "$INTAKE_FILE" <<'PY' | bootstrap_write_stream "$intake_doc"
import datetime as dt
import fnmatch
import json
import re
import sys
from pathlib import Path

(
    root_text,
    registry_text,
    target_text,
    project_name,
    description,
    purpose,
    target_users,
    core_features,
    success_criteria,
    data_constraints,
    security_constraints,
    external_services,
    environments,
    observability,
    slo_needed,
    app_type,
    language_stack,
    framework_stack,
    runtime_stack,
    package_manager,
    database_stack,
    deployment_target,
    ci_target,
    release_model,
    git_strategy,
    deploy_environment,
    intake_file,
) = sys.argv[1:]

root = Path(root_text)
registry_path = Path(registry_text)
relative_target = target_text
sys.path.insert(0, str(root / "scripts/lib"))
from common_document import profile_binding


def fail(message: str) -> "None":
    raise SystemExit(f"ERROR: {message}")


def cell(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).replace("|", "\\|") or "Unresolved"


registry_data = json.loads(registry_path.read_text(encoding="utf-8"))
matches = [item for item in registry_data.get("profiles", []) if item.get("id") == "sdlc:requirement"]
if len(matches) != 1:
    fail("registry must contain exactly one sdlc:requirement profile")
profile = matches[0]
if not any(fnmatch.fnmatchcase(relative_target, pattern) for pattern in profile["targets"]):
    fail("bootstrap Requirement Package seed path does not match the registered target")
template = root / profile["template"]
if not template.is_file():
    fail(f"registered Requirement Package form is missing: {profile['template']}")

intake_note = "No separate intake file was supplied."
if intake_file:
    source = Path(intake_file)
    try:
        source_text = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        fail(f"cannot read intake source: {error}")
    intake_note = "Source intake:\n\n> " + source_text.strip().replace("\n", "\n> ")

content_by_section = {
    "Overview": (
        f"This draft Requirement Package records the reviewed initialization inputs for "
        f"{project_name}. It authorizes no downstream decision until review.\n\n"
        f"Product purpose: {cell(purpose)}"
    ),
    "Problem and Goals": (
        f"Problem: {cell(description)}\n\n"
        "| Kind | Statement |\n| --- | --- |\n"
        f"| Goal | {cell(success_criteria)} |\n"
        f"| Intended capability | {cell(core_features)} |"
    ),
    "Stakeholders / Personas / Use Cases": (
        "| Stakeholder or persona | Need | Primary use case | Decision boundary |\n"
        "| --- | --- | --- | --- |\n"
        f"| Target users | {cell(target_users)} | Use the scoped capabilities | Product Manager review |\n"
        "| Project owner | Confirm scope, stack, security, and downstream transitions | Govern delivery from reviewed requirements | Human approval |"
    ),
    "Scope and Non-goals": (
        "| Kind | Statement |\n| --- | --- |\n"
        f"| In scope | {cell(core_features)} |"
    ),
    "Functional Requirements": (
        "| Requirement ID | Statement | Rationale | Acceptance | Priority |\n| --- | --- | --- | --- | --- |\n"
        "| REQ-0001-FR-0001 | Preserve reviewed intake before downstream authoring. | Bootstrap inputs | AC-001 | must |\n"
        f"| REQ-0001-FR-0002 | Deliver the scoped capabilities: {cell(core_features)} | Product review | none | must |\n"
        "| REQ-0001-FR-0003 | Use registered profiles for every downstream governed record. | Document registry | AC-002 | must |"
    ),
    "Non-functional Requirements": (
        "| Requirement ID | Attribute | Measure | Unit | Environment | Criterion |\n| --- | --- | --- | --- | --- | --- |\n"
        f"| REQ-0001-NFR-0001 | Security | Security review | pass or fail | {cell(environments)} | {cell(security_constraints)} |\n"
        f"| REQ-0001-NFR-0002 | Data | Data review | pass or fail | {cell(environments)} | {cell(data_constraints)} |\n"
        f"| REQ-0001-NFR-0003 | Operations | Derived validation | pass or fail | {cell(environments)} | observability={cell(observability)}; SLO needed={cell(slo_needed)} |"
    ),
    "Interface Requirements": (
        "No concrete interface is declared in this intake. A functional or quality "
        "requirement owns each interface need and connects its contract through "
        "interface_refs; no separate IF requirement identity is issued. Concrete "
        "OpenAPI, GraphQL or Proto artifacts belong to the implementing Spec Package."
    ),
    "Constraints and Assumptions": (
        "| Area | Constraint or assumption | Review owner |\n| --- | --- | --- |\n"
        f"| Stack | app={cell(app_type)}, language={cell(language_stack)}, framework={cell(framework_stack)}, runtime={cell(runtime_stack)}, package manager={cell(package_manager)}, database={cell(database_stack)} | System Architect |\n"
        f"| Integration | external services={cell(external_services)} | System Architect |\n"
        f"| Delivery | deployment={cell(deployment_target)}, CI={cell(ci_target)}, release={cell(release_model)}, git_strategy={cell(git_strategy)}, deploy_environment={cell(deploy_environment)} | Delivery Lead |\n"
        "| Assumption | All bootstrap inputs remain draft until the owning review approves them. | Product Manager |\n"
        "| Non-goal | Treating bootstrap inputs as approved architecture, implementation, rollout, or operations decisions. | Product Manager |"
    ),
    "Acceptance Criteria": (
        "| ID | Given | When | Then | Requirement |\n| --- | --- | --- | --- | --- |\n"
        "| AC-001 | Reviewed initialization inputs | Bootstrap completes | This draft Requirement Package exists at the registered Stage 01 path | REQ-0001-FR-0001 |\n"
        "| AC-002 | A downstream record is needed | Its governed transition is reached | The matching registered profile and trace links are used | REQ-0001-FR-0003 |"
    ),
    "Traceability": (
        "| Requirement | Covered by | Success measure |\n| --- | --- | --- |\n"
        "| `REQ-0001-FR-0001` | Acceptance criterion `AC-001` | Reviewed intake is preserved |\n"
        "| `REQ-0001-FR-0003` | Acceptance criterion `AC-002` | Derived validation passes with registered profiles |\n"
        f"| Product outcome | Product review | {cell(success_criteria)} |"
    ),
    "Related Documents": (
        "- [Requirements Guide](README.md)\n"
        "- [Project Initialization Intake Policy](../00.workspace/03.process/0008-project-initialization-intake.md)\n"
        "- [Document Lifecycle](../00.workspace/03.process/0003-document-lifecycle.md)\n"
        "- [Requirement Package Form](../99.templates/02.templates/01.requirements/requirement-package.template.md)"
    ),
}

parts = content_by_section
content_by_section = {
    "Overview": (
        parts["Overview"]
        + "\n\n### Problem and Outcome\n\n"
        + parts["Problem and Goals"]
        + "\n\n### Stakeholders\n\n"
        + parts["Stakeholders / Personas / Use Cases"]
    ),
    "Scope": (
        "### In Scope\n\n"
        + parts["Scope and Non-goals"]
        + "\n\n### Constraints and Exclusions\n\n"
        + parts["Constraints and Assumptions"]
    ),
    "Requirements": (
        "### Functional Requirements\n\n"
        + parts["Functional Requirements"]
        + "\n\n"
        + parts["Interface Requirements"]
        + "\n\n"
        + parts["Acceptance Criteria"]
        + "\n\nThe Product Manager judges each condition against the bootstrap output "
        "and the registered profile validation; a passing check is not approval."
        + "\n\n### Quality Requirements\n\n"
        + parts["Non-functional Requirements"]
    ),
    "Traceability": (
        "### Sources\n\n"
        + intake_note
        + "\n\n"
        + parts["Related Documents"]
        + "\n\n### Verification Links\n\n"
        + parts["Traceability"]
    ),
}

sections = profile["required_sections"]
if set(sections) != set(content_by_section):
    fail("registered Requirement Package sections are unsupported by bootstrap")
metadata_values = {
    "title": '"Project Initialization Intake"',
    "version": '"1.0.0"',
    "owner": '"Product Manager"',
    "layer": '"requirements"',
    "status": '"draft"',
    "updated": f'"{dt.date.today().isoformat()}"',
    "type": f'"{profile["type"]}/{profile["profile"]}"',
    "artifact_id": '"REQ-0001"',
}
if set(profile["required_keys"]) != set(metadata_values):
    fail("registered Requirement Package metadata keys are unsupported by bootstrap")

output = ["---"]
output.extend(f"{key}: {metadata_values[key]}" for key in profile["required_keys"])
scope = {"subject": project_name, "layer": profile_binding(root, profile["id"], relative_target)["scope_layer"]}
output.append("scope: " + json.dumps(scope, ensure_ascii=False))
output.extend(["---", "", "# Project Initialization Intake", ""])
for section in sections:
    output.extend([f"## {section}", "", content_by_section[section], ""])
pending = "\n".join(output).rstrip() + "\n"
actual_sections = re.findall(r"^##\s+(.+?)\s*$", pending, re.MULTILINE)
if actual_sections != sections:
    fail("generated Requirement Package sections drifted from the registered profile")
if "<!--" in pending or re.search(r"<[^>\n]+>", pending):
    fail("generated Requirement Package contains unresolved form prompts")
sys.stdout.write(pending)
PY

  # The intake is the project's first issued owner; numbering starts with it.
  python3 - "$registry_path" <<'PY' | bootstrap_write_stream "$registry_path"
import json
import sys
from pathlib import Path

registry = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
registry["identity_controls"]["issued_high_water"] = {"REQ": 1}
sys.stdout.write(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")
PY

  run_readme_updater --include-untracked "01.requirements"
}

# Versioning: a content change raises version. Bootstrap rewrites governed
# documents (the project name, owners). bootstrap_snapshot_markdown records the
# bytes of every tracked Markdown file before any mutation, in a temporary file
# outside the repository (never the environment, whose size is bounded);
# bootstrap_raise_rewritten_versions then raises PATCH and `updated` only for
# the files this run changed whose X.Y.Z version still equals the committed
# one. Bootstrap refuses an uncommitted tree, so every rewritten file starts
# from its committed bytes, and every write stays inside the rollback archive because bootstrap itself wrote the file. The
# plan reads lines exactly as the exact-line operation publishes them.
BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE=""

bootstrap_snapshot_markdown() {
  if [[ "$DRY_RUN" == "true" ]]; then
    return 0
  fi
  BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE="$(mktemp "${TMPDIR:-/tmp}/bootstrap-markdown.XXXXXX")"
  python3 -B - "$REPO_ROOT" "$BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE" <<'PY' || {
import hashlib
import json
import subprocess
import sys
from pathlib import Path

root, target = Path(sys.argv[1]), Path(sys.argv[2])
listed = subprocess.run(
    ["git", "-C", str(root), "ls-files", "-z", "--", "*.md"],
    capture_output=True,
    check=True,
)
snapshot = {}
for rel in filter(None, listed.stdout.decode("utf-8").split("\0")):
    path = root / rel
    if path.is_file() and not path.is_symlink():
        snapshot[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
target.write_text(json.dumps(snapshot), encoding="utf-8")
PY
    echo "Error: could not snapshot tracked Markdown before bootstrap." >&2
    return 1
  }
}

bootstrap_raise_rewritten_versions() {
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] each governed Markdown file bootstrap rewrites: PATCH version and updated raised"
    return 0
  fi
  local plan rel old new old_updated today snapshot_file
  local records=()
  snapshot_file="$BOOTSTRAP_MARKDOWN_SNAPSHOT_FILE"
  today="$(date +%F)"
  plan="$(python3 -B - "$REPO_ROOT" "$snapshot_file" <<'PY'
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "scripts/lib"))
from semver_rules import increment_document_patch, valid_document_version

snapshot = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
VERSION = re.compile(r'version: "([^"]*)"')
UPDATED = re.compile(r'updated: "([0-9]{4}-[0-9]{2}-[0-9]{2})"')


def published_lines(text: str) -> list[str]:
    """Lines as bootstrap-common.sh replace_line splits and compares them."""
    bodies = []
    for line in text.splitlines(keepends=True):
        if line.endswith("\r\n"):
            line = line[:-2]
        elif line.endswith("\n"):
            line = line[:-1]
        bodies.append(line)
    return bodies


def front_matter(lines: list[str]) -> list[str] | None:
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None
    return lines[1 : lines.index("---", 1)]


def front_version(text: str) -> str | None:
    front = front_matter(published_lines(text))
    for line in front or []:
        match = VERSION.fullmatch(line)
        if match and valid_document_version(match[1]):
            return match[1]
    return None


def key_of(line: str) -> str | None:
    """The front matter key as the repository parser reads it."""
    if not line or line[0] in " \t" or ":" not in line:
        return None
    return line.split(":", 1)[0].strip()


def fail(rel: str, reason: str) -> None:
    sys.exit(f"cannot raise the version of rewritten {rel}: {reason}")


if subprocess.run(
    ["git", "-C", str(root), "rev-parse", "--verify", "-q", "HEAD"],
    capture_output=True,
).returncode != 0:
    sys.exit(0)
for rel, digest in sorted(snapshot.items()):
    path = root / rel
    if path.is_symlink() or not path.is_file():
        continue
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() == digest:
        continue
    lines = published_lines(data.decode("utf-8"))
    front = front_matter(lines)
    if front is None:
        continue
    keys = [line for line in front if key_of(line) == "version"]
    if not keys:
        continue
    now = front_version(data.decode("utf-8"))
    if now is None or len(keys) != 1:
        fail(rel, "front matter `version` must be one quoted X.Y.Z line")
    shown = subprocess.run(
        ["git", "-C", str(root), "show", f"HEAD:{rel}"], capture_output=True
    )
    then = front_version(shown.stdout.decode("utf-8")) if shown.returncode == 0 else None
    if now != then:
        continue
    version_line = f'version: "{now}"'
    stamps = [line for line in front if key_of(line) == "updated"]
    if len(stamps) != 1 or not UPDATED.fullmatch(stamps[0]):
        fail(rel, "front matter needs one quoted ISO `updated` line")
    if lines.count(version_line) != 1 or lines.count(stamps[0]) != 1:
        fail(rel, "its `version` or `updated` line also appears outside front matter")
    print(
        rel,
        now,
        increment_document_patch(now),
        UPDATED.fullmatch(stamps[0]).group(1),
        sep="\t",
    )
PY
  )" || {
    rm -f -- "$snapshot_file"
    echo "Error: could not plan the version raise of rewritten documents." >&2
    return 1
  }
  rm -f -- "$snapshot_file"
  while IFS=$'\t' read -r rel old new old_updated; do
    [[ -n "$rel" ]] || continue
    echo "  Raising $rel: version $old -> $new"
    bootstrap_assert_no_symlink_components "$REPO_ROOT/$rel" || return
    records+=("$REPO_ROOT/$rel" "exact-line" 4
      "version: \"$old\"" "version: \"$new\""
      "updated: \"$old_updated\"" "updated: \"$today\"")
  done <<<"$plan"
  bootstrap_publish_many "${records[@]}"
}
