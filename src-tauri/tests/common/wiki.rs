//! The answers of a synthetic wiki.

// The example does not need all of it.
#![allow(dead_code)]

use super::server::{Reply, with_header};
use serde_json::{Value, json};

pub const TOKEN: &str = "synthetic-wiki-token";
pub const SEND_TOKEN: &str = "synthetic-send-token";
pub const ID: &str = "0190a1b2-0000-7000-8000-000000000001";
pub const COMMIT: &str = "abababababababababababababababababababab";
const BODY: &str = "# 합성 문서\n\n본문입니다. [이웃 문서](b.md)와 [바깥](https://example.com/a)\n";

pub fn good(body: &Value) -> Reply {
    with_header(200, "Wiki-Contract: 1.0", body.to_string().as_bytes())
}

pub fn refused(status: u16, code: &str) -> Reply {
    let body = json!({"code": code}).to_string();
    with_header(status, "Content-Type: application/json", body.as_bytes())
}

fn passage() -> Value {
    json!({
        "evidence": format!("/v1/evidence/{ID}/0"), "source": ID, "project": "synthetic",
        "source_kind": "git", "repository": "owner/name", "path": "docs/a.md", "first_line": 1,
        "last_line": 3, "heading": "합성 문서", "first_commit": COMMIT,
        "observed_from": "2026-12-01T00:00:00Z", "observed_to": null,
    })
}

pub fn document() -> Value {
    json!({
        "document": ID, "project": "synthetic", "source_kind": "git", "repository": "owner/name",
        "path": "docs/a.md", "first_commit": COMMIT, "observed_to": null, "body": BODY,
    })
}

fn found() -> Value {
    let mut result = passage();
    result["text"] = "본문입니다.".into();
    result["text_cut"] = false.into();
    json!({
        "status": "FOUND", "meaning": "USED", "complete": true, "gaps": [], "sources": [],
        "results": [result],
        "knowledge": {"meaning": "USED", "complete": true, "pages": [{
            "page": ID, "project": "synthetic", "title": "합성 페이지", "claim": "합성 주장",
            "claim_cut": false, "standing": "SUPPORTED", "approved_at": "2026-12-01T00:00:00Z",
        }]},
        "time_scope": {"requested": null, "resolved": null},
    })
}

pub fn answered() -> Value {
    json!({
        "status": "ANSWERED", "model": "synthetic-model", "cost_usd": null, "cost_is_most": false,
        "generation": {"attempted": true, "completed": true, "succeeded": true},
        "excerpts": [{"text": "본문입니다.", "table_head": null, "first_line": 3, "last_line": 3,
            "evidence": format!("/v1/evidence/{ID}/0"), "doubted": false}],
        "evidence": [{"evidence": format!("/v1/evidence/{ID}/0"), "repository": "owner/name",
            "path": "docs/a.md"}],
        "complete": true, "gaps": [], "sources": [],
    })
}

fn library() -> Value {
    let item = |path: &str, state: &str, reason: Value, document: Value| {
        json!({"path": path, "size": 1024, "stored_at": "2026-12-31T00:00:00Z", "state": state,
            "reason": reason, "document": document})
    };
    json!({
        "items": [
            item("new.pdf", "WAITING", Value::Null, Value::Null),
            item("a.pdf", "SEARCHABLE", Value::Null, ID.into()),
            item("scan.pdf", "REFUSED", "NO_TEXT".into(), Value::Null),
        ],
        "more": false, "stopped": null,
    })
}

/// What the wiki says to a request, or `None` for a request to something else.
pub fn answer(request: &str) -> Option<Reply> {
    let address = request.split(' ').nth(1)?;
    let path = address.strip_prefix("/v1/")?;
    // Every token has its own right, so that one at the wrong place is noticed.
    let sending = request.contains(&format!("Bearer {SEND_TOKEN}"));
    if path != "auth/me" && path.starts_with("library") != sending {
        return Some(refused(403, "DENIED"));
    }
    let right = if sending {
        "document:add"
    } else {
        "evidence:read"
    };
    let answer = match path {
        "auth/me" => json!({"projects": {"synthetic": [right], "closed": []}}),
        path if path.starts_with("library?") => library(),
        path if path.starts_with("library/") => {
            let stored = json!({"path": "synthetic.pdf", "already": false}).to_string();
            return Some(with_header(202, "Wiki-Contract: 1.0", stored.as_bytes()));
        }
        "search" => found(),
        "answers/models" => json!({
            "models": [{"company": "anthropic", "model": "synthetic-model"}],
            "spent_usd": 0.5, "limit_usd": 10.0,
        }),
        "answers" => answered(),
        path if path.starts_with("evidence/") => {
            let mut evidence = passage();
            evidence["body"] = BODY.into();
            evidence
        }
        path if path.contains("/beside?") => json!({
            "document": ID, "source_kind": "git", "repository": "owner/name",
            "first_commit": COMMIT,
        }),
        path if path.starts_with("documents/") => document(),
        _ => return None,
    };
    Some(good(&answer))
}
