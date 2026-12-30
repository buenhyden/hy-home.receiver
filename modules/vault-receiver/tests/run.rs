//! Whole runs against a Gateway and a collector on this PC and a temporary Vault.

mod common;
#[path = "common/server.rs"]
mod server;

use common::Folder;
use serde_json::{Value, json as value};
use server::{Reply, Server, json};
use std::cell::Cell;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Duration, SystemTime, UNIX_EPOCH};
use vault_receiver::config::{Config, Signal, check_config};
use vault_receiver::lock::Lock;
use vault_receiver::note::{Bundle, Run, read_block, sha256};
use vault_receiver::place::Step;
use vault_receiver::run::{Counts, Options, Summary, run};

const BUNDLES: [Bundle; 3] = [
    bundle("R-Synthetic"),
    bundle("R-Missing"),
    bundle("R-Linked"),
];
const TEXT: &str = "### 기사\n출처: https://example.com/a\n\n본문\n";
const LATER: &str = "### 기사\n출처: https://example.com/a\n\n고친 본문\n";
const UNREADABLE: &str = "출처: 읽을 수 없는 출처\n";
const FIRST: &str = "it-20261224-0700-am";
const AGAIN: &str = "it-20261224-0700-am-r2";
const DAY: Duration = Duration::from_secs(24 * 60 * 60);

const fn bundle(folder: &str) -> Bundle<'_> {
    Bundle {
        folder,
        research_id: "synthetic",
        title: "합성 묶음",
    }
}

/// 2026-12-25 23:30 UTC, which is the next day in Korea.
fn now() -> SystemTime {
    UNIX_EPOCH + Duration::from_secs(1_798_241_400)
}

struct World {
    folder: Folder,
    signal: bool,
    backup: bool,
    held: usize,
}

impl World {
    fn new() -> Self {
        let folder = Folder::new();
        fs::create_dir_all(folder.file("vault/30_PARA/33_Resources/R-Synthetic")).unwrap();
        Self {
            folder,
            signal: false,
            backup: false,
            held: 1 << 20,
        }
    }

    fn run(&self, replies: Vec<Reply>) -> (Summary, Vec<String>) {
        self.run_with(replies, &|_| Ok(()))
    }

    fn run_with(
        &self,
        replies: Vec<Reply>,
        after: &dyn Fn(Step) -> Result<(), &'static str>,
    ) -> (Summary, Vec<String>) {
        let server = Server::new(replies);
        let summary = self.receive(&server, &self.folder.file("staging"), after);
        (summary, server.requests())
    }

    fn receive(
        &self,
        server: &Server,
        staging: &Path,
        after: &dyn Fn(Step) -> Result<(), &'static str>,
    ) -> Summary {
        let ca_file = self.folder.file("ca.pem");
        fs::write(&ca_file, &server.ca).unwrap();
        let collector = format!("{}/SECRET-path/v1/metrics", server.address);
        let backup = self.folder.file("backup-signal.json");
        let config = Config {
            gateway: &server.address,
            read_token: "SECRET-read-token",
            ack_token: "SECRET-acknowledge-token",
            vault: &self.folder.file("vault"),
            staging,
            state: &self.folder.file("state"),
            bundles: &BUNDLES,
            ca_file: Some(&ca_file),
            timeout_seconds: 20,
            signal: self.signal.then_some(Signal {
                address: &collector,
                token: "SECRET-signal-token",
                service: "SECRET-service",
            }),
            backup_file: self.backup.then_some(&*backup),
        };
        let options = Options {
            now: &now,
            delays: [Duration::ZERO; 2],
            held: self.held,
            after,
        };
        run(&check_config(&config).ok().unwrap(), &options)
    }

    fn note_file(&self, run_id: &str) -> PathBuf {
        let path = Run::parse(run_id).unwrap().note_path("R-Synthetic");
        self.folder.file("vault").join(path)
    }

    fn note(&self, run_id: &str) -> String {
        fs::read_to_string(self.note_file(run_id)).unwrap()
    }

    fn record_file(&self, run_id: &str) -> PathBuf {
        self.folder.file(&format!("state/rounds/{run_id}.json"))
    }

