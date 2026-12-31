//! What leaves this PC for the wiki, what a person is asked first, and which token goes where.

mod common;
#[path = "../../modules/vault-receiver/tests/common/server.rs"]
mod server;
#[path = "common/wiki.rs"]
mod synthetic;

use common::Folder;
use hy_home_receiver::domain::receiver::Receiver;
use hy_home_receiver::domain::screen::{NewServer, question, save, screen};
use hy_home_receiver::domain::settings::{Bundle, Settings, SettingsStore, Tokens};
use hy_home_receiver::domain::wiki::Reader;
use serde_json::{Value, json};
use server::{Reply, Server};
use std::fs;
use std::path::PathBuf;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;
use std::time::{Duration, Instant};
use synthetic::{SEND_TOKEN, TOKEN};
use vault_receiver::run::Summary;

const PDF: &str = "%PDF-1.7\n합성 자료\n";
const PROJECT: &str = "synthetic";

struct App {
    receiver: Arc<Receiver>,
    reader: Reader,
    folder: Folder,
}

fn app(server: &Server, read: Option<&'static str>, send: Option<&'static str>) -> App {
    let folder = Folder::new();
    fs::write(folder.0.join("ca.pem"), &server.ca).unwrap();
    fs::write(folder.0.join("보고서.pdf"), PDF).unwrap();
    let tokens = move || Tokens {
        read: Ok(Some("synthetic-read-token".into())),
        ack: Ok(Some("synthetic-ack-token".into())),
        signal: Ok(None),
        wiki: Ok(read.map(Into::into)),
        wiki_send: Ok(send.map(Into::into)),
    };
    let store = SettingsStore::new(folder.0.join("app"));
    let receiver = Arc::new(Receiver::new(store, tokens, |_| Summary::default()));
    let settings = Settings {
        wiki: true,
        wiki_address: server.address.clone(),
        wiki_ca_file: folder.text("ca.pem"),
        ..Settings::default()
    };
    save(&receiver, &settings, false, |_| true).unwrap();
    let reader = Reader::new(receiver.clone());
    App {
        receiver,
        reader,
        folder,
    }
}

impl App {
    fn file(&self, name: &str, accepts: impl FnOnce(&str) -> bool) -> Result<bool, &'static str> {
        let path = self.folder.0.join(name);
        let sent = self.reader.send_file(PROJECT, || Ok(Some(path)), accepts)?;
        Ok(sent.already)
    }
}

fn wiki() -> Server {
    Server::answering(|request| synthetic::answer(request).unwrap())
}

fn unasked(text: &str) -> bool {
    panic!("asked: {text}")
}

fn unpicked() -> Result<Option<PathBuf>, &'static str> {
    panic!("the person was asked for a file")
}

/// The requests that carry material.
fn sent(server: &Server) -> Vec<String> {
    let mut requests = server.requests();
    requests.retain(|request| request.starts_with("POST /v1/library"));
    requests
}

#[test]
fn a_file_goes_after_a_yes_as_it_was_shown() {
    let server = wiki();
    let app = app(&server, None, Some(SEND_TOKEN));
    let yes = |text: &str| {
        for part in ["보고서.pdf", "1KB", "synthetic", "옛 판"] {
            assert!(text.contains(part), "{part} is not in {text}");
        }
        assert!(sent(&server).is_empty());
        // What the person saw goes, even when the file changes meanwhile.
        fs::write(app.folder.0.join("보고서.pdf"), "%PDF-other").unwrap();
        true
    };
    assert_eq!(app.file("보고서.pdf", yes), Ok(false));
    let sent = sent(&server);
    assert_eq!(sent.len(), 1);
    assert!(sent[0].ends_with(&format!("\r\n\r\n{PDF}")));
}

#[test]
fn an_address_goes_after_a_yes_as_it_was_shown() {
    let server = wiki();
    let app = app(&server, None, Some(SEND_TOKEN));
    let send = |address: &str, accepts: &dyn Fn(&str) -> bool| {
        let sent = app.reader.send_link(PROJECT, address, accepts);
        sent.map(|sent| sent.already)
    };
    let plain = |text: &str| {
        for part in [
            "\nhttps://example.com\n",
            "주소:\nhttps://example.com/a",
            "synthetic",
            "위키가 이 주소를 열어",
            "바뀔 수 있습니다",
        ] {
            assert!(text.contains(part), "{part} is not in {text}");
        }
        assert!(!text.contains("비밀") && !text.contains("part"));
        true
    };
    assert_eq!(send("https://EXAMPLE.com/a#part", &plain), Ok(false));
    let secret = |text: &str| text.contains("비밀") && text.contains("https://example.com/a?key=v");
    assert_eq!(send("https://example.com/a?key=v#part", &secret), Ok(false));
    let bodies: Vec<Value> = sent(&server)
        .iter()
        .map(|request| serde_json::from_str(request.split_once("\r\n\r\n").unwrap().1).unwrap())
        .collect();
    let sent = |url: &str| json!({"url": url, "project": PROJECT});
    assert_eq!(
        bodies,
        [
            sent("https://example.com/a"),
            sent("https://example.com/a?key=v")
        ]
    );
}

