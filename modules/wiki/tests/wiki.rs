//! The requests to the wiki and what the module makes of its answers, against a server on this PC.

#[path = "../../vault-receiver/tests/common/server.rs"]
mod server;

use serde_json::{Value, json};
use server::{Reply, Server, with_header};
use std::path::Path;
use std::time::Duration;
use wiki::types::{Kind, Meaning, Outcome, Reason, Standing, Status};
use wiki::{Model, Question, Scope, Times, Wiki, connect};

const TOKEN: &str = "token-of-a-test-1234";
const ID: &str = "0190a1b2-0000-7000-8000-000000000001";
const SOURCE: &str = "0190a1b2-0000-7000-8000-000000000002";

fn answer(status: u16, contract: &str, body: &Value) -> Reply {
    let header = format!("Wiki-Contract: {contract}");
    with_header(status, &header, body.to_string().as_bytes())
}

fn good(body: &Value) -> Reply {
    answer(200, "1.0", body)
}

fn wiki(server: &Server) -> Wiki {
    let long = Duration::from_secs(20);
    within(server, long, long)
}

fn within(server: &Server, usual: Duration, answer: Duration) -> Wiki {
    let times = Times {
        usual,
        answer,
        ..Times::default()
    };
    Wiki::new(&server.address, Some(server.ca.as_bytes()), TOKEN, times).unwrap()
}

fn question(text: &str) -> Question<'_> {
    Question {
        text,
        scope: Scope::Project("synthetic"),
        day: None,
    }
}

fn passage() -> Value {
    json!({
        "evidence": format!("/v1/evidence/{ID}/0"), "source": SOURCE, "project": "synthetic",
        "source_kind": "git", "repository": "owner/name", "path": "docs/a.md",
        "first_line": 1, "last_line": 3, "heading": "Title", "first_commit": "abc",
        "observed_from": "2026-12-01T00:00:00Z", "observed_to": null,
    })
}

fn found() -> Value {
    let mut result = passage();
    result["text"] = json!("A text");
    result["text_cut"] = json!(false);
    json!({
        "status": "FOUND", "meaning": "USED", "complete": true, "gaps": [], "sources": [],
        "results": [result],
        "knowledge": {"meaning": "USED", "complete": true, "pages": [{
            "page": ID, "project": "synthetic", "title": "Page", "claim": "A claim",
            "claim_cut": false, "standing": "SUPPORTED", "approved_at": "2026-12-01T00:00:00Z",
        }]},
        "time_scope": {"requested": null, "resolved": null},
    })
}

fn answered() -> Value {
    json!({
        "status": "ANSWERED", "model": "a-model", "cost_usd": null, "cost_is_most": false,
        "generation": {"attempted": true, "completed": true, "succeeded": true},
        "excerpts": [{"text": "A text", "table_head": null, "first_line": 1, "last_line": 1,
            "evidence": format!("/v1/evidence/{ID}/0"), "doubted": null}],
        "evidence": [{"evidence": format!("/v1/evidence/{ID}/0"), "repository": "owner/name",
            "path": "docs/a.md"}],
        "complete": true, "gaps": [], "sources": [],
    })
}

fn passage_read() -> Value {
    let mut evidence = passage();
    evidence["observed_to"] = json!("2026-12-02T00:00:00Z");
    evidence["body"] = json!("A text");
    evidence
}

fn beside() -> Value {
    json!({"document": null, "source_kind": "git", "repository": "owner/name",
        "first_commit": "abc"})
}

fn document() -> Value {
    json!({
        "document": ID, "project": "synthetic", "source_kind": "document", "repository": "notes",
        "path": "a.md", "first_commit": "abc", "observed_to": null, "body": "# Title",
    })
}

/// The first line of every request and its body.
fn sent(server: &Server) -> Vec<(String, Value)> {
    let parts = |request: &String| {
        let (head, body) = request.split_once("\r\n\r\n").unwrap();
        assert!(head.contains(&format!("Bearer {TOKEN}")));
        let line = head.lines().next().unwrap().to_owned();
        (line, serde_json::from_str(body).unwrap_or(Value::Null))
    };
    server.requests().iter().map(parts).collect()
}

#[test]
fn a_search_names_its_project_and_brings_both_kinds() {
    let server = Server::new(vec![good(&found())]);
    let result = wiki(&server).search(&question("a word")).unwrap();
    assert_eq!(result.status, Status::Found);
    assert_eq!(result.results[0].passage.source_kind, Kind::Git);
    assert_eq!(result.knowledge.pages[0].title, "Page");
    // The screen gets the same fields.
    assert_eq!(serde_json::to_value(&result).unwrap(), found());
    let body = json!({"query": "a word", "project": "synthetic", "as_of": null});
    assert_eq!(sent(&server), [("POST /v1/search HTTP/1.1".into(), body)]);
}

