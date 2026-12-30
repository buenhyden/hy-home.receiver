---
title: "Vault Receiver Contracts"
version: "1.0.2"
type: "sdlc/data-model"
status: "approved"
owner: "Backend Engineer"
updated: "2026-12-30"
layer: "specs"
scope: {"subject": "hy-home.receiver", "layer": "product"}
---
# Vault Receiver Contracts

## Purpose

State the facts that a Work Unit of [SPEC-0001](../spec.md) needs, so that it does not depend on the private source of the present receiver. The sending repository owns these contracts; a change there needs a review here.

## Scope

The queue, lock, state, signals, settings, limits and codes. The rules that turn report text into Markdown are not here: the shared vectors judge them, and the operator gives the path of the private source to the session that ports them.

## Entities

### Queue

Requests carry `Authorization: Bearer <token>` and `Accept: application/json`; a request with a body also `Content-Type: application/json`. Answers are strict UTF-8 JSON.

| Operation | Request | Answer |
| --- | --- | --- |
| List | `GET /v1/drive-exports?limit=20&after=<N>`, read token, first `after` is 0 | 200 `{items, next_after}`; at most 20 items; `next_after` is null or an integer above `after`, valid in this run only |
| Acknowledge | `POST /v1/drive-exports/<id>/acks` with `{"sha256": "<hash>"}`, acknowledge token | 200 or 201 `{id, state: "written", duplicate}`; `id` must match |

| Item field | Rule |
| --- | --- |
| `id` | Lower-case UUID |
| `run_id` | At most 128 characters and the pattern below; the day must exist |
| `bundle` | Must be one of the configured bundles |
| `doc_id` | `[A-Za-z0-9_-]{1,128}` |
| `doc_modified` | `YYYY-MM-DDTHH:MM:SS`, then nothing or a dot and 1 to 3 digits, then `Z`; the day and time must exist |
| `sha256` | SHA-256 of the UTF-8 bytes of `content` |
| `source_url` | `https://docs.google.com/document/d/<doc_id>` |
| `content` | The report text |
| `received_at` | Ignored |

The run ID becomes a file name, so nothing outside this pattern is accepted. Its parts are the job, the day, the time, the slot and the number of a repeated run:

```text
^(?!RPT-)([A-Za-z0-9]+(?:-[A-Za-z0-9]+)*-(20\d{6})-(?:[01]\d|2[0-3])[0-5]\d-(?!r\d)[A-Za-z0-9]+?)(?:-r([2-9]|[1-9]\d{1,3}))?$
```

`\d` means the ASCII digits. Each item is read on its own: a missing or mistyped field makes that item `INVALID_EXPORT`, but `UNKNOWN_BUNDLE` for `bundle` and `HASH_MISMATCH` for `sha256` and `content`, and the next item goes on.

### Lock

- File: `30_PARA/33_Resources/.hermes-layout.lock` in the Vault, created so that an existing file makes it fail. Content: `{"pid": <positive integer>, "nonce": "<UUID>"}`.
- A lock is stale when its process does not exist or the modification time of the file is before the last start of the PC. A process that may not be opened counts as alive.
- To recover a stale lock, create `.hermes-layout-recovery.lock` beside it in the same way, read the lock again, delete it only if the same file has the same content, then delete the recovery file. An existing recovery file means `ALREADY_RUNNING`; one left by a crash stops every run until a person deletes it. After three attempts to take the lock the result is `ALREADY_RUNNING`.
- A lock whose content has another form is never recovered.
- On release, delete the lock only if it is still the file this run created.

### State Record

`<state>/rounds/<run_id>.json` holds `{round, path, current, pending}` and a final line feed. `round` is the run ID. `path` is relative to the Vault with `/`. `current` and `pending` are null or `{revision, sha256, block_sha256}`; `block_sha256` covers the block with its markers. A record is written to `<file>.tmp`, flushed and renamed.

### Signals

One OTLP/HTTP JSON request for each group, with `resourceMetrics`, `scopeMetrics` and gauges with `asDouble` and `timeUnixNano`. `timeUnixNano` is the time of sending, as a decimal string. There are no labels. `service.name` and the scope name have the same value, which is a setting, because the collector drops any other name.

| Group | Gauge | Value |
| --- | --- | --- |
| Run | `blog_receiver_last_success_timestamp_seconds` | Seconds; left out when the run failed |
| Run | `blog_receiver_last_outcome` | 1 done, 0 done with codes, -1 failed |
| Backup | `blog_receiver_backup_stalled_notes` | From the backup file |
| Backup | `blog_receiver_backup_last_run_timestamp_seconds` | From the backup file |
| Backup | `blog_receiver_backup_last_outcome` | From the backup file, 0 to 4 |

