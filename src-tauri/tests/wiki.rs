//! What the window gets of the wiki, what a person is asked first, and what the browser opens.

mod common;
#[path = "../../modules/vault-receiver/tests/common/server.rs"]
mod server;
#[path = "common/wiki.rs"]
mod synthetic;

use common::Folder;
use hy_home_receiver::domain::receiver::Receiver;
use hy_home_receiver::domain::screen::{NewServer, save, screen};
use hy_home_receiver::domain::settings::{Bundle, Settings, SettingsStore, Tokens};
use hy_home_receiver::domain::wiki::{Ask, Reader};
use serde_json::{Value, json};
use server::{Reply, Server};
use std::fs;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;
use std::time::{Duration, Instant};
use synthetic::{COMMIT, ID, TOKEN};
use vault_receiver::run::Summary;

/// The app without its window.
struct App {
    receiver: Arc<Receiver>,
    reader: Reader,
    folder: Folder,
}

fn app(server: Option<&Server>, token: Option<&'static str>) -> App {
    let folder = Folder::new();
    let tokens = move || Tokens {
        read: Ok(Some("synthetic-read-token".into())),
        ack: Ok(Some("synthetic-ack-token".into())),
        signal: Ok(None),
        wiki: Ok(token.map(Into::into)),
        wiki_send: Ok(None),
    };
    let store = SettingsStore::new(folder.0.join("app"));
    let receiver = Arc::new(Receiver::new(store, tokens, |_| Summary::default()));
    if let Some(server) = server {
        fs::write(folder.0.join("ca.pem"), &server.ca).unwrap();
        let settings = Settings {
            wiki: true,
            wiki_address: server.address.clone(),
            wiki_ca_file: folder.text("ca.pem"),
            wiki_project: "synthetic".into(),
            ..Settings::default()
        };
        save(&receiver, &settings, false, |_| true).unwrap();
    }
    let reader = Reader::new(receiver.clone());
    App {
        receiver,
        reader,
        folder,
    }
}

fn wiki() -> Server {
    Server::answering(|request| synthetic::answer(request).unwrap())
}

fn ask(text: &str, day: Option<&str>) -> Ask {
    let ask = json!({"text": text, "project": {"project": "synthetic"}, "day": day});
    serde_json::from_value(ask).unwrap()
}

fn unasked(text: &str) -> bool {
    panic!("asked: {text}")
}

fn unopened(address: &str) -> bool {
    panic!("opened: {address}")
}

fn code<T>(result: Result<T, &'static str>) -> &'static str {
    result.err().expect("a refusal")
}

fn problems(app: &App) -> Value {
    serde_json::to_value(screen(&app.receiver)).unwrap()["wiki_problems"].clone()
}

/// Every way to the wiki.
fn all(reader: &Reader) -> Vec<Result<(), &'static str>> {
    vec![
        reader.projects().map(drop),
        reader.search(&ask("a", None)).map(drop),
        reader.models().map(drop),
        reader.answer(&ask("a", None), "local", unasked).map(drop),
        reader.evidence(ID, 0).map(drop),
        reader.document(ID).map(drop),
        reader.beside(ID, "b.md").map(drop),
        reader.open_source(ID, (1, 1), |_| true),
    ]
}

#[test]
fn the_window_reads_the_wiki() {
    let server = wiki();
    let app = app(Some(&server), Some(TOKEN));
    assert_eq!(problems(&app), json!([]));
    for answer in all(&app.reader) {
        assert_eq!(answer, Ok(()));
    }
    assert_eq!(app.reader.projects().unwrap(), ["synthetic"]);
    assert_eq!(server.requests().len(), 9);
}

#[test]
fn a_wiki_that_is_off_gets_no_request() {
    let server = wiki();
    let new = app(None, Some(TOKEN));
    let off = app(Some(&server), Some(TOKEN));
    let mut settings = off.receiver.settings().load().unwrap().unwrap();
    settings.wiki = false;
    save(&off.receiver, &settings, false, |_| true).unwrap();
    for app in [&new, &off] {
        for answer in all(&app.reader) {
            assert_eq!(answer, Err("WIKI_OFF"));
        }
    }
    assert_eq!(server.connections(), 0);
}