    /// What a backup leaves that could not send its signal.
    fn leave_backup(&self) {
        let backup = value!({
            "blog_receiver_backup_stalled_notes": 0,
            "blog_receiver_backup_last_run_timestamp_seconds": 5,
            "blog_receiver_backup_last_outcome": 0,
        });
        fs::write(self.folder.file("backup-signal.json"), backup.to_string()).unwrap();
    }

    /// The lines of the log of the day.
    fn log(&self) -> Vec<Value> {
        let file = self.folder.file("state/logs/drive-receiver-20261225.jsonl");
        let text = fs::read_to_string(file).unwrap();
        assert!(text.ends_with('\n'));
        text.lines()
            .map(|line| serde_json::from_str(line).unwrap())
            .collect()
    }

    fn vault(&self) -> BTreeMap<PathBuf, Vec<u8>> {
        files(&self.folder.file("vault"))
    }
}

fn files(folder: &Path) -> BTreeMap<PathBuf, Vec<u8>> {
    let mut found = BTreeMap::new();
    for entry in fs::read_dir(folder).unwrap() {
        let path = entry.unwrap().path();
        if path.is_dir() {
            found.extend(files(&path));
        } else {
            found.insert(path.clone(), fs::read(path).unwrap());
        }
    }
    found
}

/// The ID in the queue of the report of this run.
fn id_of(run_id: &str) -> String {
    let hash = sha256(run_id);
    format!(
        "{}-{}-{}-{}-{}",
        &hash[..8],
        &hash[8..12],
        &hash[12..16],
        &hash[16..20],
        &hash[20..32]
    )
}

fn item(run_id: &str, content: &str) -> Value {
    value!({
        "id": id_of(run_id),
        "run_id": run_id,
        "bundle": "R-Synthetic",
        "doc_id": "SECRET-doc",
        "doc_modified": "2026-12-24T01:02:03.456Z",
        "sha256": sha256(content),
        "source_url": "https://docs.google.com/document/d/SECRET-doc",
        "content": content,
        "received_at": "2026-12-24T01:02:03.456Z",
    })
}

fn with(mut item: Value, key: &str, new: &str) -> Value {
    item[key] = new.into();
    item
}

fn page(items: &[Value], next: Option<u64>) -> Reply {
    json(
        200,
        &value!({"items": items, "next_after": next}).to_string(),
    )
}

fn acked(run_id: &str) -> Reply {
    let body = value!({"id": id_of(run_id), "state": "written", "duplicate": false});
    json(200, &body.to_string())
}

/// The run IDs in the order of their acknowledgements.
fn acknowledged<'a>(requests: &[String], runs: &[&'a str]) -> Vec<&'a str> {
    let posts = requests.iter().filter(|text| text.starts_with("POST "));
    let find = |text: &String| {
        let known = |run: &&&str| text.contains(&format!("/{}/acks ", id_of(run)));
        *runs.iter().find(known).unwrap()
    };
    posts.map(find).collect()
}

fn done(counts: Counts) -> Summary {
    Summary {
        counts,
        ..Summary::default()
    }
}

#[test]
fn a_report_becomes_a_note_and_is_acknowledged_behind_it() {
    let world = World::new();
    let server = Server::new(vec![page(&[item(FIRST, TEXT)], None), acked(FIRST)]);
    let last = |step| {
        // Only the list was asked for until now, and the lock is held.
        assert_eq!(server.connections(), 1);
        let resources = world.folder.file("vault/30_PARA/33_Resources");
        assert_eq!(Lock::acquire(&resources).err(), Some("ALREADY_RUNNING"));
        assert!(step != Step::Current || world.note_file(FIRST).exists());
        Ok(())
    };
    let summary = world.receive(&server, &world.folder.file("staging"), &last);
    let counts = Counts {
        placed: 1,
        acked: 1,
        ..Counts::default()
    };
    assert_eq!(summary, done(counts));
    let requests = server.requests();
    assert_eq!(requests.len(), 2);
    assert!(requests[0].starts_with("GET /v1/drive-exports?limit=20&after=0 "));
    assert!(requests[0].contains("Bearer SECRET-read-token"));
    assert!(requests[1].contains("Bearer SECRET-acknowledge-token"));
    assert!(requests[1].ends_with(&value!({"sha256": sha256(TEXT)}).to_string()));
    // The day in Korea.
    assert!(world.note(FIRST).contains("\nupdated: \"2026-12-26\"\n"));
    let line = value!({
        "time": "2026-12-25T23:30:00.000Z", "status": "completed", "codes": {},
        "placed": 1, "added": 0, "updated": 0, "same": 0, "absent": 0, "acked": 1, "replaced": 0,
    });
    assert_eq!(world.log(), [line]);
    // The lock is gone, and nothing is left beside the Vault.
    assert_eq!(world.vault().len(), 1);
    assert_eq!(files(&world.folder.file("staging")).len(), 0);
}

