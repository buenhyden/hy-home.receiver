//! The app receives by its schedule, from a Gateway on this PC into a temporary Vault.

mod common;
#[path = "../../modules/vault-receiver/tests/common/server.rs"]
mod server;

use common::Folder;
use hy_home_receiver::domain::receiver::Receiver;
use hy_home_receiver::domain::settings::{Bundle, Settings, SettingsStore, Tokens};
use serde_json::{Value, json as value};
use server::{Reply, Server, json};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering};
use std::thread;
use std::time::{Duration, Instant};
use vault_receiver::note::{Run, sha256};
use vault_receiver::run::{Counts, Options, Summary, run};

const FIRST: &str = "it-20261224-0700-am";
const SECOND: &str = "it-20261224-1900-pm";
const TEXT: &str = "### 기사\n출처: https://example.com/a\n\n본문\n";
const ID: &str = "00000000-0000-4000-8000-000000000000";
const LATER: Duration = Duration::from_secs(15 * 60);

struct World {
    folder: Folder,
    receiver: Arc<Receiver>,
    settings: Settings,
}

impl World {
    /// An app whose settings are complete and whose signals are off.
    fn new(server: &Server) -> Self {
        Self::with(server, |ready| run(ready, &Options::default()))
    }

    fn with(
        server: &Server,
        run: impl Fn(&vault_receiver::config::Ready) -> Summary + Send + Sync + 'static,
    ) -> Self {
        let folder = Folder::new();
        fs::create_dir_all(folder.0.join("vault/30_PARA/33_Resources/R-Synthetic")).unwrap();
        fs::write(folder.0.join("ca.pem"), &server.ca).unwrap();
        let settings = Settings {
            receiver: true,
            queue: true,
            gateway: server.address.clone(),
            ca_file: folder.text("ca.pem"),
            vault: folder.text("vault"),
            staging: folder.text("staging"),
            state: folder.text("state"),
            bundles: vec![Bundle {
                folder: "R-Synthetic".into(),
                research_id: "synthetic".into(),
                title: "합성 묶음".into(),
            }],
            signal_address: format!("{}/v1/metrics", server.address),
            signal_service: "synthetic-service".into(),
            ..Settings::default()
        };
        let receiver = Receiver::new(
            SettingsStore::new(folder.0.join("app")),
            || {
                let token = |name| Ok(Some(format!("synthetic-{name}-token")));
                Tokens {
                    read: token("read"),
                    ack: token("ack"),
                    signal: token("signal"),
                }
            },
            run,
        );
        let world = World {
            folder,
            receiver: Arc::new(receiver),
            settings,
        };
        world.save(|_| {});
        world
    }

    fn save(&self, change: impl FnOnce(&mut Settings)) {
        let mut settings = self.settings.clone();
        change(&mut settings);
        self.receiver.settings().save(&settings).unwrap();
        self.receiver.wake();
    }

    fn note(&self, run_id: &str) -> PathBuf {
        let note = Run::parse(run_id).unwrap().note_path("R-Synthetic");
        self.folder.0.join("vault").join(note)
    }

    fn last(&self) -> Option<Summary> {
        self.receiver.status().last.map(|last| last.summary)
    }
}

fn page(run_ids: &[&str]) -> Reply {
    let item = |run_id: &&str| {
        value!({
            "id": ID, "run_id": run_id, "bundle": "R-Synthetic", "doc_id": "synthetic-doc",
            "doc_modified": "2026-12-24T01:02:03.456Z", "sha256": sha256(TEXT),
            "source_url": "https://docs.google.com/document/d/synthetic-doc",
            "content": TEXT, "received_at": "2026-12-24T01:02:03.456Z",
        })
    };
    let items: Vec<Value> = run_ids.iter().map(item).collect();
    json(
        200,
        &value!({"items": items, "next_after": null}).to_string(),
    )
}

fn acked() -> Reply {
    let body = value!({"id": ID, "state": "written", "duplicate": false});
    json(200, &body.to_string())
}

