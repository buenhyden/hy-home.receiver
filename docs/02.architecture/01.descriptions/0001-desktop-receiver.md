---
title: "Wiki Module of the Desktop App"
version: "2.1.0"
type: "sdlc/architecture-description"
status: "in-review"
owner: "System Architect"
updated: "2026-12-31"
layer: "architecture"
artifact_id: "PROD-AD-0001"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Wiki Module of the Desktop App

## Context and Boundaries

This is design that is not implemented yet: the wiki in the desktop app, for [REQ-0003](../../01.requirements/0003-wiki-desktop.md). The structure that exists is in [WS-AD-0007](../../00.workspace/02.architecture/01.descriptions/0007-desktop-receiver.md). This design will change these parts of it:

- System Boundary: the wiki becomes a further system behind HTTPS.
- Building Blocks: `modules/wiki` is added, and the core, the commands and `frontend/` grow.
- Stored Data: a token for reading the wiki joins the three others, one for sending material to it, and later one for its administration. A switch, an address, a CA file and a first project join the settings.
- Interfaces: the API of the wiki, nine commands for reading and four for sending are added, and the commands for the state, the settings, the tokens and the paths also take the values of the wiki.
- Trust Boundaries: links that leave the app, questions to the model of another company, and files and addresses that a person sends to the wiki.

### System Boundary

The wiki is another system of the same operator. The app speaks with it over HTTPS and keeps nothing that it answers; only a person saves a file, in a later part.

### Constraints

- The API belongs to the wiki. The app follows its contract, of which the first number is 1.
- The borders of WS-AD-0007 hold: tokens only in Windows Credential Manager, no environment variable, no Git commit, no service.

## Structure

The wiki is one more feature module behind the same core. It knows neither the receiver nor Tauri.

### Building Blocks

| Block | Responsibility | Depends on |
| --- | --- | --- |
| `modules/wiki` | The API of the wiki: requests, the check of its contract, limits and codes | `modules/https-client` |
| `src-tauri/` core and commands | Settings, switch and token of the wiki, one answer at a time, dialogs, opening a link in the browser | `modules/wiki` |
| `frontend/` | Search, answers, evidence and documents; later the pages, the reviews and the administration | Tauri commands |

### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| Wiki API | Wiki | `modules/wiki` | `Wiki-Contract` 1, Bearer token. One command for each function, and none that takes an address of the API | A stable code on the screen. No retry: the person asks again. It never holds up a run of the receiver |
| Sending | core | `modules/wiki` | A PDF that a person chose in a dialog of the core, or an address that a person wrote. The person confirms both in a dialog of Windows. Its own token, which no reading request uses | One request, never repeated. Whatever is not a clear answer is reported as unknown, not as a failure |
| Links | core | The browser of Windows | An `https` address that a person confirmed, or the GitHub address of a document that the core built itself | A stable code, and nothing opens |

## Runtime Behavior

### Normal Flow

1. While the switch of the wiki is on, a screen calls a command with a question, a project or an identifier. Only the settings know the address of the wiki, and no command of the wiki takes one.
2. The core reads the settings and the token and hands them to the module, on a thread that waits only for this request.
3. The module checks the values, sends one request, checks the contract and the form of the answer, and hands it on.
4. Before a question goes to the model of another company, before a file or an address goes to the wiki, and before an address that the window names opens in the browser, a dialog of Windows asks. The code of the window cannot answer it. The GitHub address of a document opens without a question, because the core builds it itself.

### Failure and Recovery

- Text of the wiki is never shown as a code. A code that the module does not know becomes one general code.
- An answer of another contract is not used.
- A faulty setting of the wiki does not stop the receiver, and the other way round.
- Documents are untrusted: their HTML and scripts are dropped, pictures become names, and characters that cannot be seen are written out or reported.

## Quality Scenarios

### Scenarios

| Scenario | Check |
| --- | --- |
| The wiki does not answer, and reports still arrive in time | Tests with a slow server, a try with the development build |
| A document with scripts, HTML and dangerous links is opened | Tests of the screen, security review |
| A question or a document is searched for in files, logs and the storage of the window | Tests, security review |

### Trade-offs

Changed code of the window could put a text it has read into an address and ask to open it, or to send it to the wiki, which then opens it. A person sees the address first; the risk that nobody reads it stays. Changed code can also show the dialog again and again, or open the GitHub pages of readable documents again and again.

## Decisions and Adoption

### Decisions

- [PROD-ADR-0002](../02.decisions/0002-shared-https-client.md): all modules use one HTTPS client. The client exists; the wiki module that needs it does not.

### Adoption Boundaries

[SPEC-0003](../../03.specs/0003-wiki-reading/spec.md) implements the first of five parts, and [SPEC-0008](../../03.specs/0008-wiki-sending/spec.md) is to implement the sending of material. What it implements moves to WS-AD-0007 before it is completed, and the design of the later parts stays here.

| Requirement | Owner |
| --- | --- |
| REQ-0003-FR-0001 to FR-0009, FR-0011 to FR-0015 | `modules/wiki` and `frontend/` |
| REQ-0003-FR-0010, NFR-0001 to NFR-0003 | `src-tauri/` core and `modules/wiki` |
| REQ-0003-NFR-0004 | `frontend/` |