#[test]
fn a_report_that_cannot_be_placed_stays_and_the_next_one_goes_on() {
    let world = World::new();
    let id = |slot: &str| format!("it-20261224-0700-{slot}");
    let [block, front, busy] = ["block", "front", "busy"].map(id);
    let old = [&block, &front, &busy].map(|run| run.as_str());
    let items = old.map(|run| item(run, TEXT));
    let (summary, _) = world.run(vec![
        page(&items, None),
        acked(old[0]),
        acked(old[1]),
        acked(old[2]),
    ]);
    assert_eq!((summary.counts.placed, summary.counts.acked), (3, 3));

    let change = |run: &str, from: &str, to: &str| {
        let note = world.note(run);
        assert!(note.contains(from));
        fs::write(world.note_file(run), note.replacen(from, to, 1)).unwrap();
    };
    change(&block, "본문", "사람의 글");
    change(&front, "\nupdated: ", "\nchanged: ");
    fs::write(world.note_file(&id("foreign")), "사람의 노트").unwrap();
    fs::write(world.record_file(&id("state")), "{").unwrap();
    let elsewhere =
        value!({"round": id("moved"), "path": "a.md", "current": null, "pending": null});
    fs::write(world.record_file(&id("moved")), elsewhere.to_string()).unwrap();
    fs::create_dir(world.record_file(&id("files"))).unwrap();
    fs::create_dir(world.folder.file("elsewhere")).unwrap();
    let linked = "vault/30_PARA/33_Resources/R-Linked";
    world.folder.junction(linked, "elsewhere");

    let new = |slot: &str| item(&id(slot), TEXT);
    let items = [
        Value::Null,
        with(new("path"), "run_id", "../../it-20261224-0700-am"),
        with(new("bundle"), "bundle", "R-Unknown"),
        with(new("hash"), "content", LATER),
        with(new("missing"), "bundle", "R-Missing"),
        with(new("linked"), "bundle", "R-Linked"),
        new("moved"),
        new("state"),
        new("files"),
        new("alone-r2"),
        item(&id("unread"), UNREADABLE),
        item(&block, LATER),
        item(&front, LATER),
        item(&busy, LATER),
        new("foreign"),
        new("good"),
    ];
    let good = id("good");
    let before = world.vault();
    let edited = Cell::new(false);
    let edit = |step| {
        // The second change of a note is that of the busy one, behind the unread report.
        let record = fs::read_to_string(world.record_file(&busy)).unwrap();
        if step == Step::Pending && !edited.get() && !record.contains("\"pending\":null") {
            edited.set(true);
            change(&busy, "본문", "사람의 글");
        }
        Ok(())
    };
    let (summary, requests) = world.run_with(vec![page(&items, None), acked(&good)], &edit);
    assert!(edited.get());
    let codes = [
        ("BLOCK_CHANGED", 1),
        ("BUNDLE_MISSING", 1),
        ("FILESYSTEM", 1),
        ("FIRST_RUN_MISSING", 1),
        ("FRONTMATTER_CHANGED", 1),
        ("HASH_MISMATCH", 1),
        ("INVALID_EXPORT", 2),
        ("NOTE_BUSY", 1),
        ("NOTE_EXISTS", 1),
        ("PARSE_FAILED", 1),
        ("ROUND_MOVED", 1),
        ("STATE_INVALID", 1),
        ("UNKNOWN_BUNDLE", 1),
        ("UNSAFE_PATH", 1),
    ];
    let counts = Counts {
        placed: 2,
        acked: 1,
        codes: codes.into(),
        ..Counts::default()
    };
    assert_eq!(summary, done(counts));
    assert_eq!(acknowledged(&requests, &[&good]), [good.as_str()]);
    // Only the good note, the marked one and the edit of the person are new.
    let mut after = world.vault();
    assert!(after.remove(&world.note_file(&good)).is_some());
    let unread = after.remove(&world.note_file(&id("unread"))).unwrap();
    assert!(
        String::from_utf8(unread)
            .unwrap()
            .contains("\n- 파싱 실패: ")
    );
    let text = String::from_utf8(before[&world.note_file(&busy)].clone()).unwrap();
    let mut expected = before;
    let text = text.replacen("본문", "사람의 글", 1).into_bytes();
    expected.insert(world.note_file(&busy), text);
    assert_eq!(after, expected);
    assert_eq!(files(&world.folder.file("elsewhere")).len(), 0);
}

