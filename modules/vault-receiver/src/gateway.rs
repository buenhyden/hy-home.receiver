//! The queue of the Gateway over HTTPS.
//!
//! Every failure is a stable code. No code and no other result holds an address or a token.

use https_client::Answer;
pub use https_client::Client;
use serde_json::{Value, json};
use std::thread::sleep;
use std::time::Duration;

const REPORTS: &str = "/v1/drive-exports";
const MOST_ITEMS: usize = 20;
const LIST_LIMIT: u64 = 24 * 1024 * 1024;
pub(crate) const LIMIT: u64 = 64 * 1024;
/// The waits before the second and the third try of a queue request.
pub const RETRY_DELAYS: [Duration; 2] = [Duration::from_secs(30), Duration::from_secs(120)];

/// The code of an answer that is no success.
pub(crate) fn failure(answer: &Answer) -> &'static str {
    match answer.status {
        401 | 403 => "AUTH",
        // The operator restores the database, so its queue may be older than the notes.
        503 if error_of(answer) == Some("RESTORE_HOLD") => "RESTORE_HOLD",
        500.. => "SERVER",
        _ => "UNEXPECTED_STATUS",
    }
}

fn error_of(answer: &Answer) -> Option<&str> {
    answer.body.as_ref()?.get("error")?.as_str()
}

/// One page of what waits, oldest first. The items are not checked yet.
pub struct Page {
    pub items: Vec<Value>,
    /// Where the next page starts, or `None` on the last one.
    pub next: Option<u64>,
}

/// The queue at one address.
pub struct Gateway<'a> {
    pub client: &'a Client,
    /// `https://` and the host, without a `/` at the end.
    pub address: &'a str,
    pub read_token: &'a str,
    pub ack_token: &'a str,
    /// [`RETRY_DELAYS`], or less in a test.
    pub delays: [Duration; 2],
}

impl Gateway<'_> {
    pub fn list(&self, after: u64) -> Result<Page, &'static str> {
        let url = format!("{}{REPORTS}?limit={MOST_ITEMS}&after={after}", self.address);
        let body = self.retry(|| {
            let answer = self.client.send(&url, self.read_token, None, LIST_LIMIT)?;
            match answer.status {
                200 => Ok(answer.body),
                _ => Err(failure(&answer)),
            }
        })?;
        page(body, after).ok_or("INVALID_RESPONSE")
    }

    /// Tells the queue that the note is in place. `id` is that of a checked item. `GONE` means that a
    /// newer version replaced it, and nothing else ends with that code.
    pub fn ack(&self, id: &str, sha256: &str) -> Result<(), &'static str> {
        let url = format!("{}{REPORTS}/{id}/acks", self.address);
        let hash = json!({ "sha256": sha256 });
        // A repeated acknowledgement gets the same answer.
        let body = self.retry(|| {
            let answer = self.client.send(&url, self.ack_token, Some(&hash), LIMIT)?;
            match (answer.status, error_of(&answer)) {
                (200 | 201, _) => Ok(answer.body),
                // A 404 of the proxy has none of these.
                (404 | 409, Some("NOT_FOUND" | "ACK_MISMATCH" | "EXPORT_NOT_READY")) => Err("GONE"),
                _ => Err(failure(&answer)),
            }
        })?;
        let written = body.is_some_and(|body| body["id"] == id && body["state"] == "written");
        written.then_some(()).ok_or("INVALID_RESPONSE")
    }

    fn retry<T>(&self, send: impl Fn() -> Result<T, &'static str>) -> Result<T, &'static str> {
        for delay in self.delays {
            match send() {
                Err("OFFLINE" | "TIMEOUT" | "SERVER") => sleep(delay),
                result => return result,
            }
        }
        send()
    }
}

fn page(body: Option<Value>, after: u64) -> Option<Page> {
    let mut body = body?;
    // Missing is not the same as null.
    let next = match body.get("next_after")? {
        Value::Null => None,
        next => Some(next.as_u64().filter(|next| *next > after)?),
    };
    let Value::Array(items) = body.get_mut("items")?.take() else {
        return None;
    };
    (items.len() <= MOST_ITEMS).then_some(Page { items, next })
}