#[test]
fn nothing_goes_without_a_yes() {
    let server = wiki();
    let app = app(&server, None, Some(SEND_TOKEN));
    assert_eq!(app.file("보고서.pdf", |_| false), Err("CANCELLED"));
    let link = app
        .reader
        .send_link(PROJECT, "https://example.com", |_| false);
    assert_eq!(link.map(drop), Err("CANCELLED"));
    let none = app.reader.send_file(PROJECT, || Ok(None), unasked);
    assert_eq!(none.map(drop), Err("CANCELLED"));
    assert!(sent(&server).is_empty());
}

#[test]
fn a_faulty_file_or_address_is_refused_before_the_question() {
    let server = wiki();
    let app = app(&server, None, Some(SEND_TOKEN));
    fs::write(app.folder.0.join("a.zip"), "PK").unwrap();
    let large = fs::File::create(app.folder.0.join("large.pdf")).unwrap();
    large.set_len(20_000_001).unwrap();
    fs::create_dir(app.folder.0.join("folder.pdf")).unwrap();
    assert_eq!(app.file("a.zip", unasked), Err("FILE_NOT_A_PDF"));
    assert_eq!(app.file("large.pdf", unasked), Err("FILE_TOO_LARGE"));
    assert_eq!(app.file("folder.pdf", unasked), Err("FILE_UNREADABLE"));
    assert_eq!(app.file("missing.pdf", unasked), Err("FILE_UNREADABLE"));
    // Opening a network path would sign in to the computer that it names.
    let network = || Ok(Some(PathBuf::from(r"\\a.invalid\share\a.pdf")));
    let refused = app.reader.send_file(PROJECT, network, unasked);
    assert_eq!(refused.map(drop), Err("CONFIG_PATH"));
    for address in [
        "http://example.com",
        "https://user@example.com",
        "file:///C:/a.pdf",
        "a",
        &format!("https://example.com/{}", "a".repeat(2048)),
    ] {
        let refused = app.reader.send_link(PROJECT, address, unasked);
        assert_eq!(refused.map(drop), Err("LINK_REFUSED"), "{address}");
    }
    assert!(sent(&server).is_empty());
}

/// A link could lead to a network, or to another file than the one that the person saw.
#[test]
fn a_file_behind_a_link_is_refused() {
    let server = wiki();
    let app = app(&server, None, Some(SEND_TOKEN));
    let (real, link) = (app.folder.0.join("real"), app.folder.0.join("link"));
    fs::create_dir(&real).unwrap();
    fs::write(real.join("a.pdf"), PDF).unwrap();
    let made = std::process::Command::new("cmd")
        .args(["/C", "mklink", "/J"])
        .args([&link, &real])
        .output()
        .unwrap();
    assert!(made.status.success());
    assert_eq!(app.file("link/a.pdf", unasked), Err("CONFIG_PATH"));
    fs::remove_dir(&link).unwrap();
}

#[test]
fn a_project_without_the_right_is_refused_before_a_file_is_picked() {
    let server = wiki();
    let app = app(&server, None, Some(SEND_TOKEN));
    assert_eq!(app.reader.takers().unwrap(), [PROJECT]);
    for project in ["closed", "other", ""] {
        let file = app.reader.send_file(project, unpicked, unasked);
        assert_eq!(file.map(drop), Err("DENIED"));
        let link = app
            .reader
            .send_link(project, "https://example.com", unasked);
        assert_eq!(link.map(drop), Err("DENIED"));
    }
    assert!(sent(&server).is_empty());
}

