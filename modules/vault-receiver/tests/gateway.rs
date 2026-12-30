//! The queue over HTTPS, against a server on this PC.

#[path = "common/server.rs"]
mod server;

use rcgen::CertificateParams;
use serde_json::json as value;
use server::{Reply, Server, json, with_header};
use std::io::{Read, Write};
use std::net::TcpListener;
use std::thread;
use std::time::{Duration, Instant};
use vault_receiver::gateway::{Client, Gateway, RETRY_DELAYS};

const ID: &str = "0a1b2c3d-0000-4000-8000-000000000001";
const SOON: [Duration; 2] = [Duration::from_millis(40), Duration::from_millis(80)];
const LIMIT: Duration = Duration::from_secs(20);

fn at<'a>(server: &'a Server, client: &'a Client) -> Gateway<'a> {
    Gateway {
        client,
        address: &server.address,
        read_token: "read-token-of-a-test",
        ack_token: "ack-token-of-a-test",
        delays: SOON,
    }
}

fn client(server: &Server) -> Client {
    Client::new(Some(server.ca.as_bytes()), LIMIT).unwrap()
}

/// What a list request gives for these answers, and how many connections it took.
fn list(replies: Vec<Reply>) -> (Result<usize, &'static str>, usize) {
    let server = Server::new(replies);
    let result = at(&server, &client(&server)).list(0);
    (result.map(|page| page.items.len()), server.connections())
}

fn ack(replies: Vec<Reply>) -> (Result<(), &'static str>, usize) {
    let server = Server::new(replies);
    let result = at(&server, &client(&server)).ack(ID, "ab12");
    (result, server.connections())
}

