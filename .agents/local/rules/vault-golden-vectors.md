# Vault Receiver Golden Vectors and Safety

Applies to `modules/vault-receiver/**`, `modules/https-client/**`, and `scripts/project/checks.py`.

1. **Shared Golden Vectors**: `modules/vault-receiver/tests/data/item-id-v1.vectors.json` and `modules/vault-receiver/tests/data/note-output-v1.vectors.json` define byte-exact compatibility with the upstream queue/note contract. Do not edit these files casually; any intentional upstream contract change must update both vectors and their SHA-256 entries in `SCAN_ACCEPTED` (`scripts/project/checks.py`).
2. **Crate Border Invariant (`WS-ADR-0001`)**: `modules/vault-receiver` and `modules/wiki` must never depend on Tauri, environment variables, or each other. `modules/https-client` is the sole internal dependency allowed, verified by each crate's `tests/borders.rs`.
3. **Write-Before-Ack & Lock Safety**: Never acknowledge a queue item before writing `pending`, writing the note atomically on the same volume, and recording `current`. Never overwrite user-edited blocks or foreign files; preserve `.hermes-layout.lock` recovery semantics.
4. **Synthetic Data Only**: Tests use synthetic data and local mock servers exclusively. Never include real notes, real document IDs, internal hostnames, or real tokens in fixtures, logs, or error codes.
