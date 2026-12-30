//! The answers of a synthetic Gateway.

use super::server::{Reply, json};
use serde_json::{Value, json as value};
use vault_receiver::note::sha256;

pub const TEXT: &str = "### 기사\n출처: https://example.com/a\n\n본문\n";
const ID: &str = "00000000-0000-4000-8000-000000000000";

pub fn page(run_ids: &[&str]) -> Reply {
    let item = |run_id: &&str| {
        value!({
            "id": ID, "run_id": run_id, "bundle": "R-Synthetic", "doc_id": "synthetic-doc",
            "doc_modified": "2026-12-24T01:02:03.456Z", "sha256": sha256(TEXT),
            "source_url": "https://docs.google.com/document/d/synthetic-doc",
            "content": TEXT, "received_at": "2026-12-24T01:02:03.456Z",
        })
    };
    let items: Vec<Value> = run_ids.iter().map(item).collect();
    json(
        200,
        &value!({"items": items, "next_after": null}).to_string(),
    )
}

pub fn acked() -> Reply {
    let body = value!({"id": ID, "state": "written", "duplicate": false});
    json(200, &body.to_string())
}