fn done() -> Reply {
    json(
        200,
        &format!(r#"{{"id":"{ID}","state":"written","duplicate":false}}"#),
    )
}

fn empty() -> Reply {
    json(200, r#"{"items":[],"next_after":null}"#)
}

#[test]
fn the_requests_are_those_of_the_contract() {
    let pages = [
        r#"{"items":[{"a":1},2],"next_after":7}"#,
        r#"{"items":[],"next_after":null}"#,
    ];
    let server = Server::new(vec![
        json(200, pages[0]),
        json(200, pages[1]),
        done(),
        done(),
    ]);
    let client = client(&server);
    let gateway = at(&server, &client);
    let page = gateway.list(0).unwrap();
    assert_eq!(
        (page.items, page.next),
        (vec![value!({"a": 1}), value!(2)], Some(7))
    );
    assert_eq!(gateway.list(7).unwrap().next, None);
    gateway.ack(ID, "ab12").unwrap();
    let requests = server.requests();
    let lines = |request: &str| {
        let head = request.split("\r\n\r\n").next().unwrap().to_owned();
        let mut lines = head.lines().map(str::to_owned).collect::<Vec<_>>();
        let first = lines.remove(0);
        (first, lines.join("\n").to_lowercase())
    };
    let (first, headers) = lines(&requests[0]);
    assert_eq!(first, "GET /v1/drive-exports?limit=20&after=0 HTTP/1.1");
    assert!(headers.contains("authorization: bearer read-token-of-a-test"));
    assert!(headers.contains("accept: application/json"));
    assert!(!headers.contains("accept-encoding"));
    assert!(requests[1].starts_with("GET /v1/drive-exports?limit=20&after=7 "));
    let (first, headers) = lines(&requests[2]);
    assert_eq!(first, format!("POST /v1/drive-exports/{ID}/acks HTTP/1.1"));
    assert!(headers.contains("authorization: bearer ack-token-of-a-test"));
    assert!(headers.contains("content-type: application/json"));
    assert!(requests[2].ends_with("\r\n\r\n{\"sha256\":\"ab12\"}"));
}

#[test]
fn a_passing_failure_is_tried_three_times() {
    assert_eq!(RETRY_DELAYS.map(|delay| delay.as_secs()), [30, 120]);
    let error = || json(500, "{}");
    let start = Instant::now();
    assert_eq!(list(vec![error(), error(), empty()]), (Ok(0), 3));
    assert!(start.elapsed() >= SOON[0] + SOON[1]);
    assert_eq!(
        list(vec![error(), error(), error(), empty()]),
        (Err("SERVER"), 3)
    );
    assert_eq!(
        ack(vec![json(502, "x"), json(503, r#"{"error":"X"}"#), done()]),
        (Ok(()), 3)
    );
    // The connection ends before the answer, within its head, and within its body.
    let cut = |text: &str| Reply::Bytes(text.as_bytes().to_vec());
    let body = "HTTP/1.1 200 X\r\nContent-Length: 99\r\n\r\n{\"items\"";
    let broken = vec![cut(""), cut("HTTP/1.1 200"), cut(body), empty()];
    assert_eq!(list(broken), (Err("OFFLINE"), 3));
    let chunk = "HTTP/1.1 200 X\r\nTransfer-Encoding: chunked\r\n\r\n99\r\n{\"items\"";
    assert_eq!(list(vec![cut(chunk), empty()]), (Ok(0), 2));
}

#[test]
fn a_lasting_failure_is_not_tried_again() {
    for (reply, code) in [
        (json(401, "{}"), "AUTH"),
        (json(403, r#"{"error":"NOT_FOUND"}"#), "AUTH"),
        (json(503, r#"{"error":"RESTORE_HOLD"}"#), "RESTORE_HOLD"),
        (json(400, "{}"), "UNEXPECTED_STATUS"),
        (json(404, r#"{"error":"OTHER"}"#), "UNEXPECTED_STATUS"),
        (json(409, "not json"), "UNEXPECTED_STATUS"),
        (json(204, ""), "UNEXPECTED_STATUS"),
    ] {
        assert_eq!(list(vec![reply.clone(), empty()]), (Err(code), 1), "{code}");
        assert_eq!(ack(vec![reply, done()]), (Err(code), 1), "{code}");
    }
}

#[test]
fn the_status_decides() {
    let created = json(201, r#"{"items":[],"next_after":null}"#);
    assert_eq!(list(vec![created]), (Err("UNEXPECTED_STATUS"), 1));
    // An interim answer comes before the real one.
    let Reply::Bytes(last) = done() else { panic!() };
    let interim = [b"HTTP/1.1 103 X\r\n\r\n".to_vec(), last].concat();
    assert_eq!(ack(vec![Reply::Bytes(interim)]), (Ok(()), 1));
}

#[test]
fn only_an_acknowledgement_can_be_replaced() {
    for error in ["NOT_FOUND", "ACK_MISMATCH", "EXPORT_NOT_READY"] {
        for status in [404, 409] {
            let reply = json(status, &format!(r#"{{"error":"{error}"}}"#));
            assert_eq!(ack(vec![reply.clone(), done()]), (Err("GONE"), 1));
            assert_eq!(list(vec![reply, empty()]), (Err("UNEXPECTED_STATUS"), 1));
        }
        let reply = json(400, &format!(r#"{{"error":"{error}"}}"#));
        assert_eq!(ack(vec![reply]), (Err("UNEXPECTED_STATUS"), 1));
    }
}

#[test]
fn a_redirect_is_not_followed() {
    let other = Server::new(vec![empty(), done()]);
    for status in [301, 302, 303, 307, 308] {
        let reply = with_header(status, &format!("Location: {}/x", other.address), b"");
        assert_eq!(list(vec![reply.clone()]), (Err("UNEXPECTED_STATUS"), 1));
        assert_eq!(ack(vec![reply]), (Err("UNEXPECTED_STATUS"), 1));
    }
    assert_eq!(other.connections(), 0);
}

#[test]
fn an_answer_of_another_form_is_refused() {
    let many = format!(r#"{{"items":[{}0],"next_after":null}}"#, "0,".repeat(20));
    for body in [
        "",
        "null",
        "[]",
        "{}",
        r#"{"items":[]}"#,
        r#"{"next_after":null}"#,
        r#"{"items":{},"next_after":null}"#,
        r#"{"items":[],"next_after":0}"#,
        r#"{"items":[],"next_after":-1}"#,
        r#"{"items":[],"next_after":"1"}"#,
        r#"{"items":[],"next_after":1.5}"#,
        r#"{"items":[],"next_after":null} x"#,
        "\u{feff}{\"items\":[],\"next_after\":null}",
        &many,
    ] {
        assert_eq!(
            list(vec![json(200, body), empty()]),
            (Err("INVALID_RESPONSE"), 1),
            "{body}"
        );
    }
    let invalid = b"{\"items\":[\"\xff\"],\"next_after\":null}";
    let reply = with_header(200, "X: y", invalid);
    assert_eq!(list(vec![reply]), (Err("INVALID_RESPONSE"), 1));
    let garbage = Reply::Bytes(b"nonsense\r\n\r\n".to_vec());
    assert_eq!(list(vec![garbage]), (Err("INVALID_RESPONSE"), 1));
    for body in [
        "",
        "{}",
        r#"{"id":"0a1b2c3d-0000-4000-8000-000000000002","state":"written"}"#,
        &format!(r#"{{"id":"{ID}","state":"waiting"}}"#),
        &format!(r#"{{"id":"{ID}"}}"#),
    ] {
        assert_eq!(
            ack(vec![json(201, body), done()]),
            (Err("INVALID_RESPONSE"), 1),
            "{body}"
        );
    }
}

#[test]
fn an_answer_over_its_limit_is_refused() {
    let list_of = |size: usize| {
        let frame = r#"{"items":[""],"next_after":null}"#.len();
        json(
            200,
            &format!(
                r#"{{"items":["{}"],"next_after":null}}"#,
                "x".repeat(size - frame)
            ),
        )
    };
    let most = 24 * 1024 * 1024;
    assert_eq!(list(vec![list_of(most)]), (Ok(1), 1));
    assert_eq!(
        list(vec![list_of(most + 1), empty()]),
        (Err("TOO_LARGE"), 1)
    );
    // A length that the server does not say.
    let body = "x".repeat(70_000);
    let chunk = format!(
        "HTTP/1.1 200 X\r\nTransfer-Encoding: chunked\r\n\r\n{:x}\r\n{body}\r\n0\r\n\r\n",
        body.len()
    );
    assert_eq!(
        ack(vec![Reply::Bytes(chunk.into_bytes())]),
        (Err("TOO_LARGE"), 1)
    );
    let ack_of = |size: usize| {
        let start = format!(r#"{{"id":"{ID}","state":"written","x":""#);
        json(
            200,
            &format!("{start}{}\"}}", "x".repeat(size - start.len() - 2)),
        )
    };
    assert_eq!(ack(vec![ack_of(64 * 1024)]), (Ok(()), 1));
    assert_eq!(ack(vec![ack_of(64 * 1024 + 1)]), (Err("TOO_LARGE"), 1));
}

#[test]
fn the_time_limit_covers_the_whole_request() {
    let (head, body) = (
        "HTTP/1.1 200 X\r\nContent-Length: 40\r\n\r\n",
        "x".repeat(40),
    );
    let limit = Duration::from_millis(400);
    // Each byte comes soon after the last one, but the whole takes some seconds.
    for (first, slow) in [("", format!("{head}{body}")), (head, body)] {
        let slow = Reply::Slowly(first.into(), slow.into());
        let server = Server::new(vec![slow; 3]);
        let client = Client::new(Some(server.ca.as_bytes()), limit).unwrap();
        let start = Instant::now();
        assert_eq!(at(&server, &client).list(0).err(), Some("TIMEOUT"));
        assert!(start.elapsed() >= 3 * limit);
    }
}

#[test]
fn a_certificate_is_always_checked() {
    let refused = |server: &Server, client: &Client| {
        assert_eq!(at(server, client).list(0).err(), Some("TLS"));
        assert_eq!(server.connections(), 1);
        assert_eq!(server.requests().len(), 0);
    };
    // Of another authority, and of none that is known without a file.
    let (server, other) = (Server::new(vec![empty(), empty()]), Server::new(vec![]));
    refused(&server, &client(&other));
    let server = Server::new(vec![empty(), empty()]);
    refused(&server, &Client::new(None, LIMIT).unwrap());
    let name = CertificateParams::new(["example.com".to_owned()]).unwrap();
    let server = Server::with(name, vec![empty(), empty()]);
    refused(&server, &client(&server));
    let mut past = CertificateParams::new(["127.0.0.1".to_owned()]).unwrap();
    past.not_before = rcgen::date_time_ymd(2000, 1, 1);
    past.not_after = rcgen::date_time_ymd(2001, 1, 1);
    let server = Server::with(past, vec![empty(), empty()]);
    refused(&server, &client(&server));
}

#[test]
fn a_server_without_tls_gets_no_token() {
    let mut server = Server::new(vec![]);
    let client = client(&server);
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let address = listener.local_addr().unwrap();
    server.address = format!("https://{address}");
    let heard = thread::spawn(move || {
        let (mut socket, _) = listener.accept().unwrap();
        let mut some = [0; 4096];
        let count = socket.read(&mut some).unwrap();
        socket.write_all(b"HTTP/1.1 200 OK\r\n\r\n").unwrap();
        String::from_utf8_lossy(&some[..count]).into_owned()
    });
    assert_eq!(at(&server, &client).list(0).err(), Some("TLS"));
    assert!(!heard.join().unwrap().contains("token"));
    server.address = format!("http://{address}");
    assert_eq!(at(&server, &client).list(0).err(), Some("CONFIG_URL"));
}

#[test]
fn a_connection_that_breaks_before_the_answer() {
    let mut server = Server::new(vec![]);
    let client = client(&server);
    // Nothing listens on this port of an old service.
    server.address = "https://127.0.0.1:1".to_owned();
    assert_eq!(at(&server, &client).list(0).err(), Some("OFFLINE"));
    // The other side leaves during the handshake, which says nothing about its certificate.
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    server.address = format!("https://{}", listener.local_addr().unwrap());
    let tries = thread::spawn(move || {
        for _ in 0..3 {
            let (mut socket, _) = listener.accept().unwrap();
            let _ = socket.read(&mut [0; 4096]).unwrap();
        }
    });
    assert_eq!(at(&server, &client).list(0).err(), Some("OFFLINE"));
    tries.join().unwrap();
}

#[test]
fn a_file_without_a_whole_certificate_is_refused() {
    let server = Server::new(vec![]);
    let cut = &server.ca[..server.ca.len() / 2];
    let broken = "-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n";
    for text in ["", "x", cut, broken, &format!("{}{broken}", server.ca)] {
        let refused = Client::new(Some(text.as_bytes()), LIMIT).err();
        assert_eq!(refused, Some("CONFIG_INVALID"), "{text}");
    }
    // What a reader of such files leaves out without a word.
    let key = rcgen::KeyPair::generate().unwrap().serialize_pem();
    let other = server.ca.replace("CERTIFICATE", "TRUSTED CERTIFICATE");
    let sealed = key.replace("PRIVATE KEY", "ENCRYPTED PRIVATE KEY");
    let marked = format!("\u{feff}{}", server.ca);
    for text in [&key, &other, &sealed, &marked] {
        let text = format!("{text}{}", server.ca);
        let refused = Client::new(Some(text.as_bytes()), LIMIT).err();
        assert_eq!(refused, Some("CONFIG_INVALID"), "{text}");
    }
    let two = server.ca.repeat(2);
    assert!(Client::new(Some(two.as_bytes()), LIMIT).is_ok());
}
