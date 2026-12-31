//! HTTPS requests with a token, and the checks of what they need.
//!
//! Every failure is a stable code, which holds no address and no token. The headers and the body of
//! an answer are untrusted data of the server: never log them or show them whole.

pub mod check;

use serde_json::Value;
use std::sync::Arc;
use std::time::Duration;
use ureq::http::{HeaderMap, Request, header};
use ureq::tls::{PemItem, RootCerts, TlsConfig, parse_pem};
use ureq::{Agent, Error};

/// Speaks HTTPS and nothing else. No environment variable has a say.
pub struct Client(Agent);

pub struct Answer {
    pub status: u16,
    pub headers: HeaderMap,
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
    pub fn send(
        &self,
        url: &str,
        token: &str,
        body: Option<&Value>,
        limit: u64,
    ) -> Result<Answer, &'static str> {
        let body = body.map(Value::to_string);
        let body = body.as_ref().map(|b| ("application/json", b.as_bytes()));
        self.run(url, token, body, limit)
    }

    /// One POST with these bytes, which are of this media type.
    pub fn post(
        &self,
        url: &str,
        token: &str,
        body: (&str, &[u8]),
        limit: u64,
    ) -> Result<Answer, &'static str> {
        self.run(url, token, Some(body), limit)
    }

    fn run(
        &self,
        url: &str,
        token: &str,
        body: Option<(&str, &[u8])>,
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
            Some((kind, body)) => self.0.run(
                request
                    .method("POST")
                    .header(header::CONTENT_TYPE, kind)
                    .body(body)
                    .or(Err("CONFIG_INVALID"))?,
            ),
        };
        let mut answer = answer.map_err(code_of)?;
        let status = answer.status().as_u16();
        let headers = std::mem::take(answer.headers_mut());
        let body = answer.body_mut().with_config().limit(limit).read_to_vec();
        let body = serde_json::from_slice(&body.map_err(code_of)?).ok();
        Ok(Answer {
            status,
            headers,
            body,
        })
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