#[test]
fn everything_and_a_day_are_said_in_words() {
    let server = Server::new(vec![good(&found())]);
    let asked = Question {
        scope: Scope::Everything,
        day: Some("2026-12-30"),
        ..question("a word")
    };
    wiki(&server).search(&asked).unwrap();
    let body = json!({"query": "a word", "project": null, "as_of": "2026-12-30"});
    assert_eq!(sent(&server)[0].1, body);
}

#[test]
fn bad_values_send_nothing() {
    let server = Server::new(vec![]);
    let wiki = wiki(&server);
    let long = "가".repeat(201);
    for text in ["", "  ", "a\0b", &long] {
        assert_eq!(wiki.search(&question(text)).err(), Some("INVALID"));
    }
    for project in ["", "a\nb", &long] {
        let scope = Scope::Project(project);
        let asked = Question {
            scope,
            ..question("a")
        };
        assert_eq!(wiki.search(&asked).err(), Some("INVALID"));
        assert_eq!(wiki.answer(&asked, Model::Local).err(), Some("INVALID"));
    }
    let days = [
        "",
        "2026-13-01",
        "2026-02-30",
        "2026-1-1",
        "30.12.2026",
        "+026-12-10",
        "2026-12-3가",
        "가나다라마바",
    ];
    for day in days.map(Some) {
        let asked = Question {
            day,
            ..question("a")
        };
        assert_eq!(wiki.search(&asked).err(), Some("INVALID"), "{day:?}");
    }
    for id in [
        "",
        "..",
        "a/b",
        "0190a1b2000070008000000000000001",
        &ID[1..],
    ] {
        assert_eq!(wiki.document(id).err(), Some("INVALID"));
        assert_eq!(wiki.evidence(id, 0).err(), Some("INVALID"));
        assert_eq!(wiki.beside(id, "a.md").err(), Some("INVALID"));
    }
    assert_eq!(wiki.evidence(ID, u32::MAX).err(), Some("INVALID"));
    let long = "a".repeat(4097);
    for path in ["", &long] {
        assert_eq!(wiki.beside(ID, path).err(), Some("INVALID"));
    }
    assert!(Model::parse("another").is_err());
    assert_eq!(server.connections(), 0);
}

#[test]
fn the_largest_values_are_sent() {
    let server = Server::new(vec![good(&found()), good(&passage_read()), good(&beside())]);
    let wiki = wiki(&server);
    let long = "가".repeat(200);
    let asked = Question {
        scope: Scope::Project(&long),
        ..question(&long)
    };
    wiki.search(&asked).unwrap();
    wiki.evidence(ID, i32::MAX.unsigned_abs()).unwrap();
    wiki.beside(ID, &"a".repeat(4096)).unwrap();
    assert_eq!(server.connections(), 3);
}

#[test]
fn another_company_is_not_asked_about_a_day() {
    let server = Server::new(vec![good(&answered())]);
    let asked = Question {
        day: Some("2026-12-30"),
        ..question("a word")
    };
    let wiki = wiki(&server);
    for name in ["anthropic", "openai", "google"] {
        let model = Model::parse(name).unwrap();
        assert_eq!(wiki.answer(&asked, model).err(), Some("INVALID"));
    }
    assert_eq!(server.connections(), 0);
    wiki.answer(&asked, Model::Local).unwrap();
}

#[test]
fn an_answer_keeps_the_text_and_its_place() {
    let server = Server::new(vec![good(&answered())]);
    let model = Model::parse("openai").unwrap();
    let said = wiki(&server).answer(&question("a word"), model).unwrap();
    assert_eq!(serde_json::to_value(&said).unwrap(), answered());
    let body = json!({"query": "a word", "project": "synthetic", "as_of": null, "model": "openai"});
    assert_eq!(sent(&server), [("POST /v1/answers HTTP/1.1".into(), body)]);
}

#[test]
fn only_projects_whose_evidence_may_be_read() {
    let me = json!({"principal": "someone", "projects": {
        "b": ["evidence:read", "knowledge:read"], "a": ["evidence:read"], "c": ["sources:read"],
    }});
    let server = Server::new(vec![good(&me)]);
    assert_eq!(wiki(&server).projects().unwrap(), ["a", "b"]);
    assert_eq!(sent(&server)[0].0, "GET /v1/auth/me HTTP/1.1");
}

