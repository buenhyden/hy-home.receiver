//! Sending material to the wiki and reading what became of it, against a server on this PC.

#[path = "../../vault-receiver/tests/common/server.rs"]
mod server;

use serde_json::{Value, json};
use server::{Reply, Server, with_header};
use std::time::Duration;
use wiki::library::{LARGEST, check_file};
use wiki::types::{Library, Refusal, State, Stop};
use wiki::{Times, Wiki};

const TOKEN: &str = "token-of-a-test-1234";
const PDF: &[u8] = "%PDF-1.7\r\n\0합성 자료\n".as_bytes();
const LINK: &str = "https://example.com/a?b=c";

fn answer(status: u16, contract: &str, body: &Value) -> Reply {
    let header = format!("Wiki-Contract: {contract}");
    with_header(status, &header, body.to_string().as_bytes())
}

fn me() -> Reply {
    let rights = json!({"합성": ["document:add"], "read": ["evidence:read"], "closed": []});
    answer(200, "1.0", &json!({ "projects": rights }))
}

fn stored() -> Reply {
    answer(202, "1.0", &json!({"path": "a.pdf", "already": false}))
}

fn refused(status: u16, code: &str) -> Reply {
    let body = json!({"code": code}).to_string();
    with_header(status, "Content-Type: application/json", body.as_bytes())
}

fn wiki(server: &Server) -> Wiki {
    let long = Duration::from_secs(20);
    within(server, long)
}

fn within(server: &Server, sending: Duration) -> Wiki {
    let times = Times {
        file: sending,
        link: sending,
        ..Times::default()
    };
    Wiki::new(&server.address, Some(server.ca.as_bytes()), TOKEN, times).unwrap()
}

/// What the wiki says to one file and to one address, each after the rights were read.
fn both(reply: &Reply) -> [Result<bool, &'static str>; 2] {
    let server = Server::new(vec![me(), reply.clone(), me(), reply.clone()]);
    let wiki = wiki(&server);
    let file = wiki.send_file("합성", "a.pdf", PDF);
    let link = wiki.send_link("합성", LINK);
    assert_eq!(server.requests().len(), 4);
    [file, link].map(|sent| sent.map(|sent| sent.already))
}

#[test]
fn a_request_waits_a_little_longer_than_the_wiki_does() {
    let Times {
        usual, file, link, ..
    } = Times::default();
    assert_eq!(
        [usual, file, link].map(|time| time.as_secs()),
        [60, 75, 100]
    );
}

#[test]
fn a_file_arrives_as_it_is() {
    let server = Server::new(vec![me(), stored()]);
    let sent = wiki(&server)
        .send_file("합성", "보고서 & 1.pdf", PDF)
        .unwrap();
    assert!(!sent.already);
    let requests = server.requests();
    assert!(requests[0].starts_with("GET /v1/auth/me "));
    let (head, body) = requests[1].split_once("\r\n\r\n").unwrap();
    let (line, _) = head.split_once(" HTTP/").unwrap();
    assert_eq!(
        line,
        "POST /v1/library/files?name=%EB%B3%B4%EA%B3%A0%EC%84%9C+%26+1.pdf&project=%ED%95%A9%EC%84%B1"
    );
    let head = head.to_ascii_lowercase();
    assert!(head.contains("content-type: application/pdf"));
    assert!(head.contains(&format!("authorization: bearer {TOKEN}")));
    assert_eq!(body.as_bytes(), PDF);
}

#[test]
fn an_address_arrives_as_it_is() {
    let known = answer(202, "1.3", &json!({"path": "a", "already": true, "new": 1}));
    let server = Server::new(vec![me(), known]);
    let sent = wiki(&server).send_link("합성", LINK).unwrap();
    assert!(sent.already);
    let requests = server.requests();
    let (head, body) = requests[1].split_once("\r\n\r\n").unwrap();
    assert!(head.starts_with("POST /v1/library/links "));
    let body: Value = serde_json::from_str(body).unwrap();
    assert_eq!(body, json!({"url": LINK, "project": "합성"}));
}

