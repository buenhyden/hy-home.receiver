//! The signals, against a collector on this PC.

mod common;
#[path = "common/server.rs"]
mod server;

use common::Folder;
use serde_json::{Value, json as value};
use server::{Reply, Server, json, with_header};
use std::fs;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;
use std::time::{Duration, SystemTime, UNIX_EPOCH};
use vault_receiver::gateway::Client;
use vault_receiver::signal::{Outcome, Signals};

const NANOS: &str = "1798700000250000000";
const STALLED: &str = "blog_receiver_backup_stalled_notes";
const LAST_RUN: &str = "blog_receiver_backup_last_run_timestamp_seconds";
const OUTCOME: &str = "blog_receiver_backup_last_outcome";

fn now() -> SystemTime {
    UNIX_EPOCH + Duration::from_millis(1_798_700_000_250)
}

fn with<T>(server: &Server, send: impl FnOnce(&Signals) -> T) -> T {
    let client = Client::new(Some(server.ca.as_bytes()), Duration::from_secs(20)).unwrap();
    send(&Signals {
        client: &client,
        address: &format!("{}/collect/v1/metrics", server.address),
        token: "signal-token-of-a-test",
        service: "receiver-of-a-test",
    })
}

/// The one request with these gauges.
fn body(gauges: &[(&str, f64)]) -> Value {
    let metrics: Vec<Value> = gauges
        .iter()
        .map(|(name, number)| {
            value!({"name": name, "gauge": {"dataPoints": [{"timeUnixNano": NANOS, "asDouble": number}]}})
        })
        .collect();
    value!({"resourceMetrics": [{
        "resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "receiver-of-a-test"}}]},
        "scopeMetrics": [{"scope": {"name": "receiver-of-a-test"}, "metrics": metrics}],
    }]})
}

fn sent(server: &Server) -> Value {
    let requests = server.requests();
    assert_eq!(requests.len(), 1);
    let (head, body) = requests[0].split_once("\r\n\r\n").unwrap();
    assert!(head.starts_with("POST /collect/v1/metrics HTTP/1.1\r\n"));
    let head = head.to_lowercase();
    assert!(head.contains("authorization: bearer signal-token-of-a-test"));
    assert!(head.contains("content-type: application/json"));
    serde_json::from_str(body).unwrap()
}

fn gauges(last_run: f64) -> Value {
    value!({STALLED: 2, LAST_RUN: last_run, OUTCOME: 1})
}

fn waiting(gauges: &Value) -> (Folder, PathBuf) {
    let folder = Folder::new();
    let file = folder.file("backup-signal.json");
    fs::write(&file, gauges.to_string()).unwrap();
    (folder, file)
}

fn send_backup(replies: Vec<Reply>, file: &Path) -> (Result<bool, &'static str>, Server) {
    let server = Server::new(replies);
    let result = with(&server, |signals| signals.send_backup(file, now()));
    (result, server)
}

#[test]
fn the_run_signal_has_the_gauges_of_the_contract() {
    let success = (
        "blog_receiver_last_success_timestamp_seconds",
        1_798_700_000.25,
    );
    let outcome = |number| ("blog_receiver_last_outcome", number);
    for (end, expected) in [
        (Outcome::Done, vec![success, outcome(1.0)]),
        (Outcome::DoneWithCodes, vec![success, outcome(0.0)]),
        (Outcome::Failed, vec![outcome(-1.0)]),
    ] {
        let server = Server::new(vec![json(200, "{}")]);
        assert_eq!(
            with(&server, |signals| signals.send_run(end, now())),
            Ok(())
        );
        assert_eq!(sent(&server), body(&expected), "{end:?}");
    }
}