#[test]
fn reading_goes_to_the_named_document() {
    let offers = json!([{"company": "openai", "model": "m"}, {"company": "new", "model": "n"}]);
    let models = json!({"models": offers, "spent_usd": 0.5, "limit_usd": null});
    let replies = [&passage_read(), &document(), &beside(), &models];
    let server = Server::new(replies.map(good).into());
    let wiki = wiki(&server);
    let read = wiki.evidence(ID, 7).unwrap();
    assert!(read.passage.observed_to.is_some());
    assert_eq!(wiki.document(ID).unwrap().body, "# Title");
    assert_eq!(wiki.beside(ID, "../b c&d=?.md").unwrap().document, None);
    // A company that this app cannot ask is not offered.
    assert_eq!(wiki.models().unwrap().models.len(), 1);
    let lines: Vec<_> = sent(&server).into_iter().map(|(line, _)| line).collect();
    let expected = [
        format!("GET /v1/evidence/{ID}/7 HTTP/1.1"),
        format!("GET /v1/documents/{ID} HTTP/1.1"),
        format!("GET /v1/documents/{ID}/beside?path=..%2Fb+c%26d%3D%3F.md HTTP/1.1"),
        "GET /v1/answers/models HTTP/1.1".into(),
    ];
    assert_eq!(lines, expected);
}

#[test]
fn only_contract_one_is_read() {
    for contract in ["2.0", "10.0", "1", "x1.0", ""] {
        let server = Server::new(vec![answer(200, contract, &document())]);
        let said = wiki(&server).document(ID).err();
        assert_eq!(said, Some("CONTRACT"), "{contract}");
    }
    let without = with_header(200, "X-Other: 1.0", document().to_string().as_bytes());
    let server = Server::new(vec![without]);
    assert_eq!(wiki(&server).document(ID).err(), Some("CONTRACT"));
}

#[test]
fn a_later_contract_one_may_add_fields_and_values() {
    let mut later = found();
    later["new"] = json!({"a": 1});
    later["status"] = json!("NEW");
    later["meaning"] = json!("NEW");
    later["results"][0]["source_kind"] = json!("new");
    later["knowledge"]["pages"][0]["standing"] = json!("NEW");
    later["gaps"] = json!([{"source": SOURCE, "reason": "NEW"}]);
    let server = Server::new(vec![answer(200, "1.1", &later)]);
    let result = wiki(&server).search(&question("a word")).unwrap();
    assert_eq!(result.status, Status::Unknown);
    assert_eq!(result.meaning, Meaning::Unknown);
    assert_eq!(result.results[0].passage.source_kind, Kind::Unknown);
    assert_eq!(result.knowledge.pages[0].standing, Standing::Unknown);
    assert_eq!(result.gaps[0].reason, Reason::Unknown);
    let mut later = answered();
    later["status"] = json!("NEW");
    let server = Server::new(vec![answer(200, "1.1", &later)]);
    let said = wiki(&server).answer(&question("a word"), Model::Local);
    assert_eq!(said.unwrap().status, Outcome::Unknown);
}

#[test]
fn a_missing_or_strange_field_is_an_invalid_response() {
    for field in ["body", "path", "observed_to"] {
        let (mut missing, mut strange) = (document(), document());
        missing.as_object_mut().unwrap().remove(field);
        strange[field] = json!(5);
        for body in [missing, strange] {
            let server = Server::new(vec![good(&body)]);
            let said = wiki(&server).document(ID).err();
            assert_eq!(said, Some("INVALID_RESPONSE"), "{field}");
        }
    }
    let server = Server::new(vec![with_header(200, "Wiki-Contract: 1.0", b"no JSON")]);
    assert_eq!(wiki(&server).document(ID).err(), Some("INVALID_RESPONSE"));
}

#[test]
fn only_known_codes_pass() {
    for (status, code, expected) in [
        (401, "UNAUTHENTICATED", "UNAUTHENTICATED"),
        (403, "DENIED", "DENIED"),
        (403, "ORIGIN_DENIED", "ORIGIN_DENIED"),
        (404, "NOT_FOUND", "NOT_FOUND"),
        (422, "INVALID", "INVALID"),
        (503, "AUTH_UNAVAILABLE", "AUTH_UNAVAILABLE"),
        (503, "AUTH_UNCONFIGURED", "AUTH_UNCONFIGURED"),
        (503, "BUSY", "BUSY"),
        (503, "UNAVAILABLE", "UNAVAILABLE"),
        (503, "RECOVERY_UNCERTAIN", "RECOVERY_UNCERTAIN"),
        (503, "ANSWERS_OFF", "ANSWERS_OFF"),
        (503, "EXTERNAL_OFF", "EXTERNAL_OFF"),
        (500, "a private text", "UNEXPECTED"),
    ] {
        let body = json!({"code": code, "message": "a private text"}).to_string();
        // A refusal can come from a proxy, so it needs no contract.
        let server = Server::new(vec![with_header(status, "X-Other: 1", body.as_bytes())]);
        assert_eq!(wiki(&server).document(ID).err(), Some(expected));
    }
    for (status, expected) in [
        (401, "UNAUTHENTICATED"),
        (403, "DENIED"),
        (502, "UNEXPECTED"),
        (302, "UNEXPECTED"),
    ] {
        let elsewhere = "Location: https://127.0.0.1/";
        let server = Server::new(vec![with_header(status, elsewhere, b"")]);
        assert_eq!(wiki(&server).document(ID).err(), Some(expected));
        assert_eq!(server.connections(), 1);
    }
}