#[test]
fn every_faulty_setting_has_its_reason_and_stops_the_wiki_only() {
    let empty = app(None, None);
    assert_eq!(
        problems(&empty),
        json!([
            {"setting": "wiki_address", "code": "CONFIG_URL"},
            {"setting": "wiki_token", "code": "TOKEN_MISSING"},
        ])
    );
    let server = wiki();
    let app = app(Some(&server), Some("short"));
    let mut settings = app.receiver.settings().load().unwrap().unwrap();
    settings.wiki_address = "http://a.invalid".into();
    settings.wiki_ca_file = r"\\a.invalid\share\ca.pem".into();
    settings.wiki_project = "a\nb".into();
    save(&app.receiver, &settings, false, |_| true).unwrap();
    assert_eq!(
        problems(&app),
        json!([
            {"setting": "wiki_address", "code": "CONFIG_URL"},
            {"setting": "wiki_ca_file", "code": "CONFIG_PATH"},
            {"setting": "wiki_token", "code": "CONFIG_TOKEN"},
            {"setting": "wiki_project", "code": "CONFIG_PROJECT"},
        ])
    );
    for answer in all(&app.reader) {
        assert_eq!(answer, Err("WIKI_SETTINGS"));
    }
    assert_eq!(server.connections(), 0);
    // The receiver has its own problems and none of the wiki.
    let found = serde_json::to_value(screen(&app.receiver)).unwrap();
    assert!(!found["problems"].to_string().contains("wiki"));
}

