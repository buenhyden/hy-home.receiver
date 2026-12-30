"""Generate a derived project's CI workflow (Project Initialization Intake).

`project_intake.apply` calls these inside the bootstrap transaction;
`project_runner.py` holds the check runner the workflow calls.
"""

import re

import project_strategy  # noqa: E402 - sibling module

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

RUNNER = "scripts/project/checks.py"
# Action pins the Template's own workflows already use.
CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1"
SETUP_PYTHON = "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0"
SETUP_JAVA = "actions/setup-java@d1374f8ac74474200d16ef8ecee22c7ae7a51880 # v6.3.0"
# Upstream pins for steps the Template's own workflows do not use.
WRAPPER_VALIDATION = "gradle/actions/wrapper-validation@e8fca55a592a1b6a1217db26eec54c8faaf5aceb # v6.5.0"
UPLOAD_ARTIFACT = (
    "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2"
)
DOWNLOAD_ARTIFACT = (
    "actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131 # v7.0.0"
)
# The JDK Gradle itself runs on.
GRADLE_JDK = "17"
SETUP_NODE = "actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0"
# The oldest Node.js the design system supports; its packages are private.
NODE = "26"  # .nvmrc on the template's dev; intake may name another
DESIGN_REGISTRY = "https://npm.pkg.github.com"
DESIGN_SCOPE = "@buenhyden"
# The Claude Code release a plugin's validate step uses unless intake pins one.
CLAUDE_CODE = "2.1.347"
# The detect-secrets release the Template's own hook pins.
DETECT_SECRETS = "detect-secrets==1.5.0"  # pragma: allowlist secret
HOSTED = {
    "linux": "ubuntu-latest",
    "macos": "macos-latest",
    "windows": "windows-latest",
}
SELF_HOSTED_OS = {"linux": "Linux", "macos": "macOS", "windows": "Windows"}
SAFE_TOKEN = re.compile(r"^[A-Za-z0-9_./:=@+-]+$")
# A release file or glob: no leading `-` (an option) and no `..` segment.
RELEASE_FILE = re.compile(r"^(?!.*(?:^|/)\.\.(?:/|$))[A-Za-z0-9_.*][A-Za-z0-9_./*-]*$")


class WorkflowError(ValueError):
    """A generated command that a shell would read differently."""


def command(argv: list[str]) -> str:
    for token in argv:
        if not SAFE_TOKEN.fullmatch(token):
            raise WorkflowError(f"workflow argument {token!r} needs shell quoting")
    return " ".join(argv)


def _runs_on(project: dict, os_name: str, private: bool) -> str:
    return (
        f"[self-hosted, {SELF_HOSTED_OS[os_name]}, {project['slug']}]"
        if private
        else HOSTED[os_name]
    )


def _setup_steps(
    intake: dict,
    profiles: list[dict],
    os_name: str,
    private: bool,
    starter: dict | None = None,
) -> tuple[list[str], str]:
    """The checkout and tool setup steps one job needs, and its Python name.

    A design starter sets Node.js up itself, with its registry (`_install_steps`).
    """
    stack = intake["stack"]
    # A self-hosted runner has no setup-python step: Linux and macOS hosts
    # name the interpreter python3, a Windows host python.
    python = "python3" if private and os_name != "windows" else "python"
    steps = [
        f"      - uses: {CHECKOUT}",
        "        with:",
        "          persist-credentials: false",
    ]
    if not private:
        steps += [
            f"      - uses: {SETUP_PYTHON}",
            "        with:",
            '          python-version: "3.14"',
        ]
    toolchains = {key for p in profiles for key in p["toolchain"]}
    if toolchains & {"node", "claude-code"} and not starter:
        steps += [
            f"      - uses: {SETUP_NODE}",
            "        with:",
            f'          node-version: "{stack["toolchain"].get("node", NODE)}"',
            "          package-manager-cache: false",
        ]
    if "jdk" in toolchains:
        # Validate the committed Gradle wrapper before any ./gradlew runs.
        steps += [f"      - uses: {WRAPPER_VALIDATION}"]
        # Gradle runs on JDK 17; the foojay resolver provisions the build toolchain.
        steps += (
            [
                f"      - name: Require JDK {GRADLE_JDK} or later on the runner",
                f"        run: {command([python, RUNNER, 'jdk'])}",
            ]
            if private
            else [
                f"      - uses: {SETUP_JAVA}",
                "        with:",
                "          distribution: temurin",
                f'          java-version: "{GRADLE_JDK}"',
            ]
        )
    if intake["quality"]["secret_scan"] == "detect-secrets":  # pragma: allowlist secret
        steps += [
            "      - name: Install detect-secrets",
            f"        run: {command([python, '-m', 'pip', 'install', DETECT_SECRETS])}",
        ]
    if "uv" in toolchains:
        pin = stack["toolchain"].get("uv")
        steps += [
            "      - name: Install uv",
            f"        run: {command([python, '-m', 'pip', 'install', f'uv=={pin}' if pin else 'uv'])}",
        ]
    if "tauri-cli" in toolchains:
        pin = stack["toolchain"].get("tauri-cli")
        steps += [
            "      - name: Install the Tauri CLI",
            f"        run: {command(['cargo', 'install', 'tauri-cli', '--locked', *(['--version', pin] if pin else [])])}",
        ]
    if "claude-code" in toolchains:
        pin = stack["toolchain"].get("claude-code", CLAUDE_CODE)
        # Dependencies' install scripts stay off; only the CLI's own installer runs.
        steps += [
            "      - name: Install the Claude Code CLI for its plugin validator",
            "        shell: bash",
            "        run: |",
            f"          {command(['npm', 'install', '--global', '--ignore-scripts', f'@anthropic-ai/claude-code@{pin}'])}",
            '          node "$(npm root --global)/@anthropic-ai/claude-code/install.cjs"',
        ]
    return steps, python


