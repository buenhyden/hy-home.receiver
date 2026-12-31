//! What the window may ask for, where it may go, and what it is told.

mod common;

use common::Folder;
use hy_home_receiver::domain::receiver::Receiver;
use hy_home_receiver::domain::screen::{NewServer, News, question, save, screen};
use hy_home_receiver::domain::settings::{Settings, SettingsStore, Tokens};
use hy_home_receiver::domain::tokens::Kind;
use hy_home_receiver::window::is_own;
use serde_json::{Value, json};
use std::fs;
use std::path::Path;
use std::time::Instant;
use tauri::Url;
use vault_receiver::config::Ready;
use vault_receiver::run::Summary;

const COMMANDS: [&str; 21] = [
    "delete_token",
    "import_settings",
    "open_link",
    "pick_path",
    "read_state",
    "receive_now",
    "save_settings",
    "save_token",
    "set_autostart",
    "wiki_answer",
    "wiki_answer_models",
    "wiki_beside",
    "wiki_document",
    "wiki_evidence",
    "wiki_library",
    "wiki_library_projects",
    "wiki_open_source",
    "wiki_projects",
    "wiki_search",
    "wiki_send_file",
    "wiki_send_link",
];

fn yes(_: &[NewServer]) -> bool {
    true
}

fn unasked(servers: &[NewServer]) -> bool {
    panic!("asked for {servers:?}")
}

fn source(name: &str) -> String {
    fs::read_to_string(Path::new(env!("CARGO_MANIFEST_DIR")).join(name)).unwrap()
}

fn sorted(mut names: Vec<String>) -> Vec<String> {
    names.sort();
    names
}

#[test]
fn the_window_may_call_the_listed_commands_only() {
    let build = source("build.rs");
    let declared = build.split('"').skip(1).step_by(2);
    let declared = declared.filter(|name| COMMANDS.contains(name) || name.contains('_'));
    assert_eq!(sorted(declared.map(Into::into).collect()), COMMANDS);

    let code = source("src/commands/mod.rs");
    let written = code.split("#[tauri::command").skip(1).map(|part| {
        let name = part.split_once("fn ").unwrap().1;
        name[..name.find(['(', '<']).unwrap()].to_owned()
    });
    assert_eq!(sorted(written.collect()), COMMANDS);

    let folder = Path::new(env!("CARGO_MANIFEST_DIR")).join("capabilities");
    assert_eq!(fs::read_dir(folder).unwrap().count(), 1);
    let allowed: Value = serde_json::from_str(&source("capabilities/default.json")).unwrap();
    assert_eq!(allowed["windows"], json!(["main"]));
    assert!(allowed.get("remote").is_none());
    let names = allowed["permissions"].as_array().unwrap().iter();
    let mut expected: Vec<String> = COMMANDS
        .iter()
        .map(|name| format!("allow-{}", name.replace('_', "-")))
        .collect();
    expected.extend(
        [
            "core:event:allow-listen",
            "core:event:allow-unlisten",
            "core:window:allow-set-background-color",
        ]
        .map(Into::into),
    );
    let names = names
        .map(|name| name.as_str().unwrap().to_owned())
        .collect();
    assert_eq!(sorted(names), sorted(expected));
}

#[test]
fn the_window_stays_inside_the_app() {
    for (address, own) in [
        ("http://tauri.localhost/", true),
        ("http://tauri.localhost/index.html#settings", true),
        ("https://tauri.localhost/", false),
        ("http://tauri.localhost:8080/", false),
        ("http://tauri.localhost.example.com/", false),
        ("http://user@tauri.localhost/", false),
        ("https://example.com/", false),
        ("file:///C:/Windows/win.ini", false),
        ("data:text/html,x", false),
        ("about:blank", false),
    ] {
        assert_eq!(is_own(&Url::parse(address).unwrap()), own, "{address}");
    }
}

fn others_that_make_windows(folder: &Path) -> Vec<String> {
    let entries = fs::read_dir(folder).unwrap();
    let look = |path: std::path::PathBuf| {
        if path.is_dir() {
            return others_that_make_windows(&path);
        }
        let text = fs::read_to_string(&path).unwrap();
        let words = ["WindowBuilder", "WebviewBuilder", "Window::builder"];
        let makes = words.iter().any(|word| text.contains(word));
        let name = path.file_name().unwrap().to_str().unwrap().to_owned();
        Vec::from_iter((makes && name != "window.rs").then_some(name))
    };
    entries
        .flat_map(|entry| look(entry.unwrap().path()))
        .collect()
}

