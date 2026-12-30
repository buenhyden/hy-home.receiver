---
title: "Purpose Reference: CLI Tool"
version: "1.0.2"
type: "governance/skill-reference"
status: "active"
owner: "Platform Engineer"
updated: "2026-12-22"
scope: {"subject": "Project-Template agent execution", "layer": "agent"}
---
# Purpose Reference: CLI Tool

## Purpose

An executable that people and scripts run. Its contract is the flags, stdout format, exit codes
and config precedence.

The [Repo Bootstrap](../../SKILL.md) Skill sends a reader here at step 2 of the initial setup, when intake records the purpose `cli`. This reference carries the researched, source-recorded detail that the procedure deliberately leaves out: current versions, folder layouts, configuration defaults and the reasons behind each choice. It records what the generated configuration follows; the procedure, not this reference, decides what runs.

## Reference

Researched and accessed 2026-12-15.

### Behaviour baseline (Command Line Interface Guidelines) [C1]
- Primary and machine-readable output goes to stdout. Logs, errors and progress go to stderr.
- Exit 0 on success. Non-zero codes map to the main failure modes.
- `-h/--help`, `--version`. `--json` for structured output, `--plain` for stable line output.
- Config precedence: flags > environment > project config > user config > system config.
  Follow XDG Base Directory for config paths.
- Disable colour when the output is not a TTY, when `NO_COLOR` is set, when `TERM=dumb`, or with `--no-color`.

### Recommended tree
```
<root>/
  <manifest>   README.md (usage examples)
  src/
    entry               # parse argv -> call commands; the only place that calls exit()
    cli/                # argument definitions, help text, output formatting (human/json)
    commands/<name>     # one module per subcommand; thin, calls core
    core/               # pure logic, returns values/errors; no printing, no exit
    io/ (optional)      # fs/network adapters
  tests/
    unit/               # core
    cli/                # run the binary/entry with args; assert stdout, stderr, exit code
```

### Layering and dependency direction
- `entry -> cli -> commands -> core`. `core` never prints, never reads argv and never exits.
- Errors travel up as values. Only `entry` maps them to messages and exit codes.
- If the logic is useful on its own, publish `core` as a library and the CLI as a thin consumer
  (Rust: lib + bin targets, or a workspace).

### Tests
- Core: plain unit tests.
- End-to-end CLI tests run the real entry point in a temp dir with a controlled env
  (`HOME`, `XDG_CONFIG_HOME`, `NO_COLOR`). Snapshot help output and `--json` output.

### Config, lint, format
- Same as library: a strict profile. Add a lint rule that forbids printing from core
  (Ruff `T20` outside `cli/`, clippy `print_stdout`/`print_stderr` in the lib crate, ESLint `no-console`
  outside `cli/`).

### Anti-patterns
- Calling `exit` deep in the logic. Printing from library code. Logs on stdout that corrupt piped output.
- Colour or spinners on non-TTY output. Interactive prompts with no flag to skip them in CI.
- Breaking flag names or `--json` shape without a major version bump.

### Stack matrix

| Concern | TypeScript | Python | Rust |
| --- | --- | --- | --- |
| Entry | `package.json` `bin` -> `dist/cli.js` (shebang) | `[project.scripts]` (`uv init` app does this) [C2] | `src/main.rs` (or `src/bin/<name>.rs`) [C3] |
| Arg parsing | node `util.parseArgs` (stdlib) or commander/citty | argparse (stdlib) or typer/click | clap (derive) |
| E2E test | Vitest + `execa`/`node:child_process` | pytest + `subprocess` / CliRunner | `tests/` + `assert_cmd` + `insta` |
| Print guard | ESLint `no-console` outside `cli/` | Ruff `T20` per-file-ignores | clippy `print_stdout` in lib |
| Distribution | npm / single-file bundle | `uv tool install`, PyPI | `cargo install`, release binaries |

#### JVM matrix (Java, Kotlin)

| Concern | Java | Kotlin |
| --- | --- | --- |
| Entry | Gradle `application` plugin, `main` in a thin `cli` package | same; top-level `fun main(args: Array<String>)` |
| Arg parsing | picocli 4.7.7 (`@Command`, `Callable<Integer>`, `CommandLine.execute`) + `picocli-codegen` | picocli via KSP/kapt, or a Kotlin-native parser (Clikt; not re-checked this pass) |
| E2E test | JUnit 6 calling `CommandLine.execute` with captured out/err; process tests on the start script | same |
| Print guard | Error Prone `SystemOut` / Checkstyle `Regexp` outside `cli` | detekt `ForbiddenMethodCall` on `println` outside `cli` |
| Distribution | `installDist` zip, jlink/jpackage image, or GraalVM native image (picocli generates its config) | same; JVM startup cost is the trade-off |

### Sources
- [C1] https://clig.dev/ (Command Line Interface Guidelines, living doc), accessed 2026-12-15
- [C2] https://docs.astral.sh/uv/concepts/projects/init/ (uv 0.13.x), accessed 2026-12-15
- [C3] https://doc.rust-lang.org/cargo/guide/project-layout.html (Cargo stable), accessed 2026-12-15
- picocli: https://picocli.info/ (4.7.7, 2025-04-16), accessed 2026-12-15

### Applicability
Developer and ops CLIs, and batch tools. A full-screen TUI adds a UI layer (treat it like
web-app.md's presentation layer) but keeps the same core rule.

### Review by
2027-06-15

### Refresh trigger
A clig.dev revision. A major release of clap, typer or commander. Changes to the NO_COLOR or XDG specs. picocli 5.

## Related Documents

- [Repo Bootstrap](../../SKILL.md)
- [Reference Index](../README.md)
- [Quality Tooling Policy](../quality-tooling.md)
- [Reference Refresh Procedure](../REFRESH.md)
- [Environment Readiness](../../../../../docs/00.workspace/05.environment/0002-environment-readiness.md)