def _install_steps(intake: dict, python: str) -> list[str]:
    """Install the private packages in a step of their own.

    Of the steps that run a project's code only this one sees the job's token,
    and that token can only read. The
    checks that follow run the project's code without it.
    """
    node = intake["stack"]["toolchain"].get("node", NODE)
    return [
        f"      - uses: {SETUP_NODE}",
        "        with:",
        f'          node-version: "{node}"',
        f"          registry-url: {DESIGN_REGISTRY}",
        f'          scope: "{DESIGN_SCOPE}"',
        "      - name: Install packages (read-only package token)",
        "        env:",
        "          NODE_AUTH_TOKEN: ${{ github.token }}",
        f"        run: {command([python, RUNNER, 'install'])}",
    ]


def workflow_text(
    intake: dict, profiles: list[dict], starter: dict | None = None
) -> str:
    project, stack = intake["project"], intake["stack"]
    private = project.get("visibility") == "private"
    installed = ["--installed"] if starter else []
    lines = project_strategy.workflow_preamble(
        intake, profiles, private=private, gradle_jdk=GRADLE_JDK
    )
    primary_os = (
        "linux" if "linux" in stack["supported_os"] else stack["supported_os"][0]
    )
    primary_runs_on = _runs_on(project, primary_os, private)
    triage_python = "python3" if private and primary_os != "windows" else "python"
    lines += project_strategy.triage_job_lines(
        runs_on=primary_runs_on,
        private=private,
        python=triage_python,
        checkout=CHECKOUT,
        setup_python=SETUP_PYTHON,
        triage_cmd=command([triage_python, RUNNER, "triage"]),
    )
    for os_name in stack["supported_os"]:
        steps, python = _setup_steps(intake, profiles, os_name, private, starter)
        steps += _install_steps(intake, python) if starter else []
        steps += [
            "      - name: Checks",
            # A failed installation must not hide what the secret scan finds.
            *(["        if: ${{ !cancelled() }}"] if starter else []),
            f"        run: {command([python, RUNNER, 'run', '--stage', 'pr', *installed])}",
        ]
        lines += [
            f"  checks-{os_name}:",
            f"    name: Checks ({os_name})",
            "    if: github.event_name != 'push'",
            f"    runs-on: {_runs_on(project, os_name, private)}",
            "    timeout-minutes: 120",
            "    permissions:",
            "      contents: read",
            *(["      packages: read"] if starter else []),
            "    steps:",
            *steps,
        ]
    merge_steps, merge_python = _setup_steps(
        intake, profiles, primary_os, private, starter
    )
    merge_steps += _install_steps(intake, merge_python) if starter else []
    lines += project_strategy.merge_and_deploy_job_lines(
        intake,
        profiles,
        runs_on=primary_runs_on,
        private=private,
        merge_steps=merge_steps,
        merge_cmd=command(
            [merge_python, RUNNER, "run", "--stage", "merge", *installed]
        ),
        packages=bool(starter),
        deploy_cmd=command([triage_python, RUNNER, "deploy"]),
        checkout=CHECKOUT,
        setup_python=SETUP_PYTHON,
        upload_artifact=UPLOAD_ARTIFACT,
        download_artifact=DOWNLOAD_ARTIFACT,
    )
    return "\n".join(lines) + "\n"