/// The rule above holds only for a window that asks it, and the settings could make another one.
#[test]
fn every_window_asks_for_the_border() {
    let window = source("src/window.rs");
    for part in [
        "WebviewWindowBuilder::new(",
        ".general_autofill_enabled(false)",
        ".on_navigation(is_own)",
        ".on_new_window(|_, _| NewWindowResponse::Deny)",
    ] {
        assert_eq!(window.matches(part).count(), 1, "{part}");
    }
    let here = Path::new(env!("CARGO_MANIFEST_DIR"));
    assert_eq!(others_that_make_windows(&here.join("src")), [""; 0]);
    // Tauri would join a second file of settings, such as tauri.windows.conf.json, to the first.
    let names = fs::read_dir(here).unwrap();
    let names = names.map(|entry| entry.unwrap().file_name().into_string().unwrap());
    assert_eq!(names.filter(|name| name.contains("auri.")).count(), 1);
    let settings: Value = serde_json::from_str(&source("tauri.conf.json")).unwrap();
    let csp = "default-src 'self'; connect-src ipc: http://ipc.localhost; \
        img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; \
        base-uri 'none'; form-action 'none'";
    let expected = json!({"windows": [], "security": {"csp": csp}});
    assert_eq!(settings["app"], expected);
}

#[test]
fn the_screen_is_told_only_of_a_change() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let news = News::default();
    assert!(news.are(screen(&receiver)));
    assert!(!news.are(screen(&receiver)));
    let settings = Settings {
        receiver: true,
        ..Settings::default()
    };
    save(&receiver, &settings, false, yes).unwrap();
    assert!(news.are(screen(&receiver)));
    let mut later = screen(&receiver);
    later.next_seconds = Some(900);
    assert!(news.are(later));
    let mut later = screen(&receiver);
    later.next_seconds = Some(870);
    assert!(!news.are(later));
}

fn world(folder: &Folder, tokens: fn() -> Tokens) -> Receiver {
    let summary = |_: &Ready| Summary::default();
    Receiver::new(SettingsStore::new(folder.0.join("app")), tokens, summary)
}

fn marked() -> Tokens {
    let token = |name| Ok(Some(format!("marked-synthetic-{name}-token")));
    Tokens {
        read: token("read"),
        ack: token("ack"),
        signal: token("signal"),
        wiki: token("wiki"),
        wiki_send: token("wiki-send"),
    }
}

fn answer(receiver: &Receiver) -> Value {
    serde_json::to_value(screen(receiver)).unwrap()
}

#[test]
fn an_answer_tells_that_a_token_is_there_and_never_the_token() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let found = answer(&receiver);
    assert!(!found.to_string().contains("marked"));
    assert_eq!(
        found["tokens"],
        json!({"read": "set", "ack": "set", "signal": "set", "wiki": "set",
            "wiki_send": "set"})
    );
    let receiver = world(&folder, || Tokens {
        read: Ok(None),
        ack: Err("TOKEN_STORE"),
        signal: Ok(None),
        wiki: Ok(None),
        wiki_send: Ok(None),
    });
    let found = answer(&receiver);
    assert_eq!(
        found["tokens"],
        json!({"read": "missing", "ack": "TOKEN_STORE", "signal": "missing", "wiki": "missing",
            "wiki_send": "missing"})
    );
    let problems = found["problems"].as_array().unwrap();
    assert!(problems.contains(&json!({"setting": "read_token", "code": "TOKEN_MISSING"})));
}

#[test]
fn a_kind_of_token_that_does_not_exist_is_not_repeated() {
    assert_eq!(Kind::parse("read"), Ok(Kind::Read));
    assert_eq!(Kind::parse("ack"), Ok(Kind::Ack));
    assert_eq!(Kind::parse("signal"), Ok(Kind::Signal));
    assert_eq!(Kind::parse("wiki"), Ok(Kind::Wiki));
    assert_eq!(Kind::parse("wiki_send"), Ok(Kind::WikiSend));
    assert_eq!(Kind::parse("marked"), Err("TOKEN_KIND"));
}