#[test]
fn a_repeated_run_waits_for_the_first_one() {
    let world = World::new();
    let (summary, requests) = world.run(vec![
        page(&[item(AGAIN, LATER)], Some(7)),
        page(&[item(FIRST, TEXT)], None),
        acked(FIRST),
        acked(AGAIN),
    ]);
    let counts = Counts {
        placed: 1,
        added: 1,
        acked: 2,
        ..Counts::default()
    };
    assert_eq!(summary, done(counts));
    assert!(requests[1].starts_with("GET /v1/drive-exports?limit=20&after=7 "));
    assert_eq!(acknowledged(&requests, &[FIRST, AGAIN]), [FIRST, AGAIN]);
}

#[test]
fn a_stop_behind_each_step_is_made_good() {
    let list = || page(&[item(FIRST, TEXT)], None);
    for stop in [Step::Pending, Step::Note, Step::Current] {
        let world = World::new();
        let end = |step| {
            if step == stop {
                Err("FILESYSTEM")
            } else {
                Ok(())
            }
        };
        let (summary, requests) = world.run_with(vec![list()], &end);
        assert_eq!((summary.counts.acked, requests.len()), (0, 1), "{stop:?}");
        let (summary, requests) = world.run(vec![list(), acked(FIRST)]);
        assert_eq!(summary.counts.acked, 1, "{stop:?}");
        assert!(summary.counts.codes.is_empty());
        assert_eq!(requests.len(), 2);
        assert_eq!(world.vault().len(), 1);
    }
    // The queue took the acknowledgement, but its answer was lost.
    let world = World::new();
    let lost = || Reply::Bytes(vec![]);
    let (summary, requests) = world.run(vec![list(), lost(), lost(), lost()]);
    let counts = Counts {
        placed: 1,
        ..Counts::default()
    };
    assert_eq!((summary.failed, summary.counts), (Some("OFFLINE"), counts));
    assert_eq!(requests.len(), 4);
    let before = world.vault();
    let (summary, _) = world.run(vec![list(), acked(FIRST)]);
    let counts = Counts {
        same: 1,
        acked: 1,
        ..Counts::default()
    };
    assert_eq!(summary, done(counts));
    assert_eq!(world.vault(), before);
}