/// A dialog that is taller than the screen loses its end, and a run of spaces can move a text to
/// where another one is expected.
#[test]
fn the_project_stands_before_what_can_be_long() {
    let server = Server::answering(|request| {
        if request.starts_with("GET /v1/auth/me") {
            let long = "a".repeat(201);
            let rights = json!({PROJECT: ["document:add"], long: ["document:add"]});
            return synthetic::good(&json!({ "projects": rights }));
        }
        synthetic::answer(request).unwrap()
    });
    let app = app(&server, None, Some(SEND_TOKEN));
    assert_eq!(app.reader.takers().unwrap(), [PROJECT]);
    let name = "a   프로젝트 other.pdf";
    fs::write(app.folder.0.join(name), PDF).unwrap();
    let file = |text: &str| {
        let project = text.find("\nsynthetic\n").unwrap();
        assert!(project < text.find("a [U+0020][U+0020]프로젝트 other.pdf").unwrap());
        assert!(text.find("1KB").unwrap() < text.find("프로젝트 other").unwrap());
        false
    };
    assert_eq!(app.file(name, file), Err("CANCELLED"));
    let address = format!("https://example.com/?{}", "W".repeat(2000));
    let link = |text: &str| {
        assert!(text.find("\nsynthetic\n").unwrap() < text.find("?WW").unwrap());
        assert!(text.find("비밀 열쇠").unwrap() < text.find("?WW").unwrap());
        assert!(text.find("취소를 누르세요").unwrap() < text.find("?WW").unwrap());
        false
    };
    let sent = app.reader.send_link(PROJECT, &address, link);
    assert_eq!(sent.map(drop), Err("CANCELLED"));
}

/// What was deleted while the question was open is not used after the yes.
#[test]
fn a_token_deleted_during_the_question_sends_nothing() {
    let server = wiki();
    let there = Arc::new(AtomicBool::new(true));
    let mut app = app(&server, None, Some(SEND_TOKEN));
    let (store, now) = (SettingsStore::new(app.folder.0.join("app")), there.clone());
    let tokens = move || Tokens {
        read: Ok(Some("synthetic-read-token".into())),
        ack: Ok(Some("synthetic-ack-token".into())),
        signal: Ok(None),
        wiki: Ok(None),
        wiki_send: Ok(now.load(Ordering::SeqCst).then(|| SEND_TOKEN.into())),
    };
    let receiver = Receiver::new(store, tokens, |_| Summary::default());
    app.reader = Reader::new(Arc::new(receiver));
    let yes = |_: &str| {
        there.store(false, Ordering::SeqCst);
        true
    };
    assert_eq!(app.file("보고서.pdf", yes), Err("WIKI_SETTINGS"));
    there.store(true, Ordering::SeqCst);
    let link = app.reader.send_link(PROJECT, "https://example.com", yes);
    assert_eq!(link.map(drop), Err("WIKI_SETTINGS"));
    assert!(sent(&server).is_empty());
}

/// The synthetic wiki refuses a token at the wrong place.
#[test]
fn each_token_goes_to_its_own_requests_and_works_alone() {
    let server = wiki();
    let sending = app(&server, None, Some(SEND_TOKEN));
    assert_eq!(sending.file("보고서.pdf", |_| true), Ok(false));
    assert_eq!(sending.reader.library(PROJECT).unwrap().items.len(), 3);
    assert_eq!(
        sending.reader.projects().map(drop),
        Err("WIKI_SETTINGS"),
        "the token for sending reads nothing"
    );
    let both = app(&server, Some(TOKEN), Some(SEND_TOKEN));
    assert_eq!(both.reader.projects().unwrap(), [PROJECT]);
    assert_eq!(both.reader.library(PROJECT).map(drop), Ok(()));

    let before = server.connections();
    let reading = app(&server, Some(TOKEN), None);
    assert_eq!(reading.reader.takers().map(drop), Err("WIKI_SETTINGS"));
    assert_eq!(
        reading.reader.library(PROJECT).map(drop),
        Err("WIKI_SETTINGS")
    );
    let file = reading.reader.send_file(PROJECT, unpicked, unasked);
    assert_eq!(file.map(drop), Err("WIKI_SETTINGS"));
    assert_eq!(server.connections(), before);
    assert_eq!(reading.reader.projects().map(drop), Ok(()));
}

#[test]
fn a_wiki_that_is_off_gets_nothing() {
    let server = wiki();
    let app = app(&server, None, Some(SEND_TOKEN));
    let mut settings = app.receiver.settings().load().unwrap().unwrap();
    settings.wiki = false;
    save(&app.receiver, &settings, false, |_| true).unwrap();
    let file = app.reader.send_file(PROJECT, unpicked, unasked);
    assert_eq!(file.map(drop), Err("WIKI_OFF"));
    let link = app
        .reader
        .send_link(PROJECT, "https://example.com", unasked);
    assert_eq!(link.map(drop), Err("WIKI_OFF"));
    assert_eq!(app.reader.library(PROJECT).map(drop), Err("WIKI_OFF"));
    assert_eq!(app.reader.takers().map(drop), Err("WIKI_OFF"));
    assert_eq!(server.connections(), 0);
}