#[test]
fn a_new_app_shows_defaults_and_a_damaged_file_shows_its_code() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let found = answer(&receiver);
    assert_eq!(found["settings_error"], Value::Null);
    assert_eq!(found["settings"]["timeout_seconds"], 30);
    assert_eq!(found["last"], Value::Null);
    assert_eq!(found["next_seconds"], Value::Null);
    assert_eq!(found["running"], false);
    fs::create_dir_all(folder.0.join("app")).unwrap();
    fs::write(folder.0.join("app/settings.json"), "{marked").unwrap();
    let found = answer(&receiver);
    assert_eq!(found["settings_error"], "SETTINGS_DAMAGED");
    assert!(!found.to_string().contains("marked"));
}

/// Complete settings, and what the last run tells: counts and codes.
#[test]
fn the_last_run_holds_no_address_path_or_title() {
    let folder = Folder::new();
    fs::create_dir_all(folder.0.join("vault/30_PARA/33_Resources/R-Synthetic")).unwrap();
    let receiver = world(&folder, marked);
    let settings = Settings {
        receiver: true,
        queue: true,
        gateway: "https://127.0.0.1:9".into(),
        vault: folder.text("vault"),
        staging: folder.text("staging"),
        state: folder.text("state"),
        bundles: vec![hy_home_receiver::domain::settings::Bundle {
            folder: "R-Synthetic".into(),
            research_id: "synthetic".into(),
            title: "합성 묶음".into(),
        }],
        ..Settings::default()
    };
    save(&receiver, &settings, false, yes).unwrap();
    assert_eq!(answer(&receiver)["problems"], json!([]));
    receiver.step(Instant::now());
    let found = answer(&receiver);
    let last = found["last"].as_object().unwrap();
    let names: Vec<&str> = last.keys().map(String::as_str).collect();
    assert_eq!(names, ["counts", "ended_ms", "failed", "log_failed"]);
    assert!(last["ended_ms"].as_u64().unwrap() > 1_700_000_000_000);
    assert!(found["next_seconds"].as_u64().unwrap() > 890);

    // Off is shown at once, also while the schedule has not looked yet.
    let off = Settings {
        queue: false,
        ..settings
    };
    save(&receiver, &off, false, yes).unwrap();
    assert_eq!(answer(&receiver)["next_seconds"], Value::Null);
}

#[test]
fn leaving_a_folder_with_records_needs_a_yes() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let old = Settings {
        state: folder.text("state"),
        ..Settings::default()
    };
    save(&receiver, &old, false, yes).unwrap();
    fs::create_dir_all(folder.0.join("state/rounds")).unwrap();
    let new = Settings {
        state: folder.text("other"),
        ..Settings::default()
    };
    assert_eq!(
        save(&receiver, &new, false, unasked),
        Err("CONFIRM_RECORDS")
    );
    assert_eq!(receiver.settings().load().unwrap(), Some(old));
    save(&receiver, &new, true, unasked).unwrap();
    assert_eq!(receiver.settings().load().unwrap(), Some(new));
}

/// Settings with the two addresses that get a token.
fn to(gateway: &str, signal: &str) -> Settings {
    Settings {
        gateway: gateway.into(),
        signal_address: signal.into(),
        ..Settings::default()
    }
}

/// The servers that a save asks for. The person says no, so nothing may change.
fn refused(receiver: &Receiver, new: &Settings) -> Vec<(&'static str, String)> {
    let before = receiver.settings().load();
    let mut asked = Vec::new();
    let no = |servers: &[NewServer]| {
        asked = servers
            .iter()
            .map(|s| (s.setting, s.server.clone()))
            .collect();
        false
    };
    assert_eq!(save(receiver, new, true, no), Err("ADDRESS_REFUSED"));
    assert_eq!(receiver.settings().load(), before);
    asked
}