#[test]
fn a_report_without_readable_sources_waits_until_they_can_be_read() {
    let world = World::new();
    let list = || page(&[item(FIRST, UNREADABLE)], None);
    for (placed, same) in [(1, 0), (0, 1)] {
        let (summary, requests) = world.run(vec![list()]);
        let counts = Counts {
            placed,
            same,
            codes: [("PARSE_FAILED", 1)].into(),
            ..Counts::default()
        };
        assert_eq!((summary, requests.len()), (done(counts), 1));
    }

    // As an earlier version left it that could not read the sources of this text.
    let world = World::new();
    world.run(vec![page(&[item(FIRST, TEXT)], None), acked(FIRST)]);
    let good = world.note(FIRST);
    let block = read_block(&good, 1).unwrap();
    let old = block.replacen("\n- 판: 1\n", "\n- 판: 1\n- 파싱 실패: 출처\n", 1);
    assert_ne!(old, block);
    fs::write(world.note_file(FIRST), good.replacen(block, &old, 1)).unwrap();
    let record = fs::read_to_string(world.record_file(FIRST)).unwrap();
    let record = record.replacen(&sha256(block), &sha256(&old), 1);
    fs::write(world.record_file(FIRST), record).unwrap();
    let (summary, requests) = world.run(vec![page(&[item(FIRST, TEXT)], None), acked(FIRST)]);
    let counts = Counts {
        updated: 1,
        acked: 1,
        ..Counts::default()
    };
    assert_eq!((summary, requests.len()), (done(counts), 2));
    assert_eq!(world.note(FIRST), good);
}

#[test]
fn what_a_person_removed_is_acknowledged_and_not_made_again() {
    let world = World::new();
    world.run(vec![page(&[item(FIRST, TEXT)], None), acked(FIRST)]);
    fs::remove_file(world.note_file(FIRST)).unwrap();
    // Also when its sources cannot be read, because no note can say so.
    for content in [LATER, UNREADABLE] {
        let (summary, _) = world.run(vec![page(&[item(FIRST, content)], None), acked(FIRST)]);
        let counts = Counts {
            absent: 1,
            acked: 1,
            ..Counts::default()
        };
        assert_eq!(summary, done(counts));
        assert_eq!(world.vault().len(), 0);
    }
}

