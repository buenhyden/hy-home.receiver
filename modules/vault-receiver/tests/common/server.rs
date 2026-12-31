//! A server that speaks HTTPS on this PC and gives the answers it was told, one per connection.

// Not every test file needs all of it.
#![allow(dead_code)]

use rcgen::{CertificateParams, KeyPair};
use rustls::pki_types::PrivatePkcs8KeyDer;
use rustls::{ServerConfig, ServerConnection, Stream};
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Duration;

#[derive(Clone)]
pub enum Reply {
    /// These bytes, then the end of the connection.
    Bytes(Vec<u8>),
    /// The first bytes at once, then the others one by one, 50 ms apart.
    Slowly(Vec<u8>, Vec<u8>),
    /// These bytes once the test allows it.
    Held(Arc<AtomicBool>, Vec<u8>),
}

/// A whole answer with a JSON body.
pub fn json(status: u16, body: &str) -> Reply {
    with_header(status, "Content-Type: application/json", body.as_bytes())
}

pub fn with_header(status: u16, header: &str, body: &[u8]) -> Reply {
    let head = format!(
        "HTTP/1.1 {status} X\r\n{header}\r\nContent-Length: {}\r\n\r\n",
        body.len()
    );
    Reply::Bytes([head.as_bytes(), body].concat())
}

pub struct Server {
    pub address: String,
    /// The certificate, which is its own authority.
    pub ca: String,
    requests: Arc<Mutex<Vec<String>>>,
    connections: Arc<Mutex<usize>>,
}

impl Server {
    pub fn new(replies: Vec<Reply>) -> Self {
        Self::with(
            CertificateParams::new(["127.0.0.1".to_owned()]).unwrap(),
            replies,
        )
    }

    pub fn with(certificate: CertificateParams, replies: Vec<Reply>) -> Self {
        Self::start(
            certificate,
            replies.into_iter().map(|reply| move |_: &str| reply),
        )
    }

    /// Answers every request for as long as the program runs.
    pub fn answering(answer: impl Fn(&str) -> Reply + Clone + Send + 'static) -> Self {
        let certificate = CertificateParams::new(["127.0.0.1".to_owned()]).unwrap();
        Self::start(certificate, std::iter::repeat(answer))
    }

    /// Takes one answer for each connection.
    fn start<A: FnOnce(&str) -> Reply + Send + 'static>(
        certificate: CertificateParams,
        answers: impl Iterator<Item = A> + Send + 'static,
    ) -> Self {
        let key = KeyPair::generate().unwrap();
        let certificate = certificate.self_signed(&key).unwrap();
        let ca = certificate.pem();
        #[expect(deprecated)]
        let provider = Arc::new(rustls::crypto::ring::default_provider());
        let config = ServerConfig::builder_with_provider(provider)
            .with_safe_default_protocol_versions()
            .unwrap()
            .with_no_client_auth()
            .with_single_cert(
                vec![certificate.der().clone()],
                PrivatePkcs8KeyDer::from(key.serialize_der()).into(),
            )
            .unwrap();
        let config = Arc::new(config);
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let server = Self {
            address: format!("https://{}", listener.local_addr().unwrap()),
            ca,
            requests: Arc::default(),
            connections: Arc::default(),
        };
        let (requests, connections) = (server.requests.clone(), server.connections.clone());
        thread::spawn(move || {
            for reply in answers {
                let (mut socket, _) = listener.accept().unwrap();
                *connections.lock().unwrap() += 1;
                let mut tls = ServerConnection::new(config.clone()).unwrap();
                let requests = requests.clone();
                // An answer that is held back does not hold up the next one.
                thread::spawn(move || {
                    let mut stream = Stream::new(&mut tls, &mut socket);
                    if let Some(request) = request(&mut stream) {
                        let reply = reply(&request);
                        requests.lock().unwrap().push(request);
                        answer(&mut stream, &reply);
                    }
                    tls.send_close_notify();
                    let _ = tls.complete_io(&mut socket);
                });
            }
        });
        server
    }

    /// The requests with their bodies, in order.
    pub fn requests(&self) -> Vec<String> {
        self.requests.lock().unwrap().clone()
    }

    pub fn connections(&self) -> usize {
        *self.connections.lock().unwrap()
    }
}

/// One request, or `None` when the other side did not accept the certificate.
fn request(stream: &mut Stream<ServerConnection, TcpStream>) -> Option<String> {
    let mut text = Vec::new();
    loop {
        let mut some = [0; 4096];
        let count = stream.read(&mut some).ok().filter(|count| *count > 0)?;
        text.extend_from_slice(&some[..count]);
        let read = String::from_utf8(text.clone()).unwrap();
        let Some((head, body)) = read.split_once("\r\n\r\n") else {
            continue;
        };
        let length = head
            .lines()
            .filter_map(|line| line.split_once(": "))
            .find(|(name, _)| name.eq_ignore_ascii_case("content-length"))
            .map_or(0, |(_, length)| length.parse().unwrap());
        if body.len() >= length {
            return Some(read);
        }
    }
}

fn answer(stream: &mut Stream<ServerConnection, TcpStream>, reply: &Reply) {
    // The other side may stop to listen.
    match reply {
        Reply::Bytes(bytes) => drop(stream.write_all(bytes).and_then(|()| stream.flush())),
        Reply::Held(allowed, bytes) => {
            while !allowed.load(Ordering::SeqCst) {
                thread::sleep(Duration::from_millis(5));
            }
            drop(stream.write_all(bytes).and_then(|()| stream.flush()));
        }
        Reply::Slowly(first, bytes) => {
            if stream.write_all(first).is_err() {
                return;
            }
            for byte in bytes {
                if stream
                    .write_all(&[*byte])
                    .and_then(|()| stream.flush())
                    .is_err()
                {
                    return;
                }
                thread::sleep(Duration::from_millis(50));
            }
        }
    }
}