#[test]
fn a_token_goes_to_no_server_that_the_person_did_not_accept() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let old = to("https://a.invalid", "https://s.invalid/one");
    let gateway = |server: &str| ("gateway", server.to_owned());
    let signal = |server: &str| ("signal_address", server.to_owned());

    // The first address too: the tokens may be there before it.
    let both = [gateway("https://a.invalid"), signal("https://s.invalid")];
    assert_eq!(refused(&receiver, &old), both);
    save(&receiver, &old, false, yes).unwrap();

    // The same server with another path, letter case or default port needs no question.
    let same = to("https://A.invalid:443/", "https://s.invalid/two");
    save(&receiver, &same, false, unasked).unwrap();
    save(&receiver, &old, false, unasked).unwrap();

    for (new, server) in [
        ("https://b.invalid", "https://b.invalid"),
        ("https://a.invalid:8443", "https://a.invalid:8443"),
        ("https://a.invalid.b.invalid", "https://a.invalid.b.invalid"),
        // Letters that only look the same are shown as what they are.
        ("https://\u{430}.invalid", "https://xn--80a.invalid"),
    ] {
        let new = to(new, "https://s.invalid/one");
        assert_eq!(refused(&receiver, &new), [gateway(server)]);
    }
    let new = to("https://a.invalid", "https://b.invalid/one");
    assert_eq!(refused(&receiver, &new), [signal("https://b.invalid")]);

    // An address that nothing can use is saved, and is no way around the question.
    for useless in [
        "",
        "http://b.invalid",
        "https://user@b.invalid",
        "b.invalid",
    ] {
        save(&receiver, &to(useless, ""), false, unasked).unwrap();
        let new = to("https://b.invalid", "");
        assert_eq!(refused(&receiver, &new), [gateway("https://b.invalid")]);
    }
}

#[test]
fn settings_that_cannot_be_read_accept_no_server() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let old = to("https://a.invalid", "");
    save(&receiver, &old, false, yes).unwrap();
    fs::write(folder.0.join("app/settings.json"), "damaged").unwrap();
    assert_eq!(refused(&receiver, &old).len(), 1);
    save(&receiver, &old, false, yes).unwrap();
}

/// The window could answer its own question, so the command asks with a dialog of Windows.
#[test]
fn the_question_is_not_one_of_the_window() {
    let commands = source("src/commands/mod.rs");
    // One for the servers, one for a model of another company, one for a link,
    // and one each for a file and an address that go to the wiki.
    assert_eq!(commands.matches("accepts(&window, ").count(), 5);
    // A key that was meant for another window must not say yes, and neither may a failure.
    for part in [
        "MB_OKCANCEL | MB_ICONWARNING | MB_DEFBUTTON2",
        "&screen::question(servers))",
        "= (wide(text), wide(title));",
        "style) == IDOK",
        "return false;",
    ] {
        assert_eq!(commands.matches(part).count(), 1, "{part}");
    }
}

#[test]
fn the_question_shows_every_server_whole() {
    let new = |setting, server: &str| NewServer {
        setting,
        server: server.into(),
    };
    let long = format!("https://known.invalid.{}.other.invalid", "a".repeat(200));
    let text = question(&[
        new("gateway", &long),
        new("signal_address", "https://s.invalid"),
    ]);
    assert!(text.contains("읽기, 수신 확인 토큰") && text.contains("\nhttps://s.invalid\n"));
    assert!(text.contains(&long));
}

#[test]
fn a_name_that_no_server_can_have_is_not_asked() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let new = to(&format!("https://{}.invalid", "a.".repeat(200)), "");
    assert_eq!(
        save(&receiver, &new, false, unasked),
        Err("ADDRESS_REFUSED")
    );
}

/// Many questions at once could tire a person into a yes.
#[test]
fn there_is_one_question_at_a_time() {
    let folder = Folder::new();
    let receiver = world(&folder, marked);
    let new = to("https://a.invalid", "");
    let second = |_: &[NewServer]| {
        let other = to("https://b.invalid", "");
        assert_eq!(save(&receiver, &other, false, unasked), Err("SAVING"));
        assert_eq!(save(&receiver, &to("", ""), false, unasked), Err("SAVING"));
        true
    };
    save(&receiver, &new, false, second).unwrap();
    assert_eq!(receiver.settings().load().unwrap(), Some(new));
    save(&receiver, &to("", ""), false, unasked).unwrap();
}