fn placed() -> Option<Summary> {
    let counts = Counts {
        placed: 1,
        acked: 1,
        ..Counts::default()
    };
    Some(Summary {
        counts,
        ..Summary::default()
    })
}

fn failed(code: &'static str) -> Option<Summary> {
    Some(Summary {
        failed: Some(code),
        ..Summary::default()
    })
}

fn until(what: impl Fn() -> bool) {
    let start = Instant::now();
    while !what() {
        assert!(start.elapsed() < Duration::from_secs(20), "too late");
        thread::sleep(Duration::from_millis(5));
    }
}

#[test]
fn reports_become_notes_by_the_schedule() {
    let server = Server::new(vec![page(&[FIRST]), acked(), page(&[SECOND]), acked()]);
    let world = World::new(&server);
    let now = Instant::now();
    assert!(world.receiver.status().last.is_none());
    world.receiver.step(now);
    assert_eq!(world.last(), placed());
    assert!(world.note(FIRST).exists() && !world.note(SECOND).exists());
    world.receiver.step(now + LATER / 2);
    assert_eq!(server.requests().len(), 2);
    world.receiver.step(now + LATER);
    assert_eq!(world.last(), placed());
    assert!(world.note(SECOND).exists());
    let requests = server.requests();
    assert_eq!(requests.len(), 4);
    assert!(requests[0].contains("Bearer synthetic-read-token"));
    assert!(requests[1].contains("Bearer synthetic-ack-token"));
    assert!(!requests.concat().contains("metrics"));
}

/// Runs the test above again, with a proxy in the environment that no one serves.
#[test]
fn the_environment_changes_nothing() {
    let mut child = Command::new(std::env::current_exe().unwrap());
    child.args(["--exact", "reports_become_notes_by_the_schedule"]);
    for name in ["HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY"] {
        child.env(name, "http://127.0.0.1:1");
    }
    // It would make an exception for this PC.
    child.env_remove("NO_PROXY").env_remove("no_proxy");
    let output = child.output().unwrap();
    let text = String::from_utf8_lossy(&output.stdout);
    assert!(
        output.status.success() && text.contains("1 passed"),
        "{text}"
    );
}

/// The values of the earlier receiver stood in the environment too. No code asks for any.
#[test]
fn no_code_reads_the_environment() {
    fn look(folder: &Path) -> usize {
        let entries = fs::read_dir(folder).unwrap();
        let count = |path: PathBuf| {
            if path.is_dir() {
                return look(&path);
            }
            let text = fs::read_to_string(&path).unwrap();
            for word in ["env::var", "env!(", "std::env"] {
                assert!(!text.contains(word), "{word} in {}", path.display());
            }
            1
        };
        entries.map(|entry| count(entry.unwrap().path())).sum()
    }
    let here = Path::new(env!("CARGO_MANIFEST_DIR"));
    assert!(look(&here.join("src")) > 5);
    assert!(look(&here.join("../modules/vault-receiver/src")) > 5);
}

#[test]
fn what_is_off_asks_for_nothing() {
    let server = Server::new(vec![page(&[]), json(200, "{}")]);
    let world = World::new(&server);
    let now = Instant::now();
    let quiet = || {
        world.receiver.step(now);
        assert_eq!(world.receiver.receive_now(), Err("NOT_READY"));
        world.receiver.step(now + LATER);
        assert!(world.receiver.status().next.is_none());
        assert_eq!((server.connections(), world.last()), (0, None));
    };
    world.save(|settings| *settings = Settings::default());
    quiet();
    world.save(|settings| settings.receiver = false);
    quiet();
    world.save(|settings| settings.queue = false);
    quiet();
    world.save(|settings| settings.vault.clear());
    quiet();
    fs::write(world.folder.0.join("app/settings.json"), "{").unwrap();
    quiet();

    // Only this one has signals. Those of the first test are off.
    world.save(|settings| settings.signals = true);
    world.receiver.step(now);
    let requests = server.requests();
    assert_eq!(requests.len(), 2);
    assert!(requests[1].starts_with("POST /v1/metrics "));
    assert!(requests[1].contains("Bearer synthetic-signal-token"));
}