#[test]
fn nothing_leaves_without_the_right_and_the_contract() {
    let other = json!({"projects": {"합성": ["document:add"]}});
    for (first, project, code) in [
        (me(), "read", "DENIED"),
        (me(), "closed", "DENIED"),
        (me(), "other", "DENIED"),
        (answer(200, "2.0", &other), "합성", "CONTRACT"),
        (refused(401, "UNAUTHENTICATED"), "합성", "UNAUTHENTICATED"),
    ] {
        let server = Server::new(vec![first.clone(), first, stored(), stored()]);
        let wiki = wiki(&server);
        let file = wiki.send_file(project, "a.pdf", PDF);
        assert_eq!(file.map(|sent| sent.already), Err(code));
        let link = wiki.send_link(project, LINK);
        assert_eq!(link.map(|sent| sent.already), Err(code));
        let asked = |request: &String| request.starts_with("GET /v1/auth/me ");
        assert!(server.requests().iter().all(asked));
    }
}

#[test]
fn a_faulty_file_is_refused_here() {
    let mut large = PDF.to_vec();
    large.resize(LARGEST, b' ');
    assert_eq!(check_file(&"a".repeat(500), &large), Ok(()));
    large.push(b' ');
    let long = "a".repeat(501);
    let server = Server::new(vec![me()]);
    for (name, pdf, code) in [
        ("a.pdf", large.as_slice(), "FILE_TOO_LARGE"),
        ("a.pdf", b"PK a zip", "FILE_NOT_A_PDF"),
        ("a.pdf", b"", "FILE_NOT_A_PDF"),
        ("", PDF, "FILE_NAME"),
        ("a\nb.pdf", PDF, "FILE_NAME"),
        (long.as_str(), PDF, "FILE_NAME"),
    ] {
        assert_eq!(check_file(name, pdf), Err(code));
        let sent = wiki(&server).send_file("합성", name, pdf);
        assert_eq!(sent.map(|sent| sent.already), Err(code));
    }
    assert_eq!(server.connections(), 0);
}

/// Only an answer that says so is a refusal. A person who reads "failed" would send again.
#[test]
fn whatever_is_not_clear_is_unknown() {
    let body = json!({"path": "a.pdf", "already": false});
    let Reply::Bytes(whole) = stored() else {
        unreachable!()
    };
    let large = json!({"path": "a", "already": false, "x": "x".repeat(9 * 1024 * 1024)});
    for unclear in [
        Reply::Bytes(vec![]),
        Reply::Bytes(whole[..whole.len() - 3].to_vec()),
        answer(202, "2.0", &body),
        with_header(202, "X: 1", body.to_string().as_bytes()),
        answer(202, "1.0", &json!({"path": "a.pdf"})),
        with_header(202, "Wiki-Contract: 1.0", b"no JSON"),
        answer(202, "1.0", &large),
        answer(200, "1.0", &body),
        with_header(502, "X: 1", b"<html>"),
        refused(409, "NEW_CODE"),
        refused(401, "UNAUTHENTICATED"),
        // A refusal does not come with an answer that says yes.
        answer(202, "1.0", &json!({"code": "BUSY"})),
        answer(200, "1.0", &json!({"code": "BUSY"})),
    ] {
        assert_eq!(both(&unclear), [Err("SENT_UNKNOWN"); 2]);
    }
    let server = Server::new(vec![me(), Reply::Slowly(vec![], vec![b'x'; 200])]);
    let sent = within(&server, Duration::from_millis(500)).send_file("합성", "a.pdf", PDF);
    assert_eq!(sent.map(|sent| sent.already), Err("SENT_UNKNOWN"));
    assert_eq!(server.requests().len(), 2);
}