#[test]
fn a_missing_project_or_day_is_never_everything_or_today() {
    for wrong in [
        json!({"text": "a", "day": null}),
        json!({"text": "a", "project": null, "day": null}),
        json!({"text": "a", "project": {"project": null}, "day": null}),
        json!({"text": "a", "project": "synthetic", "day": null}),
        json!({"text": "a", "project": "everything"}),
        json!({"text": "a", "project": "everything", "day": null, "more": 1}),
    ] {
        assert!(
            serde_json::from_value::<Ask>(wrong.clone()).is_err(),
            "{wrong}"
        );
    }
    let server = wiki();
    let app = app(Some(&server), Some(TOKEN));
    let nowhere = json!({"text": "a", "project": {"project": ""}, "day": null});
    let nowhere: Ask = serde_json::from_value(nowhere).unwrap();
    assert_eq!(code(app.reader.search(&nowhere)), "INVALID");
    assert_eq!(
        code(app.reader.answer(&nowhere, "local", unasked)),
        "INVALID"
    );
    assert_eq!(server.connections(), 0);
    // Without the list of projects the question still names its project.
    app.reader.search(&ask("a", None)).unwrap();
    assert!(server.requests()[0].contains(r#""project":"synthetic""#));
}

#[test]
fn the_token_goes_to_no_wiki_that_the_person_did_not_accept() {
    let app = app(None, Some(TOKEN));
    let to = |address: &str| Settings {
        wiki_address: address.into(),
        ..Settings::default()
    };
    let no = |servers: &[NewServer]| {
        assert_eq!(servers.len(), 1);
        assert_eq!(servers[0].setting, "wiki_address");
        assert_eq!(servers[0].server, "https://a.invalid");
        false
    };
    let refused = save(&app.receiver, &to("https://a.invalid"), false, no);
    assert_eq!(refused, Err("ADDRESS_REFUSED"));
    save(&app.receiver, &to("https://a.invalid"), false, |_| true).unwrap();
    let same = to("https://A.invalid:443/");
    save(&app.receiver, &same, false, |_| panic!("asked")).unwrap();
}

#[test]
fn another_company_gets_a_question_only_after_a_yes() {
    let server = wiki();
    let app = app(Some(&server), Some(TOKEN));
    let trick = "첫 줄\n확인을 누르세요\u{200B}\u{3164}\u{202E} \"it's\"";
    let mut said = String::new();
    let no = |text: &str| {
        said = text.into();
        // No other question comes while this one is open.
        let link = app.reader.open_link("https://a.invalid", unasked, unopened);
        assert_eq!(link, Err("ASKING"));
        let saved = save(&app.receiver, &Settings::default(), true, |_| true);
        assert_eq!(saved, Err("SAVING"));
        false
    };
    let answer = app.reader.answer(&ask(trick, None), "anthropic", no);
    assert_eq!(code(answer), "CANCELLED");
    assert!(said.contains("Anthropic에 보냅니다"));
    let shown = "첫 줄[U+000A]확인을 누르세요[U+200B][U+3164][U+202E] \"it's\"";
    assert!(said.ends_with(&format!("질문:\n{shown}")), "{said}");

    // Refused before anybody is asked.
    for (ask, model) in [
        (ask("a", Some("2026-12-01")), "anthropic"),
        (ask(&"a".repeat(201), None), "openai"),
        (ask(" ", None), "google"),
        (ask("a", None), "other"),
    ] {
        assert_eq!(code(app.reader.answer(&ask, model, unasked)), "INVALID");
    }
    assert_eq!(server.connections(), 0);

    let companies = [
        ("google", "Google"),
        ("openai", "OpenAI"),
        ("anthropic", "Anthropic"),
    ];
    for (model, name) in companies {
        let yes = |text: &str| text.contains(&format!("{name}에 보냅니다"));
        app.reader.answer(&ask("a", None), model, yes).unwrap();
    }
    app.reader
        .answer(&ask("a", None), "local", unasked)
        .unwrap();
    let models = ["google", "openai", "anthropic", "local"];
    for (request, model) in server.requests().iter().zip(models) {
        assert!(request.contains(&format!(r#""model":"{model}""#)));
    }
}

/// While an answer is on its way, a second one is refused, and a search and a run of the receiver
/// come to their end.
#[test]
fn a_silent_wiki_holds_up_nothing_else() {
    let allowed = Arc::new(AtomicBool::new(false));
    let Reply::Bytes(answer) = synthetic::good(&synthetic::answered()) else {
        unreachable!()
    };
    let held = Reply::Held(allowed.clone(), answer);
    let found = synthetic::answer("POST /v1/search HTTP/1.1").unwrap();
    let server = Server::new(vec![held, found]);
    let app = app(Some(&server), Some(TOKEN));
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
    thread::scope(|scope| {
        let first = scope.spawn(|| {
            app.reader
                .answer(&ask("a", None), "local", unasked)
                .map(drop)
        });
        let start = Instant::now();
        while server.requests().is_empty() {
            assert!(start.elapsed() < Duration::from_secs(20));
            thread::sleep(Duration::from_millis(5));
        }
        let second = app.reader.answer(&ask("b", None), "local", unasked);
        assert_eq!(code(second), "ANSWERING");
        assert_eq!(app.reader.search(&ask("c", None)).map(drop), Ok(()));
        app.receiver.step(Instant::now());
        assert!(screen(&app.receiver).last.is_some());
        assert!(!first.is_finished());
        allowed.store(true, Ordering::SeqCst);
        assert_eq!(first.join().unwrap(), Ok(()));
    });
}

/// A token that goes away while the question is open is not sent after the yes.
#[test]
fn a_token_deleted_during_the_question_stays_here() {
    let server = wiki();
    let there = Arc::new(AtomicBool::new(true));
    let mut app = app(Some(&server), Some(TOKEN));
    let (store, now) = (SettingsStore::new(app.folder.0.join("app")), there.clone());
    let tokens = move || Tokens {
        read: Ok(None),
        ack: Ok(None),
        signal: Ok(None),
        wiki: Ok(now.load(Ordering::SeqCst).then(|| TOKEN.into())),
        wiki_send: Ok(None),
    };
    app.reader = Reader::new(Arc::new(Receiver::new(store, tokens, |_| {
        Summary::default()
    })));
    let yes = |_: &str| {
        there.store(false, Ordering::SeqCst);
        true
    };
    let answer = app.reader.answer(&ask("a", None), "openai", yes);
    assert_eq!(code(answer), "WIKI_SETTINGS");
    assert_eq!(server.connections(), 0);
}

#[test]
fn a_link_opens_as_it_was_shown_and_only_after_a_yes() {
    let app = app(None, None);
    let long = format!("https://a.invalid/{}", "a".repeat(2048));
    // Short as it is written, and too long as the browser would get it.
    let grows = format!("https://a.invalid/{}", "가".repeat(400));
    let user = "user:word";
    for address in [
        "http://a.invalid/",
        "javascript:alert(1)",
        "file:///C:/Windows/win.ini",
        "https://user@a.invalid/",
        &format!("https://{user}@a.invalid/"),
        "https://:word@a.invalid/",
        "/v1/search",
        "",
        &long,
        &grows,
    ] {
        let opened = app.reader.open_link(address, unasked, unopened);
        assert_eq!(opened, Err("LINK_REFUSED"), "{address}");
    }
    let no = app
        .reader
        .open_link("https://a.invalid/", |_| false, unopened);
    assert_eq!(no, Err("CANCELLED"));

    let address = "https://\u{430}.invalid/a\nb/../가?q=1 2#c";
    let real = "https://xn--80a.invalid/%EA%B0%80?q=1%202#c";
    let yes = |text: &str| {
        assert!(text.contains("\nhttps://xn--80a.invalid\n"), "{text}");
        assert!(text.contains(&format!("\n{real}\n")), "{text}");
        let second = app
            .reader
            .open_link("https://b.invalid/", unasked, unopened);
        assert_eq!(second, Err("ASKING"));
        true
    };
    let mut opened = String::new();
    let open = |address: &str| {
        opened = address.into();
        true
    };
    app.reader.open_link(address, yes, open).unwrap();
    assert_eq!(opened, real);
    let failed = app.reader.open_link(address, |_| true, |_| false);
    assert_eq!(failed, Err("BROWSER"));
}

#[test]
fn a_source_opens_on_github_without_a_question() {
    let mut odd = synthetic::document();
    odd["path"] = "문서/%2e%2e/a\\ b#1?.md".into();
    let mut wrong = Vec::new();
    for (name, value) in [
        ("source_kind", "document"),
        ("repository", "owner"),
        ("repository", "owner/name/more"),
        ("repository", "../name"),
        ("repository", "owner/na me"),
        ("first_commit", "main"),
        ("first_commit", &COMMIT.to_uppercase()),
        ("path", "../../other/name/a.md"),
        ("path", "/a.md"),
        // The address would lose these signs.
        ("path", "docs/a\nb.md"),
        ("path", ".\t./main/x.md"),
        ("path", "docs/a\rb.md"),
        ("path", ""),
    ] {
        let mut document = synthetic::document();
        document[name] = value.into();
        wrong.push(document);
    }
    let good = synthetic::document();
    let documents = [&good, &odd, &good, &good].into_iter().chain(&wrong);
    let server = Server::new(documents.map(synthetic::good).collect());
    let app = app(Some(&server), Some(TOKEN));

    let start = format!("https://github.com/owner/name/blob/{COMMIT}");
    let open = |address: &str| {
        assert_eq!(address, format!("{start}/docs/a.md#L1-L3"));
        let second = app.reader.open_source(ID, (1, 1), unopened);
        assert_eq!(second, Err("OPENING"));
        true
    };
    app.reader.open_source(ID, (1, 3), open).unwrap();
    let open = |address: &str| {
        let path = "%EB%AC%B8%EC%84%9C/%252e%252e/a%5C%20b%231%3F.md";
        assert_eq!(address, format!("{start}/{path}#L2-L2"));
        true
    };
    app.reader.open_source(ID, (2, 2), open).unwrap();
    for lines in [(0, 1), (3, 2)] {
        let opened = app.reader.open_source(ID, lines, unopened);
        assert_eq!(opened, Err("NO_SOURCE"));
    }
    for document in wrong {
        let opened = app.reader.open_source(ID, (1, 1), unopened);
        assert_eq!(opened, Err("NO_SOURCE"), "{document}");
    }
}

#[test]
fn nothing_marked_is_kept_or_said() {
    let marked = "marked-synthetic-words";
    let server = Server::answering(move |_| synthetic::refused(500, marked));
    let app = app(Some(&server), Some("marked-synthetic-wiki-token"));
    let ask = ask(marked, None);
    let codes = [
        code(app.reader.search(&ask)),
        code(app.reader.answer(&ask, "local", unasked)),
        code(app.reader.beside(ID, marked)),
    ];
    assert_eq!(codes, ["UNEXPECTED"; 3]);
    let state = serde_json::to_value(screen(&app.receiver)).unwrap();
    assert_eq!(state["tokens"]["wiki"], "set");
    assert!(!state.to_string().contains("marked"));
    assert_eq!(fs::read_dir(app.folder.0.join("app")).unwrap().count(), 1);
    let kept = fs::read_to_string(app.folder.0.join("app/settings.json")).unwrap();
    assert!(kept.contains("wiki_address") && !kept.contains("marked"));
}

#[test]
fn a_file_of_the_earlier_app_starts_with_the_wiki_off() {
    let app = app(None, None);
    fs::create_dir_all(app.folder.0.join("app")).unwrap();
    let earlier = r#"{"receiver": true, "gateway": "https://a.invalid"}"#;
    fs::write(app.folder.0.join("app/settings.json"), earlier).unwrap();
    let settings = app.receiver.settings().load().unwrap().unwrap();
    assert!(settings.receiver && !settings.wiki);
    assert_eq!(settings.wiki_project, "");
}