#[test]
fn a_failed_run_does_not_stop_the_schedule() {
    let server = Server::new(vec![json(401, "{}"), page(&[FIRST]), acked()]);
    let world = World::new(&server);
    let now = Instant::now();
    world.receiver.step(now);
    let last = world.last().unwrap();
    assert!(last.failed.is_some(), "{last:?}");
    world.receiver.step(now + LATER);
    assert_eq!(world.last(), placed());
}

#[test]
fn a_fault_in_a_run_does_not_stop_the_schedule() {
    let count = AtomicUsize::new(0);
    let world = World::with(&Server::new(vec![]), move |_| {
        assert!(count.fetch_add(1, Ordering::SeqCst) > 0, "synthetic fault");
        Summary::default()
    });
    let now = Instant::now();
    world.receiver.step(now);
    assert_eq!(world.last(), failed("UNEXPECTED"));
    assert!(!world.receiver.status().running);
    world.receiver.step(now + LATER);
    assert_eq!(world.last(), Some(Summary::default()));
}

#[test]
fn a_run_goes_on_when_the_switch_goes_off_and_no_other_one_starts() {
    let allowed = Arc::new(AtomicBool::new(false));
    let Reply::Bytes(first) = page(&[FIRST]) else {
        unreachable!()
    };
    let server = Server::new(vec![Reply::Held(allowed.clone(), first), acked()]);
    let world = World::new(&server);
    let receiver = world.receiver.clone();
    thread::spawn(move || receiver.work());
    until(|| server.requests().len() == 1);
    assert!(world.receiver.status().running);
    assert_eq!(world.receiver.receive_now(), Err("ALREADY_RUNNING"));
    world.save(|settings| settings.receiver = false);
    assert!(world.receiver.status().running);
    allowed.store(true, Ordering::SeqCst);
    until(|| !world.receiver.status().running);
    assert_eq!(world.last(), placed());
    until(|| world.receiver.status().next.is_none());
    assert_eq!(world.receiver.receive_now(), Err("NOT_READY"));
    assert_eq!(server.connections(), 2);
}

#[test]
fn the_waiting_app_notices_a_change_and_a_person() {
    let count = Arc::new(AtomicUsize::new(0));
    let runs = count.clone();
    let world = World::with(&Server::new(vec![]), move |_| {
        runs.fetch_add(1, Ordering::SeqCst);
        Summary::default()
    });
    world.save(|settings| settings.queue = false);
    let receiver = world.receiver.clone();
    thread::spawn(move || receiver.work());
    thread::sleep(Duration::from_millis(100));
    assert_eq!(count.load(Ordering::SeqCst), 0);
    world.save(|_| {});
    until(|| count.load(Ordering::SeqCst) == 1);
    until(|| !world.receiver.status().running);
    // A save that changes nothing about the readiness starts nothing.
    world.save(|settings| settings.timeout_seconds = 9);
    thread::sleep(Duration::from_millis(100));
    assert_eq!(count.load(Ordering::SeqCst), 1);
    assert_eq!(world.receiver.receive_now(), Ok(()));
    until(|| count.load(Ordering::SeqCst) == 2);
    // The person asked once.
    world.receiver.wake();
    thread::sleep(Duration::from_millis(100));
    assert_eq!(count.load(Ordering::SeqCst), 2);
}

#[test]
fn the_app_rests_until_something_changes() {
    let world = World::with(&Server::new(vec![]), |_| Summary::default());
    let now = Instant::now();
    world.receiver.step(now);
    // The save of the settings woke it.
    world.receiver.wait(|| now);
    let receiver = world.receiver.clone();
    let rest = thread::spawn(move || receiver.wait(|| now));
    thread::sleep(Duration::from_millis(200));
    assert!(!rest.is_finished());
    world.receiver.wake();
    rest.join().unwrap();

    // Nothing wakes it 15 minutes later but the time.
    let receiver = world.receiver.clone();
    let rest = thread::spawn(move || receiver.wait(|| now + LATER));
    until(|| rest.is_finished());
}
