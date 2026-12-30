//! The queue of the Gateway over HTTPS.
//!
//! Every failure is a stable code. No code and no other result holds an address or a token.

use serde_json::{Value, json};
use std::sync::Arc;
use std::thread::sleep;
use std::time::Duration;
use ureq::http::{Request, header};
use ureq::tls::{PemItem, RootCerts, TlsConfig, parse_pem};
use ureq::{Agent, Error};

const REPORTS: &str = "/v1/drive-exports";
const MOST_ITEMS: usize = 20;
const LIST_LIMIT: u64 = 24 * 1024 * 1024;
pub(crate) const LIMIT: u64 = 64 * 1024;
/// The waits before the second and the third try of a queue request.
pub const RETRY_DELAYS: [Duration; 2] = [Duration::from_secs(30), Duration::from_secs(120)];

/// Speaks HTTPS and nothing else. No environment variable has a say.
pub struct Client(Agent);

pub(crate) struct Answer {
    pub status: u16,
    /// `None` when the body is no JSON.
    pub body: Option<Value>,
}

impl Client {
    /// Trusts only the authorities of the PEM text `ca`, or without one the list of Mozilla that is
    /// part of the app. `timeout` is for a whole request.
    pub fn new(ca: Option<&[u8]>, timeout: Duration) -> Result<Self, &'static str> {
        let roots = match ca {
            None => RootCerts::WebPki,
            Some(text) => {
                let items = parse_pem(text).collect::<Result<Vec<_>, _>>();
                let certificates = items.or(Err("CONFIG_INVALID"))?.into_iter().map(|item| {
                    let PemItem::Certificate(certificate) = item else {
                        return Err("CONFIG_INVALID");
                    };
                    // An authority that cannot be read would be left out without a word.
                    rustls::RootCertStore::empty()
                        .add(certificate.der().to_vec().into())
                        .or(Err("CONFIG_INVALID"))?;
                    Ok(certificate)
                });
                let certificates = certificates.collect::<Result<Vec<_>, _>>()?;
                // The reader skips a part that it does not know, and an authority with it.
                const BEGIN: &[u8] = b"-----BEGIN ";
                let parts = text.windows(BEGIN.len()).filter(|part| *part == BEGIN);
                if certificates.is_empty() || certificates.len() != parts.count() {
                    return Err("CONFIG_INVALID");
                }
                RootCerts::from(certificates)
            }
        };
        // Approved in the Spec. The other provider brings a large C library for post-quantum keys.
        #[expect(deprecated)]
        let provider = Arc::new(rustls::crypto::ring::default_provider());
        let tls = TlsConfig::builder()
            .root_certs(roots)
            .unversioned_rustls_crypto_provider(provider)
            .build();
        let config = Agent::config_builder()
            .tls_config(tls)
            .https_only(true)
            // Else the environment names one, and it would see the token.
            .proxy(None)
            .max_redirects(0)
            .max_redirects_will_error(false)
            .http_status_as_error(false)
            .max_idle_connections(0)
            .timeout_global(Some(timeout))
            .build();
        Ok(Self(config.into()))
    }

    /// One request: a POST with this body, or a GET without one.
    pub(crate) fn send(
        &self,
        url: &str,
        token: &str,
        body: Option<&Value>,
        limit: u64,
    ) -> Result<Answer, &'static str> {
        let request = Request::builder()
            .uri(url)
            .header(header::AUTHORIZATION, format!("Bearer {token}"))
            .header(header::ACCEPT, "application/json");
        let answer = match body {
            None => self
                .0
                .run(request.method("GET").body(()).or(Err("CONFIG_INVALID"))?),
            Some(body) => self.0.run(
                request
                    .method("POST")
                    .header(header::CONTENT_TYPE, "application/json")
                    .body(body.to_string())
                    .or(Err("CONFIG_INVALID"))?,
            ),
        };
        let mut answer = answer.map_err(code_of)?;
        let status = answer.status().as_u16();
        let body = answer.body_mut().with_config().limit(limit).read_to_vec();
        let body = serde_json::from_slice(&body.map_err(code_of)?).ok();
        Ok(Answer { status, body })
    }
}

fn code_of(error: Error) -> &'static str {
    match error {
        Error::Timeout(_) => "TIMEOUT",
        Error::BodyExceedsLimit(_) => "TOO_LARGE",
        Error::Tls(_) | Error::Rustls(_) => "TLS",
        // The handshake reports a refused certificate like this. A connection that only breaks says
        // nothing about the certificate.
        Error::Io(error) if error.get_ref().is_some_and(|e| e.is::<rustls::Error>()) => "TLS",
        Error::Http(_) | Error::Protocol(_) | Error::LargeResponseHeader(..) => "INVALID_RESPONSE",
        Error::RequireHttpsOnly(_) | Error::BadUri(_) => "CONFIG_URL",
        _ => "OFFLINE",
    }
}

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