def release_workflow_text(
    intake: dict, profiles: list[dict], plugin: dict, files: list[str]
) -> str:
    """A tag-driven release: a read-only build job, then a publish job."""
    project = intake["project"]
    private = project.get("visibility") == "private"
    for name in files:
        if not RELEASE_FILE.fullmatch(name):
            raise WorkflowError(f"release file {name!r} is not a safe path or glob")
    pattern = "v*" if plugin["tag_prefix"] == "v" else "[0-9]*"
    runs_on = _runs_on(project, "linux", private)
    lines = [
        "# Generated by bootstrap from .agents/config/project-intake.json: a release",
        "# tag runs, in a read-only job, the plugin version check (host manifest,",
        "# package manifest and tag share one version), the pull-request checks and",
        "# the release build; a separate job with write access publishes the release",
        "# files as a draft, verifies the uploaded files against the built ones and",
        "# publishes the release.",
    ]
    if private:
        lines += [
            "# Private project: runs on this repository's self-hosted runner by manual",
            "# dispatch on a tag; add the push trigger below once a runner is registered.",
            "#   push:",
            f'#     tags: ["{pattern}"]',
        ]
    expand = [
        "          shopt -s failglob",
        '          read -ra patterns <<< "$RELEASE_FILES"',
        "          files=()",
        '          for pattern in "${patterns[@]}"; do',
        "            for file in $pattern; do",
        '              files+=("$file")',
        "            done",
        "          done",
    ]
    steps, python = _setup_steps(intake, profiles, "linux", private)
    lines += [
        "name: Plugin Release",
        "on:",
        *(
            ["  workflow_dispatch:"]
            if private
            else ["  push:", "    tags:", f'      - "{pattern}"']
        ),
        "concurrency:",
        "  group: ${{ github.workflow }}-${{ github.ref }}",
        "  cancel-in-progress: false",
        "permissions:",
        "  contents: read",
        "jobs:",
        "  build:",
        "    name: Build",
        f"    runs-on: {runs_on}",
        "    timeout-minutes: 120",
        "    permissions:",
        "      contents: read",
        "    steps:",
        *steps,
        "      - name: Version check, checks and release build",
        f"        run: {command([python, RUNNER, 'release'])}",
    ]
    if files:
        lines += [
            "      - name: Bundle the release files",
            "        shell: bash",
            "        env:",
            f'          RELEASE_FILES: "{" ".join(files)}"',
            "        run: |",
            *expand,
            '          for file in "${files[@]}"; do',
            '            if ! test -f "$file" || test -L "$file"; then',
            '              echo "RELEASE_UNSAFE: $file is not a regular file" >&2',
            "              exit 1",
            "            fi",
            "          done",
            '          sha256sum -- "${files[@]}" > SHA256SUMS',
            '          tar -cf release.tar -- SHA256SUMS "${files[@]}"',
            f"      - uses: {UPLOAD_ARTIFACT}",
            "        with:",
            "          name: release",
            "          path: release.tar",
            "          if-no-files-found: error",
        ]
    lines += [
        "  publish:",
        "    name: Publish",
        "    needs: build",
        f"    runs-on: {runs_on}",
        "    timeout-minutes: 30",
        "    permissions:",
        "      contents: write",
        "    env:",
        "      GH_REPO: ${{ github.repository }}",
        "      TAG: ${{ github.ref_name }}",
        "    steps:",
    ]
    if files:
        lines += [
            f"      - uses: {DOWNLOAD_ARTIFACT}",
            "        with:",
            "          name: release",
            "      - name: Verify the release archive",
            "        shell: bash",
            "        run: |",
            "          # Only regular files at safe relative paths, each matching its checksum.",
            "          if tar -tvf release.tar | grep -v '^-'; then",
            '            echo "RELEASE_UNSAFE: the archive holds a non-regular entry" >&2',
            "            exit 1",
            "          fi",
            "          if tar -tf release.tar | grep -E '^/|(^|/)[.][.](/|$)'; then",
            '            echo "RELEASE_UNSAFE: the archive holds an unsafe path" >&2',
            "            exit 1",
            "          fi",
            "          # A self-hosted runner keeps its folders: start from a clean one.",
            '          work="$RUNNER_TEMP/plugin-release"',
            '          rm -rf -- "$work"',
            '          mkdir -p -- "$work/release" "$work/check"',
            '          tar -xf release.tar -C "$work/release" --no-same-owner --no-overwrite-dir',
            '          cd "$work/release"',
            "          diff <(find . -type f -printf '%P\\n' | grep -vx SHA256SUMS | sort) \\",
            "            <(awk '{print $2}' SHA256SUMS | sort)",
            "          while read -r _ file; do",
            '            if ! test -f "$file" || test -L "$file"; then',
            '              echo "RELEASE_UNSAFE: $file is not a regular file" >&2',
            "              exit 1",
            "            fi",
            "          done < SHA256SUMS",
            "          sha256sum --check --strict SHA256SUMS",
            "      - name: Publish the verified release",
            "        shell: bash",
            "        env:",
            "          GH_TOKEN: ${{ github.token }}",
            "        run: |",
            '          cd "$RUNNER_TEMP/plugin-release/release"',
            "          mapfile -t files < <(awk '{print $2}' SHA256SUMS)",
            '          gh release create "$TAG" --draft --verify-tag --title "$TAG" --generate-notes -- "${files[@]}"',
            '          gh release download "$TAG" --dir ../check',
            '          for file in "${files[@]}"; do',
            '            cmp -- "$file" "../check/$(basename -- "$file")"',
            "          done",
        ]
    else:
        lines += [
            "      - name: Publish the release (this kind has no release files)",
            "        shell: bash",
            "        env:",
            "          GH_TOKEN: ${{ github.token }}",
            "        run: |",
            '          gh release create "$TAG" --draft --verify-tag --title "$TAG" --generate-notes',
        ]
    lines.append('          gh release edit "$TAG" --draft=false')
    return "\n".join(lines) + "\n"
