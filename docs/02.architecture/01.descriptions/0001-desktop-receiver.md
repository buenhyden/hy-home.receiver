---
title: "Desktop Receiver Architecture"
version: "1.2.1"
type: "sdlc/architecture-description"
status: "active"
owner: "System Architect"
updated: "2026-12-31"
layer: "architecture"
artifact_id: "PROD-AD-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Desktop Receiver Architecture

## Context and Boundaries

This is the structure for [REQ-0002](../../01.requirements/0002-desktop-receiver.md) and [REQ-0003](../../01.requirements/0003-wiki-desktop.md). All blocks below exist, except those that say "planned". The app is not installed and not connected to the real queue yet.

### System Boundary

One Windows 11 PC, one user, one app. Outside it are the queue Gateway, the signal collector and, planned, the wiki, all over HTTPS, the local Vault, and the backup program that leaves a signal file.

### Constraints

- The queue, note format, item ID, lock and state contracts belong to the sending repository. The app follows them.
- Tokens exist only in Windows Credential Manager. The app reads no environment variable.
- The app makes no Git commit and registers no service.

## Structure

The app core knows its modules; a module knows neither the core nor another feature module.

### Building Blocks

| Block | Responsibility | Depends on |
| --- | --- | --- |
| `frontend/` | Screens, with React and `hy.design-system` in the `console` theme | Tauri commands |
| `src-tauri/` commands | Thin calls between screens and domain code, each allowed one by one | core, modules |
| `src-tauri/` core | Tray, schedule, ordinary settings, token store, module switches | modules |
| `modules/vault-receiver` | Queue, note, lock, state and signals, with no Tauri import | `modules/https-client` |
| `modules/wiki`, planned | The API of the wiki: requests, the check of its contract, limits and codes, with no Tauri import | `modules/https-client` |
| `modules/https-client` | The one HTTPS client that carries a token, and the checks of an address, a token and a local path. It knows no API | none of the above |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| Queue API 1.1.0 | Gateway | `vault-receiver` | List and acknowledge, Bearer token | Retry after 30 s and 120 s for offline, timeout and server errors, but not for a restore hold (503 `RESTORE_HOLD`), which ends the run; other errors end the run or the item |
| Vault files | `vault-receiver` | The person, other receivers | Note format 1, lock and state contract 1 | Nothing is acknowledged unless its note is in place or was removed by a person |
| Signals | `vault-receiver` | Collector | OTLP/HTTP JSON gauges, no labels | Never changes the result of a run |
| Wiki API, planned | Wiki | `modules/wiki` | `Wiki-Contract` 1, Bearer token. One command for each function, and none that takes an address of the API | A stable code on the screen. No retry: the person asks again. It never holds up a run of the receiver |
| Commands | core | `frontend/` | Eight commands: read the state, save the settings, change the start at sign-in, save and delete a token, pick a path, read an earlier settings file, receive now. A token goes in and never comes out. A new server that would get a token is confirmed in a dialog of Windows, which the code of the window cannot answer | A stable code, without address, path or token |

## Runtime Behavior

### Normal Flow

1. The core starts a run every 15 minutes when the module and queue reading are on. It reads the tokens and passes them with the settings.
2. The module takes the lock and lists the queue.
3. For each report it checks the hash, saves `pending`, writes the note, saves `current` and acknowledges. A repeated run comes after the first runs and adds its own block to the note of its round. A report whose sources cannot be read is written and marked, but not acknowledged.
4. It releases the lock, writes counts and codes to the log and sends the signals. A run stopped by the lock of another receiver sends no run signal, but still sends a waiting backup signal.

### Failure and Recovery

- A stop between `pending` and `current` is told apart from an edit by a person through the hash of the block.
- A stale lock is recovered only when its process is gone or it is older than the last start of the PC. A lock with an incomplete owner record is never recovered.
- A block edited by a person, broken marks, a foreign file with the name of the note, unsafe front matter, a note that changes during the write or a wrong hash leave the file as it is and the report in the queue.
- Rollback to the earlier receiver works because both read the same lock and state.

## Quality Scenarios

### Scenarios

| Scenario | Check |
| --- | --- |
| The same report gives the same bytes as in the earlier receiver | Shared vectors |
| The app stops at each step of writing a note | Tests that stop there and run again |
| A token is searched for in files, logs and command results | Tests, security review |

### Trade-offs

An editor that saves a note in the moment between the last check and the rename loses that save. The earlier receiver has the same limit.

## Decisions and Adoption

### Decisions

- [PROD-ADR-0001](../02.decisions/0001-feature-modules.md): features are separate Cargo crates.
- [PROD-ADR-0002](../02.decisions/0002-shared-https-client.md): all modules use one HTTPS client.

### Adoption Boundaries

`modules/vault-receiver` is implemented under SPEC-0001, its HTTPS client moved to `modules/https-client` under SPEC-0003, the core, the commands and the screens under SPEC-0002. The app works through two functions of the module: `check_config` checks the settings before each run, and `run` receives once and returns counts and codes. Two small ones, `server` and `on_a_drive`, let the core compare addresses and paths by the same rules. The settings are one file without a token, the tokens stay in Credential Manager, and the screens judge no value themselves. A later module follows the same borders.

| Requirement | Owner |
| --- | --- |
| REQ-0002-FR-0001 to FR-0004, FR-0007, FR-0010, FR-0011, NFR-0003 | `modules/vault-receiver` |
| REQ-0002-FR-0005, FR-0006, FR-0008, FR-0009 | `src-tauri/` core |
| REQ-0002-NFR-0001, NFR-0002 | `modules/vault-receiver` and `src-tauri/` core |
| REQ-0002-NFR-0004 | `frontend/` |
| REQ-0003-FR-0001 to FR-0009, FR-0011, FR-0012 | `modules/wiki` and `frontend/`, planned |
| REQ-0003-FR-0010, NFR-0001 to NFR-0003 | `src-tauri/` core and `modules/wiki`, planned |
| REQ-0003-NFR-0004 | `frontend/`, planned |