#[test]
fn every_refusal_has_its_own_code() {
    for (said, code) in [
        ("DENIED", "SEND_DENIED"),
        ("NO_FOLDER", "SEND_NO_FOLDER"),
        ("LIBRARY_FULL", "SEND_LIBRARY_FULL"),
        ("INTAKE_OFF", "SEND_INTAKE_OFF"),
        ("BUSY", "SEND_BUSY"),
    ] {
        assert_eq!(both(&refused(409, said)), [Err(code); 2]);
    }
    for (said, code) in [
        ("NOT_A_PDF", "SEND_NOT_A_PDF"),
        ("TOO_LARGE", "SEND_TOO_LARGE"),
        ("TOO_SLOW", "SEND_TOO_SLOW"),
        ("NAME_NOT_ALLOWED", "SEND_NAME_NOT_ALLOWED"),
    ] {
        assert_eq!(both(&refused(422, said)), [Err(code), Err("SENT_UNKNOWN")]);
    }
    for (said, code) in [
        ("LINK_NOT_ALLOWED", "SEND_LINK_NOT_ALLOWED"),
        ("LINK_IS_PDF", "SEND_LINK_IS_PDF"),
        ("PAGE_NEEDS_LOGIN", "SEND_PAGE_NEEDS_LOGIN"),
        ("PAGE_BLOCKED", "SEND_PAGE_BLOCKED"),
        ("PAGE_EMPTY", "SEND_PAGE_EMPTY"),
        ("PAGE_UNREADABLE", "SEND_PAGE_UNREADABLE"),
        ("PAGE_NOT_FOUND", "SEND_PAGE_NOT_FOUND"),
        ("PAGE_BUSY", "SEND_PAGE_BUSY"),
        ("READER_UNAVAILABLE", "SEND_READER_UNAVAILABLE"),
    ] {
        assert_eq!(both(&refused(422, said)), [Err("SENT_UNKNOWN"), Err(code)]);
    }
}

fn listed(state: &str, reason: &Value, stopped: &Value) -> Library {
    let item = json!({"path": "a.pdf", "size": 3, "stored_at": "2026-12-31T00:00:00Z",
        "state": state, "reason": reason, "document": null});
    let body = json!({"items": [item], "more": true, "stopped": stopped});
    let server = Server::new(vec![answer(200, "1.0", &body)]);
    let library = wiki(&server).library("합성").unwrap();
    let request = &server.requests()[0];
    assert!(request.starts_with("GET /v1/library?project=%ED%95%A9%EC%84%B1 "));
    library
}

#[test]
fn the_list_tells_every_state_and_reason() {
    let none = Value::Null;
    for (said, state) in [
        ("WAITING", State::Waiting),
        ("SEARCHABLE", State::Searchable),
        ("REFUSED", State::Refused),
        ("NEW", State::Unknown),
    ] {
        let library = listed(said, &none, &none);
        assert!(library.more && library.stopped.is_none());
        assert_eq!(library.items[0].state, state);
        assert_eq!(library.items[0].reason, None);
    }
    for (said, reason) in [
        ("NO_TEXT", Refusal::NoText),
        ("PAGES_WITHOUT_TEXT", Refusal::PagesWithoutText),
        ("ENCRYPTED", Refusal::Encrypted),
        ("UNREADABLE", Refusal::Unreadable),
        ("TOO_COMPLEX", Refusal::TooComplex),
        ("TOO_LARGE", Refusal::TooLarge),
        ("SENSITIVE_CONTENT", Refusal::SensitiveContent),
        ("NEW", Refusal::Unknown),
    ] {
        let library = listed("REFUSED", &json!(said), &none);
        assert_eq!(library.items[0].reason, Some(reason));
    }
    // The app has another TOO_LARGE, for an answer.
    assert_eq!(json!(Refusal::TooLarge), "MATERIAL_TOO_LARGE");
    for (said, stop) in [
        ("FOLDER_SHRANK", Stop::FolderShrank),
        ("FOLDER_WAS_MISSING", Stop::FolderWasMissing),
        ("SOURCE_TOO_LARGE", Stop::SourceTooLarge),
        ("NEW", Stop::Unknown),
    ] {
        let library = listed("WAITING", &none, &json!(said));
        assert_eq!(library.stopped, Some(stop));
    }
}

#[test]
fn a_faulty_project_is_not_asked_for() {
    let server = Server::new(vec![me()]);
    for project in ["", "a\nb", &"a".repeat(201)] {
        let list = wiki(&server).library(project);
        assert_eq!(list.map(|list| list.more), Err("INVALID"));
    }
    assert_eq!(server.connections(), 0);
}

#[test]
fn only_the_projects_that_take_material_are_named() {
    let server = Server::new(vec![me()]);
    assert_eq!(wiki(&server).takers().unwrap(), ["합성"]);
}