The backup file is one JSON object with the three backup gauges. After a 2xx answer it is deleted, unless its last run is by then newer than the one sent. A file that cannot be read sends nothing and stays.

A signal is sent once and never retried. Any 2xx is success, 401 or 403 is `AUTH`, and any other status is `UNEXPECTED_STATUS`. A failure is only logged.

### Settings

| Setting | Rule |
| --- | --- |
| Gateway address | `https`, only an origin, no credentials, query or fragment |
| Signal address | `https`, no credentials, query or fragment; only together with the signal token and a service name that is not empty |
| Tokens | 16 to 512 printable ASCII characters without a space |
| Vault | Absolute local path without `..`, links or a second `:`; holds `30_PARA/33_Resources` |
| Staging, state, backup file, CA file | Absolute local path without `..`, links or a second `:`; neither inside the Vault nor a folder that contains it, and outside any Git repository. |
| Bundles | At least one, no repeats, also not in another letter case; each with folder name, `research_id` and title, none of them empty or with a control character. The folder is one plain name that Windows allows |
| Timeout | A whole number from 1 to 120 seconds, 30 by default, for a whole request |

## Relationships

A queue item names a run. A run has one state record. A first run has one note; a repeated run has one block in the note of its first run.

## Constraints

| Limit | Value |
| --- | --- |
| List answer | 24 MiB |
| Any other answer | 64 KiB |
| Retry of a queue request | After 30 s and 120 s, for `OFFLINE`, `TIMEOUT` and `SERVER` only |
| Log | `<state>/logs/drive-receiver-<YYYYMMDD>.jsonl` by UTC day. Files of this name pattern are deleted 14 days after their last change |

A log line is one JSON object with `time` and `status`. The status is `completed` with the counts and codes, `run_failed` with one code and the counts so far, `signal_failed` or `backup_signal_failed` with a code, or `backup_signal_sent`. The counts are `placed`, `added`, `updated`, `same`, `absent`, `acked` and `replaced`.

The effects below are those of queue requests and files. Signals follow the rule above.

| Code | Meaning | Effect |
| --- | --- | --- |
| `ALREADY_RUNNING` | Another receiver holds the lock | Ends the run |
| `OFFLINE`, `TIMEOUT`, `SERVER` | No connection, no answer in time, status 500 or above | Ends the run after the retries |
| `TLS`, `AUTH`, `RESTORE_HOLD` | Certificate refused; 401 or 403; 503 with `{"error": "RESTORE_HOLD"}` | Ends the run |
| `UNEXPECTED_STATUS`, `INVALID_RESPONSE`, `TOO_LARGE` | Any other status, a redirect too; a list or acknowledgement whose outer form is wrong; over the limit | Ends the run |
| `STAGING_OTHER_VOLUME` | Staging is not on the volume of the Vault, so a rename would not be one step; checked by the run, not with the settings | Ends the run |
| `GONE` | An acknowledgement gets 404 or 409 with `NOT_FOUND`, `ACK_MISMATCH` or `EXPORT_NOT_READY`; without one of these it is `UNEXPECTED_STATUS` | Counted as `replaced` |
| `INVALID_EXPORT`, `UNKNOWN_BUNDLE`, `HASH_MISMATCH` | The item breaks a rule above | Item stays in the queue |
| `BUNDLE_MISSING`, `UNSAFE_PATH` | The bundle folder does not exist; a folder is a link or has another letter case; the lock cannot be created for another reason than a holder | Item stays in the queue, or ends the run at the lock |
| `ROUND_MOVED`, `STATE_INVALID` | The record names another path; it cannot be read | Item stays in the queue |
| `FIRST_RUN_MISSING`, `PARSE_FAILED` | The note of the first run was never written; no item could be read | Item stays in the queue |
| `BLOCK_CHANGED`, `NOTE_EXISTS`, `FRONTMATTER_CHANGED`, `NOTE_BUSY` | A person changed the block; a foreign file has the name; the front matter has no end, does not hold `updated` exactly once, or holds a part of the block; the note changed during the write | Item stays in the queue |
| `FILESYSTEM` | Any other file error | Item stays in the queue, or ends the run outside an item |
| `CONFIG_PATH`, `CONFIG_URL`, `CONFIG_TOKEN`, `CONFIG_INVALID`, `VAULT_MISSING` | A setting breaks its rule | No run |

## Related Documents

- [SPEC-0001](../spec.md)
- [Plan](../plan.md)
- [PROD-AD-0001](../../../02.architecture/01.descriptions/0001-desktop-receiver.md)