#[test]
fn a_replaced_report_is_no_error_and_a_refused_token_ends_the_run() {
    let other = "it-20261224-0700-pm";
    let items = [item(FIRST, TEXT), item(other, TEXT)];
    let gone = json(409, r#"{"error":"ACK_MISMATCH"}"#);
    let world = World::new();
    let (summary, _) = world.run(vec![page(&items, None), gone, acked(other)]);
    let counts = Counts {
        placed: 2,
        acked: 1,
        replaced: 1,
        ..Counts::default()
    };
    assert_eq!(summary, done(counts));

    let world = World::new();
    let (summary, requests) = world.run(vec![page(&items, Some(2)), json(401, "{}")]);
    let counts = Counts {
        placed: 1,
        ..Counts::default()
    };
    assert_eq!((summary.failed, summary.counts), (Some("AUTH"), counts));
    assert_eq!(requests.len(), 2);
    let log = world.log();
    assert_eq!(log[0]["status"], "run_failed");
    assert_eq!(
        (&log[0]["code"], &log[0]["placed"]),
        (&"AUTH".into(), &1.into())
    );
}

#[test]
fn behind_the_lock_of_another_only_the_backup_signal_goes_out() {
    let mut world = World::new();
    (world.signal, world.backup) = (true, true);
    world.leave_backup();
    let _lock = Lock::acquire(&world.folder.file("vault/30_PARA/33_Resources")).unwrap();
    let (summary, requests) = world.run(vec![json(200, "{}")]);
    assert_eq!(summary.failed, Some("ALREADY_RUNNING"));
    assert_eq!(summary.counts, Counts::default());
    assert_eq!(requests.len(), 1);
    assert!(requests[0].contains("blog_receiver_backup_last_outcome"));
    assert!(!world.folder.file("state/rounds").exists());
    let log = world.log();
    assert_eq!(log[0]["code"], "ALREADY_RUNNING");
    assert_eq!(log[1]["status"], "backup_signal_sent");
    assert_eq!(log.len(), 2);
}

#[test]
fn the_signals_tell_the_result_and_never_change_it() {
    let list = |content| page(&[item(FIRST, content)], None);
    let runs = [
        (vec![list(TEXT), acked(FIRST)], "1.0", None),
        (vec![list(UNREADABLE)], "0.0", None),
        (vec![json(403, "{}")], "-1.0", Some("AUTH")),
    ];
    for (mut replies, outcome, failed) in runs {
        let mut world = World::new();
        (world.signal, world.backup) = (true, true);
        world.leave_backup();
        let quiet = World::new().run(replies.clone()).0;
        replies.extend([json(500, "{}"), json(401, "{}")]);
        let (summary, requests) = world.run(replies);
        assert_eq!(summary, quiet);
        assert_eq!(summary.failed, failed);
        let [.., signal, backup] = &requests[..] else {
            panic!()
        };
        assert!(signal.starts_with("POST /SECRET-path/v1/metrics "));
        let (_, body) = signal.split_once("\r\n\r\n").unwrap();
        assert!(body.contains(&format!("\"asDouble\":{outcome}")), "{body}");
        assert!(backup.contains("blog_receiver_backup_last_outcome"));
        assert!(world.folder.file("backup-signal.json").exists());
        let log = world.log();
        assert_eq!(log.len(), 3);
        for (line, status, code) in [
            (&log[1], "signal_failed", "UNEXPECTED_STATUS"),
            (&log[2], "backup_signal_failed", "AUTH"),
        ] {
            assert_eq!(
                (&line["status"], &line["code"]),
                (&status.into(), &code.into())
            );
        }
    }
}

#[test]
fn without_an_address_no_signal_is_sent() {
    let mut world = World::new();
    world.backup = true;
    world.leave_backup();
    let (summary, requests) = world.run(vec![page(&[], None), json(200, "{}")]);
    assert_eq!((summary, requests.len()), (Summary::default(), 1));
    assert!(world.folder.file("backup-signal.json").exists());
}

#[test]
fn repeated_runs_beyond_the_limit_wait_for_the_next_run() {
    let mut world = World::new();
    let third = "it-20261224-0700-am-r3";
    let items = [item(AGAIN, LATER), item(third, LATER), item(FIRST, TEXT)];
    // Room for one of them.
    world.held = items[0].to_string().len() * 3 / 2;
    let (summary, requests) = world.run(vec![page(&items, None), acked(FIRST), acked(AGAIN)]);
    let counts = Counts {
        placed: 1,
        added: 1,
        acked: 2,
        ..Counts::default()
    };
    assert_eq!((summary, requests.len()), (done(counts), 3));
    let (summary, _) = world.run(vec![page(&items[1..2], None), acked(third)]);
    assert_eq!((summary.counts.added, summary.counts.acked), (1, 1));
}

#[test]
fn a_log_that_cannot_be_written_changes_nothing_else() {
    let mut world = World::new();
    world.signal = true;
    fs::create_dir(world.folder.file("state")).unwrap();
    fs::write(world.folder.file("state/logs"), "a file").unwrap();
    let list = page(&[item(FIRST, TEXT)], None);
    let (summary, requests) = world.run(vec![list, acked(FIRST), json(200, "{}")]);
    assert!(summary.log_failed);
    assert_eq!((summary.failed, summary.counts.acked), (None, 1));
    assert_eq!(requests.len(), 3);
}

#[test]
fn neither_the_log_nor_the_result_holds_a_secret() {
    let mut world = World::new();
    (world.signal, world.backup) = (true, true);
    fs::write(world.folder.file("backup-signal.json"), "SECRET").unwrap();
    let secret = "### SECRET 제목\n출처: https://example.com/SECRET\n\nSECRET 본문\n";
    let other = "it-20261224-0700-pm";
    let items = [
        with(item(other, secret), "bundle", "SECRET-bundle"),
        with(item(other, secret), "run_id", "SECRET-run"),
        item(FIRST, secret),
    ];
    let error = json(400, r#"{"error":"SECRET"}"#);
    let (summary, _) = world.run(vec![page(&items, None), error.clone(), error]);
    assert_eq!(summary.failed, Some("UNEXPECTED_STATUS"));
    let codes = [("INVALID_EXPORT", 1), ("UNKNOWN_BUNDLE", 1)];
    assert_eq!(summary.counts.codes, codes.into());
    let log = files(&world.folder.file("state/logs"));
    let log = String::from_utf8(log.into_values().next().unwrap()).unwrap();
    let folder = world.folder.0.file_name().unwrap().to_str().unwrap();
    for text in [log, format!("{summary:?}")] {
        for secret in [
            "SECRET",
            "127.0.0.1",
            folder,
            FIRST,
            &id_of(FIRST),
            &sha256(secret),
        ] {
            assert!(!text.contains(secret), "{secret} in {text}");
        }
    }
}

#[test]
fn logs_go_after_14_days_and_what_a_stop_left_goes_at_once() {
    let world = World::new();
    for folder in ["state/logs", "staging"] {
        fs::create_dir_all(world.folder.file(folder)).unwrap();
    }
    let file = |name: &str, age: Duration| {
        let file = fs::File::create(world.folder.file(name)).unwrap();
        file.set_modified(now() - age).unwrap();
    };
    let second = Duration::from_secs(1);
    file(
        "state/logs/drive-receiver-20261211.jsonl",
        14 * DAY + second,
    );
    file(
        "state/logs/drive-receiver-20261212.jsonl",
        14 * DAY - second,
    );
    file("state/logs/drive-receiver-old.jsonl", 90 * DAY);
    file("state/logs/notes.txt", 90 * DAY);
    let left = "0aceb6b1-3c1f-4e55-9c38-6a4a9a1f8a10.part";
    let kept = [
        "0ACEB6B1-3C1F-4E55-9C38-6A4A9A1F8A11.part",
        "0aceb6b1-3c1f-4e55-9c38-6a4a9a1f8a1.part",
        "0aceb6b1-3c1f-4e55-9c38-6a4a9a1f8a1g.part",
        "mine.part",
    ];
    for name in kept.iter().chain([&left]) {
        file(&format!("staging/{name}"), Duration::ZERO);
    }
    let (summary, _) = world.run(vec![page(&[], None)]);
    assert_eq!(summary, Summary::default());
    let names = |folder: &str| -> Vec<String> {
        let files = files(&world.folder.file(folder)).into_keys();
        files
            .map(|file| file.file_name().unwrap().to_str().unwrap().to_owned())
            .collect()
    };
    let logs = [
        "drive-receiver-20261212.jsonl",
        "drive-receiver-20261225.jsonl",
        "drive-receiver-old.jsonl",
        "notes.txt",
    ];
    assert_eq!(names("state/logs"), logs);
    let mut staging = names("staging");
    staging.sort_unstable();
    let mut kept = kept.to_vec();
    kept.sort_unstable();
    assert_eq!(staging, kept);
}

/// Needs a second drive, and checks nothing on a PC without one.
#[test]
fn staging_on_another_volume_ends_the_run() {
    let world = World::new();
    let own = world.folder.0.to_str().unwrap()[..1].to_uppercase();
    let drives = ('C'..='Z').map(|letter| format!(r"{letter}:\"));
    let mut others = drives.filter(|drive| !drive.starts_with(&own));
    let Some(drive) = others.find(|drive| {
        // Not a drive of the network, which the settings refuse.
        let real = fs::canonicalize(drive).unwrap_or_default();
        real.to_str() == Some(&format!(r"\\?\{drive}"))
    }) else {
        return;
    };
    let server = Server::new(vec![]);
    let summary = world.receive(&server, Path::new(&drive), &|_| Ok(()));
    assert_eq!(summary.failed, Some("STAGING_OTHER_VOLUME"));
    assert_eq!(server.connections(), 0);
}

/// Runs the first test of this file again, with a proxy in the environment that no one serves.
#[test]
fn a_proxy_in_the_environment_changes_nothing() {
    let mut child = Command::new(std::env::current_exe().unwrap());
    child.args([
        "--exact",
        "a_report_becomes_a_note_and_is_acknowledged_behind_it",
    ]);
    for name in ["ALL_PROXY", "HTTPS_PROXY", "HTTP_PROXY"] {
        child.env(name, "http://127.0.0.1:1");
    }
    child.env_remove("NO_PROXY");
    let output = child.output().unwrap();
    let text = String::from_utf8_lossy(&output.stdout);
    assert!(output.status.success(), "{text}");
    assert!(text.contains("1 passed"), "{text}");
}
