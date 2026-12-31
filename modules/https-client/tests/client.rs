//! One request over HTTPS, against a server on this PC.

#[path = "../../vault-receiver/tests/common/server.rs"]
mod server;

use https_client::Client;
use server::{Server, with_header};
use std::time::Duration;

#[test]
fn an_answer_brings_its_headers() {
    let server = Server::new(vec![with_header(404, "X-Contract: 1.0", b"no JSON")]);
    let client = Client::new(Some(server.ca.as_bytes()), Duration::from_secs(20)).unwrap();
    let url = format!("{}/v1", server.address);
    let answer = client.send(&url, "token-of-a-test", None, 100).unwrap();
    assert_eq!((answer.status, answer.body), (404, None));
    assert_eq!(answer.headers["x-contract"], "1.0");
}