#[test]
fn a_signal_is_sent_once_and_its_failure_has_a_code() {
    for (status, result) in [
        (200, Ok(())),
        (202, Ok(())),
        (204, Ok(())),
        (301, Err("UNEXPECTED_STATUS")),
        (401, Err("AUTH")),
        (403, Err("AUTH")),
        (404, Err("UNEXPECTED_STATUS")),
        (503, Err("UNEXPECTED_STATUS")),
    ] {
        let reply = || with_header(status, "Location: /x", b"");
        let server = Server::new(vec![reply(), reply()]);
        let found = with(&server, |signals| signals.send_run(Outcome::Done, now()));
        assert_eq!((found, server.connections()), (result, 1), "{status}");
    }
    let server = Server::new(vec![Reply::Bytes(vec![]), json(200, "")]);
    let found = with(&server, |signals| signals.send_run(Outcome::Done, now()));
    assert_eq!((found, server.connections()), (Err("OFFLINE"), 1));
}

#[test]
fn the_backup_signal_is_deleted_once_it_arrived() {
    let (_folder, file) = waiting(&gauges(1_798_600_000.5));
    let (result, server) = send_backup(vec![json(200, "{}")], &file);
    assert_eq!(result, Ok(true));
    let expected = [(STALLED, 2.0), (LAST_RUN, 1_798_600_000.5), (OUTCOME, 1.0)];
    assert_eq!(sent(&server), body(&expected));
    assert!(!file.exists());
    let (result, server) = send_backup(vec![json(200, "{}")], &file);
    assert_eq!((result, server.connections()), (Ok(false), 0));
}

#[test]
fn a_backup_signal_that_did_not_arrive_waits() {
    let (_folder, file) = waiting(&gauges(1.0));
    let before = fs::read(&file).unwrap();
    for (reply, code) in [
        (json(500, "{}"), "UNEXPECTED_STATUS"),
        (json(401, "{}"), "AUTH"),
        (Reply::Bytes(vec![]), "OFFLINE"),
    ] {
        let (result, server) = send_backup(vec![reply], &file);
        assert_eq!((result, server.connections()), (Err(code), 1));
        assert_eq!(fs::read(&file).unwrap(), before);
    }
}

#[test]
fn a_backup_file_of_another_form_stays_and_is_not_sent() {
    let without = |key: &str| {
        let mut gauges = gauges(1.0);
        gauges.as_object_mut().unwrap().remove(key);
        gauges.to_string()
    };
    let texts = [
        String::new(),
        "{".into(),
        "null".into(),
        "[]".into(),
        without(STALLED),
        without(LAST_RUN),
        without(OUTCOME),
        gauges(1.0).to_string().replace(":2", ":\"2\""),
    ];
    for text in texts {
        let (_folder, file) = waiting(&Value::Null);
        fs::write(&file, &text).unwrap();
        let (result, server) = send_backup(vec![json(200, "{}")], &file);
        assert_eq!((result, server.connections()), (Ok(false), 0), "{text}");
        assert_eq!(fs::read_to_string(&file).unwrap(), text);
    }
}

#[test]
fn a_backup_that_ends_during_the_request_is_not_lost() {
    for (next, stays) in [
        (gauges(9.0).to_string(), true),
        (gauges(5.0).to_string(), false),
        (gauges(4.0).to_string(), false),
        ("{".to_owned(), true),
    ] {
        let (_folder, file) = waiting(&gauges(5.0));
        let answer = b"HTTP/1.1 200 X\r\nContent-Length: 0\r\n\r\n".to_vec();
        let allowed = Arc::new(AtomicBool::new(false));
        let server = Server::new(vec![Reply::Held(allowed.clone(), answer)]);
        thread::scope(|scope| {
            let sending = scope.spawn(|| with(&server, |s| s.send_backup(&file, now())));
            while server.requests().is_empty() && !sending.is_finished() {
                thread::sleep(Duration::from_millis(5));
            }
            let part = file.with_extension("part");
            fs::write(&part, &next).unwrap();
            fs::rename(&part, &file).unwrap();
            allowed.store(true, Ordering::SeqCst);
            assert_eq!(sending.join().unwrap(), Ok(true));
        });
        assert_eq!(file.exists(), stays, "{next}");
        if stays {
            assert_eq!(fs::read_to_string(&file).unwrap(), next);
        }
    }
}