/// A missing token for sending is no fault: the person may only want to read.
#[test]
fn the_screen_tells_of_the_token_for_sending() {
    let server = wiki();
    let state = |send| {
        let app = app(&server, Some(TOKEN), send);
        let state = serde_json::to_value(screen(&app.receiver)).unwrap();
        (
            state["tokens"]["wiki_send"].clone(),
            state["wiki_problems"].clone(),
        )
    };
    assert_eq!(state(None), (json!("missing"), json!([])));
    assert_eq!(state(Some(SEND_TOKEN)), (json!("set"), json!([])));
    let faulty = json!([{"setting": "wiki_send_token", "code": "CONFIG_TOKEN"}]);
    assert_eq!(state(Some("short")), (json!("set"), faulty));
    let new = NewServer {
        setting: "wiki_address",
        server: "https://a.invalid".into(),
    };
    assert!(question(&[new]).contains("위키 읽기, 보내기 토큰"));
}

/// One question and one sending at a time, and everything else goes on.
#[test]
fn a_slow_sending_holds_up_nothing_else() {
    let allowed = Arc::new(AtomicBool::new(false));
    let hold = allowed.clone();
    let server = Server::answering(move |request| {
        let answer = synthetic::answer(request).unwrap();
        match answer {
            Reply::Bytes(bytes) if request.starts_with("POST /v1/library/files") => {
                Reply::Held(hold.clone(), bytes)
            }
            other => other,
        }
    });
    let app = app(&server, Some(TOKEN), Some(SEND_TOKEN));
    let mut settings = app.receiver.settings().load().unwrap().unwrap();
    fs::create_dir_all(app.folder.0.join("vault/30_PARA/33_Resources/R-Synthetic")).unwrap();
    settings.receiver = true;
    settings.queue = true;
    settings.gateway = "https://127.0.0.1:9".into();
    settings.vault = app.folder.text("vault");
    settings.staging = app.folder.text("staging");
    settings.state = app.folder.text("state");
    settings.bundles = vec![Bundle {
        folder: "R-Synthetic".into(),
        research_id: "synthetic".into(),
        title: "합성 묶음".into(),
    }];
    save(&app.receiver, &settings, false, |_| true).unwrap();
    let link = |accepts: fn(&str) -> bool| {
        let sent = app
            .reader
            .send_link(PROJECT, "https://example.com", accepts);
        sent.map(drop)
    };
    thread::scope(|scope| {
        let first = scope.spawn(|| {
            app.file("보고서.pdf", |_| {
                let other = app
                    .reader
                    .open_link("https://example.com", unasked, unasked);
                assert_eq!(other, Err("ASKING"));
                true
            })
        });
        let start = Instant::now();
        while sent(&server).is_empty() {
            assert!(start.elapsed() < Duration::from_secs(20));
            thread::sleep(Duration::from_millis(5));
        }
        assert_eq!(link(unasked), Err("SENDING"));
        assert_eq!(app.reader.library(PROJECT).map(drop), Ok(()));
        assert_eq!(app.reader.projects().map(drop), Ok(()));
        assert!(screen(&app.receiver).last.is_none());
        app.receiver.step(Instant::now());
        assert!(screen(&app.receiver).last.is_some());
        assert!(!first.is_finished());
        allowed.store(true, Ordering::SeqCst);
        assert_eq!(first.join().unwrap(), Ok(false));
    });
    assert_eq!(link(|_| true), Ok(()));
}

#[test]
fn nothing_marked_is_kept_or_said() {
    let server = Server::answering(|request| {
        if request.starts_with("POST") {
            return synthetic::refused(500, "marked-code");
        }
        synthetic::answer(request).unwrap()
    });
    let app = app(&server, None, Some(SEND_TOKEN));
    let name = "marked-synthetic.pdf";
    fs::write(app.folder.0.join(name), PDF).unwrap();
    assert_eq!(app.file(name, |_| true), Err("SENT_UNKNOWN"));
    let address = "https://example.com/marked";
    let link = app.reader.send_link(PROJECT, address, |_| true);
    assert_eq!(link.map(drop), Err("SENT_UNKNOWN"));
    let state = serde_json::to_string(&screen(&app.receiver)).unwrap();
    assert!(!state.contains("marked") && !state.contains(SEND_TOKEN));
    assert_eq!(fs::read_dir(app.folder.0.join("app")).unwrap().count(), 1);
    let kept = fs::read_to_string(app.folder.0.join("app/settings.json")).unwrap();
    assert!(!kept.contains("marked") && !kept.contains(SEND_TOKEN));
}