#[test]
fn a_request_is_sent_once_and_an_answer_has_its_own_time() {
    let head = "HTTP/1.1 200 X\r\nWiki-Contract: 1.0\r\nContent-Length: 100\r\n\r\n";
    let slow = || Reply::Slowly(head.into(), vec![b' '; 100]);
    let (short, long) = (Duration::from_millis(500), Duration::from_secs(60));
    let server = Server::new(vec![slow(), good(&document())]);
    let said = within(&server, short, long).document(ID).err();
    assert_eq!((said, server.connections()), (Some("TIMEOUT"), 1));
    let server = Server::new(vec![slow(), good(&answered())]);
    let said = within(&server, long, short).answer(&question("a word"), Model::Local);
    assert_eq!((said.err(), server.connections()), (Some("TIMEOUT"), 1));
    let times = Times::default();
    let seconds = (times.usual.as_secs(), times.answer.as_secs());
    assert_eq!(seconds, (60, 180));
}

#[test]
fn the_named_ca_file_is_used() {
    let server = Server::new(vec![good(&document())]);
    let name = format!("hy-home-receiver-test-ca-{}.pem", std::process::id());
    let file = std::env::temp_dir().canonicalize().unwrap().join(name);
    std::fs::write(&file, &server.ca).unwrap();
    let path = file.display().to_string();
    let path = Path::new(path.trim_start_matches(r"\\?\"));
    let wiki = connect(&server.address, Some(path), TOKEN);
    std::fs::remove_file(&file).unwrap();
    assert!(wiki.ok().unwrap().document(ID).is_ok());
}

#[test]
fn a_large_answer_is_not_read() {
    let mut large = document();
    large["body"] = json!("a".repeat(8 * 1024 * 1024));
    let server = Server::new(vec![good(&large)]);
    assert_eq!(wiki(&server).document(ID).err(), Some("TOO_LARGE"));
}

#[test]
fn another_certificate_gets_no_token() {
    let server = Server::new(vec![good(&document())]);
    let other = Server::new(vec![]);
    let ca = Some(other.ca.as_bytes());
    let wiki = Wiki::new(&server.address, ca, TOKEN, Times::default()).unwrap();
    assert_eq!(wiki.document(ID).err(), Some("TLS"));
    assert!(server.requests().is_empty());
}

#[test]
fn every_faulty_setting_is_named() {
    let names = |address: &str, ca: Option<&Path>, token: &str| {
        let problems = connect(address, ca, token).err().unwrap_or_default();
        let named = problems.into_iter().map(|p| (p.setting, p.code));
        named.collect::<Vec<_>>()
    };
    assert_eq!(names("https://wiki.example", None, TOKEN), []);
    let all = [
        ("wiki_address", "CONFIG_URL"),
        ("wiki_ca_file", "CONFIG_PATH"),
        ("wiki_token", "CONFIG_TOKEN"),
    ];
    let share = Some(Path::new(r"\\server\ca.pem"));
    assert_eq!(names("http://wiki.example", share, "short"), all);
    for address in [
        "https://wiki.example/path",
        "https://name@wiki.example",
        "https://wiki.example/?a=b",
        "",
    ] {
        assert_eq!(names(address, None, TOKEN), all[..1], "{address}");
    }
    // A file that is there but holds no certificate.
    let own = Path::new(env!("CARGO_MANIFEST_DIR")).join("Cargo.toml");
    // The tools may write the path of this folder with `..`, which is refused.
    let own = own.canonicalize().unwrap().display().to_string();
    let own = Path::new(own.trim_start_matches(r"\\?\"));
    let no_certificate = [("wiki_ca_file", "CONFIG_INVALID")];
    assert_eq!(
        names("https://wiki.example", Some(own), TOKEN),
        no_certificate
    );
}
