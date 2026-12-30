//! One report after the other goes into a temporary Vault.

mod common;

use common::Folder;
use serde_json::{Value, json};
use std::cell::Cell;
use std::collections::BTreeMap;
use std::fs;
use std::os::windows::fs::symlink_file;
use std::path::{Path, PathBuf};
use vault_receiver::note::{Bundle, Run, read_block, sha256};
use vault_receiver::place::{Done, Places, Report, Step};

const BUNDLE: Bundle = Bundle {
    folder: "R-Synthetic",
    research_id: "synthetic",
    title: "합성 묶음",
};
const FIRST: &str = "it-20261224-0700-am";
const SECOND: &str = "it-20261224-0700-am-r2";
const TEXT: &str = "### 기사\n출처: https://example.com/a\n\n본문\n";
const LATER: &str = "### 기사\n출처: https://example.com/a\n\n고친 본문\n";
const MORE: &str = "### 다른 기사\n출처: https://example.com/b\n";
const DOC: &str = "https://docs.google.com/document/d/doc-1";

/// A Vault with one bundle, and the folders of the receiver beside it.
struct Place(Folder);

impl Place {
    fn new(bundle: &str) -> Self {
        let folder = Folder::new();
        for name in ["staging", "state"] {
            fs::create_dir(folder.file(name)).unwrap();
        }
        fs::create_dir_all(folder.file(&format!("vault/30_PARA/33_Resources/{bundle}"))).unwrap();
        Self(folder)
    }

    fn step(
        &self,
        run_id: &str,
        content: &str,
        after: &dyn Fn(Step) -> Result<(), &'static str>,
    ) -> Result<Done, &'static str> {
        let item = item(run_id, content);
        let report = Report::read(&item, &[BUNDLE])?;
        self.places("2026-12-25", after).place(&report)
    }

    fn places<'a>(
        &'a self,
        today: &'a str,
        after: &'a dyn Fn(Step) -> Result<(), &'static str>,
    ) -> Owned<'a> {
        Owned {
            vault: self.0.file("vault"),
            staging: self.0.file("staging"),
            state: self.0.file("state"),
            today,
            after,
        }
    }

    fn place(&self, run_id: &str, content: &str) -> Result<Done, &'static str> {
        let done = self.step(run_id, content, &|_| Ok(()));
        assert_eq!(files(&self.0.file("staging")).len(), 0);
        done
    }

    fn note_file(&self) -> PathBuf {
        let path = Run::parse(FIRST).unwrap().note_path(BUNDLE.folder);
        self.0.file("vault").join(path)
    }

    fn note(&self) -> String {
        fs::read_to_string(self.note_file()).unwrap()
    }

    fn record_file(&self, run_id: &str) -> PathBuf {
        self.0
            .file("state")
            .join("rounds")
            .join(format!("{run_id}.json"))
    }

    fn record(&self, run_id: &str) -> Value {
        serde_json::from_str(&fs::read_to_string(self.record_file(run_id)).unwrap()).unwrap()
    }

    /// Every file of the Vault with its text.
    fn vault(&self) -> BTreeMap<PathBuf, Vec<u8>> {
        files(&self.0.file("vault"))
    }

    /// The report is refused with this code, and the Vault stays as it is.
    fn refuses(&self, run_id: &str, content: &str, code: &'static str) {
        let before = self.vault();
        assert_eq!(self.place(run_id, content), Err(code));
        assert_eq!(self.vault(), before, "{code}");
    }
}

struct Owned<'a> {
    vault: PathBuf,
    staging: PathBuf,
    state: PathBuf,
    today: &'a str,
    after: &'a dyn Fn(Step) -> Result<(), &'static str>,
}

impl Owned<'_> {
    fn place(&self, report: &Report) -> Result<Done, &'static str> {
        Places {
            vault: &self.vault,
            staging: &self.staging,
            state: &self.state,
            today: self.today,
            after: self.after,
        }
        .place(report)
    }
}

fn files(folder: &Path) -> BTreeMap<PathBuf, Vec<u8>> {
    let mut found = BTreeMap::new();
    for entry in fs::read_dir(folder).unwrap() {
        let path = entry.unwrap().path();
        if path.is_dir() {
            found.extend(files(&path));
        } else {
            let bytes = fs::read(&path).unwrap();
            found.insert(path, bytes);
        }
    }
    found
}

fn item(run_id: &str, content: &str) -> Value {
    json!({
        "id": "0a1b2c3d-0000-4000-8000-000000000001",
        "run_id": run_id,
        "bundle": BUNDLE.folder,
        "doc_id": "doc-1",
        "doc_modified": "2026-12-24T07:00:00.000Z",
        "source_url": DOC,
        "sha256": sha256(content),
        "content": content,
        "received_at": "x",
    })
}

#[test]
fn every_step_of_the_vectors_gives_the_note_and_the_record() {
    let vectors: Value =
        serde_json::from_str(include_str!("data/note-output-v1.vectors.json")).unwrap();
    let text = |value: &Value, key: &str| value[key].as_str().unwrap().to_owned();
    let folder = text(&vectors, "bundle");
    let research = &vectors["research"];
    let (research_id, title) = (text(research, "research_id"), text(research, "title"));
    let bundle = Bundle {
        folder: &folder,
        research_id: &research_id,
        title: &title,
    };
    for case in vectors["cases"].as_array().unwrap() {
        let place = Place::new(&folder);
        for step in case["steps"].as_array().unwrap() {
            let expected = &step["expected"];
            let run_id = text(step, "run_id");
            let mut item = item(&run_id, &text(step, "content"));
            item["bundle"] = json!(folder);
            item["doc_modified"] = step["doc_modified"].clone();
            item["source_url"] = vectors["source_url"].clone();
            let url = text(&vectors, "source_url");
            item["doc_id"] = json!(url.rsplit('/').next().unwrap());
            let report = Report::read(&item, std::slice::from_ref(&bundle)).unwrap();
            let today = text(step, "today");
            let done = place.places(&today, &|_| Ok(())).place(&report).unwrap();
            assert_eq!(
                format!("{done:?}").to_lowercase(),
                text(expected, "outcome")
            );
            let note = place.0.file("vault").join(text(expected, "path"));
            assert_eq!(fs::read_to_string(note).unwrap(), text(expected, "note"));
            let record = &expected["record"];
            let current = &record["current"];
            let expected = format!(
                "{{\"round\":{},\"path\":{},\"current\":{{\"revision\":{},\"sha256\":{},\"block_sha256\":{}}},\"pending\":null}}\n",
                record["round"],
                record["path"],
                current["revision"],
                current["sha256"],
                current["block_sha256"],
            );
            assert_eq!(record["pending"], Value::Null);
            assert_eq!(
                fs::read_to_string(place.record_file(&run_id)).unwrap(),
                expected
            );
        }
    }
}

#[test]
fn an_item_of_another_form_is_refused() {
    let read = |item: &Value| Report::read(item, &[BUNDLE]).err();
    assert_eq!(read(&item(FIRST, TEXT)), None);
    let with = |key: &str, value: Value| {
        let mut item = item(FIRST, TEXT);
        item[key] = value;
        read(&item)
    };
    for time in [
        "2026-12-24T07:00:00Z",
        "2024-02-29T23:59:59.1Z",
        "2026-12-24T07:00:00.12Z",
    ] {
        assert_eq!(with("doc_modified", json!(time)), None, "{time}");
    }
    for (key, values) in [
        (
            "id",
            vec![
                "",
                "0A1B2C3D-0000-4000-8000-000000000001",
                "0a1b2c3d00004000800000000000000001",
                "0a1b2c3d-0000-4000-8000-00000000000g",
            ],
        ),
        (
            "run_id",
            vec![
                "",
                "it-20261224-0700-am/../x",
                r"it-20261224-0700-am\x",
                "it-20261224-0700-am:x",
                "..",
                "it-20261324-0700-am",
            ],
        ),
        ("doc_id", vec!["", "a/b", "문서", "doc-2"]),
        (
            "doc_modified",
            vec![
                "",
                "2026-12-24",
                "2026-12-24T07:00:00",
                "2026-12-24T07:00:00+09:00",
                "2026-12-24 07:00:00Z",
                "2026-02-30T07:00:00Z",
                "2026-12-24T24:00:00Z",
                "2026-12-24T07:60:00Z",
                "2026-12-24T07:00:60Z",
                "2026-12-24T07:00:00.Z",
                "2026-12-24T07:00:00.1234Z",
                "2026-12-24T07:00:00Z\n- x",
                "2026-12-24T07:00:00z",
            ],
        ),
        (
            "source_url",
            vec![
                "",
                "https://docs.google.com/document/d/doc-2",
                "https://docs.google.com/document/d/doc-1>) x",
                "http://docs.google.com/document/d/doc-1",
            ],
        ),
    ] {
        for value in values {
            assert_eq!(
                with(key, json!(value)),
                Some("INVALID_EXPORT"),
                "{key} {value:?}"
            );
        }
        assert_eq!(with(key, Value::Null), Some("INVALID_EXPORT"), "{key}");
        assert_eq!(with(key, json!(1)), Some("INVALID_EXPORT"), "{key}");
    }
    for value in [json!("other"), json!("r-synthetic"), json!(1), Value::Null] {
        assert_eq!(with("bundle", value), Some("UNKNOWN_BUNDLE"));
    }
    for (key, value) in [
        ("sha256", json!("0")),
        ("sha256", Value::Null),
        ("content", json!("x")),
        ("content", Value::Null),
    ] {
        assert_eq!(with(key, value), Some("HASH_MISMATCH"));
    }
    for item in [Value::Null, json!([]), json!("x"), json!({})] {
        assert_eq!(read(&item), Some("INVALID_EXPORT"));
    }
}

#[test]
fn a_changed_report_keeps_what_a_person_wrote() {
    let place = Place::new(BUNDLE.folder);
    assert_eq!(place.place(FIRST, TEXT), Ok(Done::Placed));
    fs::write(place.note_file(), place.note() + "\n내가 쓴 글\n").unwrap();
    assert_eq!(place.place(FIRST, TEXT), Ok(Done::Same));
    assert_eq!(place.place(FIRST, LATER), Ok(Done::Updated));
    let note = place.note();
    assert!(note.ends_with("\n내가 쓴 글\n") && note.contains("고친 본문"));
    assert!(note.contains("- 판: 2\n") && note.contains("- 정정: "));
    assert_eq!(place.place(SECOND, MORE), Ok(Done::Added));
    assert_eq!(place.place(SECOND, MORE), Ok(Done::Same));
    assert!(place.note().ends_with("\n내가 쓴 글\n"));
    assert_eq!(place.vault().len(), 1);
}

#[test]
fn what_a_person_removed_is_not_made_again() {
    let place = Place::new(BUNDLE.folder);
    place.place(FIRST, TEXT).unwrap();
    place.place(SECOND, MORE).unwrap();
    let note = place.note();
    let block = read_block(&note, 2).unwrap();
    fs::write(place.note_file(), note.replace(block, "")).unwrap();
    let before = place.vault();
    assert_eq!(place.place(SECOND, MORE), Ok(Done::Absent));
    assert_eq!(place.place(SECOND, LATER), Ok(Done::Absent));
    assert_eq!(place.vault(), before);
    fs::remove_file(place.note_file()).unwrap();
    for run in [FIRST, SECOND, "it-20261224-0700-am-r3"] {
        assert_eq!(place.place(run, LATER), Ok(Done::Absent));
    }
    assert_eq!(place.vault().len(), 0);
}

#[test]
fn a_repeated_run_waits_for_the_first_one() {
    let place = Place::new(BUNDLE.folder);
    place.refuses(SECOND, MORE, "FIRST_RUN_MISSING");
    // The first run stopped before its note was there.
    let stopped = place.step(FIRST, TEXT, &|_| Err("STOP"));
    assert_eq!(stopped, Err("STOP"));
    place.refuses(SECOND, MORE, "FIRST_RUN_MISSING");
    assert_eq!(place.place(FIRST, TEXT), Ok(Done::Placed));
    assert_eq!(place.place(SECOND, MORE), Ok(Done::Added));
}

#[test]
fn a_folder_that_is_not_the_one_of_the_bundle() {
    let place = Place::new("other");
    place.refuses(FIRST, TEXT, "BUNDLE_MISSING");
    // Windows finds a folder in any letter case.
    let place = Place::new("r-synthetic");
    place.refuses(FIRST, TEXT, "UNSAFE_PATH");
    let place = Place::new(BUNDLE.folder);
    fs::create_dir(place.0.file("elsewhere")).unwrap();
    place.0.junction(
        "vault/30_PARA/33_Resources/R-Synthetic/reports",
        "elsewhere",
    );
    place.refuses(FIRST, TEXT, "UNSAFE_PATH");
    assert_eq!(files(&place.0.file("elsewhere")).len(), 0);
    assert!(!place.record_file(FIRST).exists());
}

/// Else a report would count as one whose note a person removed, and leave the queue.
#[test]
fn a_note_behind_a_link_is_not_a_removed_one() {
    let place = Place::new(BUNDLE.folder);
    place.place(FIRST, TEXT).unwrap();
    let reports = "vault/30_PARA/33_Resources/R-Synthetic/reports";
    fs::rename(place.0.file(reports), place.0.file("moved")).unwrap();
    place.0.junction(reports, "moved");
    for (run, text) in [(FIRST, TEXT), (FIRST, LATER), (SECOND, MORE)] {
        place.refuses(run, text, "UNSAFE_PATH");
    }
    // The disk behind the link is away.
    fs::rename(place.0.file("moved"), place.0.file("away")).unwrap();
    for (run, text) in [(FIRST, TEXT), (FIRST, LATER), (SECOND, MORE)] {
        let done = place.place(run, text);
        assert_eq!(done, Err("UNSAFE_PATH"), "{run}");
    }
    fs::remove_dir(place.0.file(reports)).unwrap();
    assert_eq!(place.place(FIRST, LATER), Ok(Done::Absent));
}

/// Windows lets only an administrator or a developer make such a link. The hosted checks do.
#[test]
fn a_note_that_is_a_dead_link_is_not_a_removed_one() {
    let place = Place::new(BUNDLE.folder);
    place.place(FIRST, TEXT).unwrap();
    fs::remove_file(place.note_file()).unwrap();
    if let Err(error) = symlink_file(place.0.file("gone"), place.note_file()) {
        const NO_RIGHT: i32 = 1314;
        assert_eq!(error.raw_os_error(), Some(NO_RIGHT));
        assert!(std::env::var_os("CI").is_none(), "not checked");
        return;
    }
    for run in [FIRST, SECOND] {
        assert_eq!(place.place(run, LATER), Err("UNSAFE_PATH"), "{run}");
    }
}

#[test]
fn a_foreign_file_with_the_name_of_the_note() {
    let place = Place::new(BUNDLE.folder);
    fs::create_dir_all(place.note_file().parent().unwrap()).unwrap();
    fs::write(place.note_file(), "남의 글").unwrap();
    place.refuses(FIRST, TEXT, "NOTE_EXISTS");
    place.refuses(SECOND, MORE, "BLOCK_CHANGED");
}

#[test]
fn a_record_that_does_not_fit() {
    let place = Place::new(BUNDLE.folder);
    place.place(FIRST, TEXT).unwrap();
    let record = place.record(FIRST);
    for (key, value) in [
        ("path", json!("x")),
        ("round", json!("IT-20261224-0700-am")),
    ] {
        let mut other = record.clone();
        other[key] = value;
        fs::write(place.record_file(FIRST), other.to_string()).unwrap();
        place.refuses(FIRST, LATER, "ROUND_MOVED");
        place.refuses(SECOND, MORE, "ROUND_MOVED");
    }
    let mut last = record.clone();
    last["current"]["revision"] = json!(u32::MAX);
    fs::write(place.record_file(FIRST), last.to_string()).unwrap();
    place.refuses(FIRST, LATER, "STATE_INVALID");
    for text in ["", "{", "[]", "\u{feff}{}"] {
        fs::write(place.record_file(FIRST), text).unwrap();
        place.refuses(FIRST, LATER, "STATE_INVALID");
    }
}

#[test]
fn a_note_that_a_person_changed() {
    let place = Place::new(BUNDLE.folder);
    place.place(FIRST, TEXT).unwrap();
    let note = place.note();
    let write = |text: &str| fs::write(place.note_file(), text).unwrap();
    for text in [
        note.replace("본문\n", "내 본문\n"),
        note.replace("<!-- sync:end -->", ""),
        note.replace("<!-- sync:end -->", "<!-- sync:end --><!-- sync:end -->"),
        String::new(),
    ] {
        write(&text);
        place.refuses(FIRST, LATER, "BLOCK_CHANGED");
    }
    write(&note.replace("<!-- sync:end -->", ""));
    place.refuses(SECOND, MORE, "BLOCK_CHANGED");
    write(&note.replace("updated:", "date:"));
    place.refuses(FIRST, LATER, "FRONTMATTER_CHANGED");
    place.refuses(SECOND, MORE, "FRONTMATTER_CHANGED");
    // A half pair of the repeated run is no missing block.
    write(&format!("{note}<!-- sync:end r2 -->"));
    place.refuses(SECOND, MORE, "BLOCK_CHANGED");
    fs::write(place.note_file(), b"\xff").unwrap();
    place.refuses(FIRST, LATER, "FILESYSTEM");
}

#[test]
fn a_note_without_a_record() {
    let place = Place::new(BUNDLE.folder);
    place.place(FIRST, TEXT).unwrap();
    let record = fs::read(place.record_file(FIRST)).unwrap();
    fs::remove_file(place.record_file(FIRST)).unwrap();
    // Not the bytes that this report gives, so it can be the note of someone else.
    place.refuses(FIRST, LATER, "NOTE_EXISTS");
    assert_eq!(place.place(FIRST, TEXT), Ok(Done::Same));
    assert_eq!(fs::read(place.record_file(FIRST)).unwrap(), record);
}

#[test]
fn a_file_that_appears_while_the_note_is_made() {
    let place = Place::new(BUNDLE.folder);
    let foreign = |step| {
        if step == Step::Pending {
            fs::write(place.note_file(), "남의 글").unwrap();
        }
        Ok(())
    };
    assert_eq!(place.step(FIRST, TEXT, &foreign), Err("NOTE_EXISTS"));
    assert_eq!(place.note(), "남의 글");
    place.refuses(FIRST, TEXT, "NOTE_EXISTS");
    fs::remove_file(place.note_file()).unwrap();
    place.place(FIRST, TEXT).unwrap();
    let edited = place.note() + "방금 쓴 글\n";
    let edit = |step| {
        if step == Step::Pending {
            fs::write(place.note_file(), &edited).unwrap();
        }
        Ok(())
    };
    assert_eq!(place.step(FIRST, LATER, &edit), Err("NOTE_BUSY"));
    assert_eq!(place.note(), edited);
    assert_eq!(files(&place.0.file("staging")).len(), 0);
    assert_eq!(place.place(FIRST, LATER), Ok(Done::Updated));
    assert!(place.note().ends_with("방금 쓴 글\n"));
}

#[test]
fn a_file_error_changes_nothing() {
    let place = Place::new(BUNDLE.folder);
    fs::remove_dir(place.0.file("staging")).unwrap();
    let before = place.vault();
    assert_eq!(place.step(FIRST, TEXT, &|_| Ok(())), Err("FILESYSTEM"));
    assert_eq!(place.vault(), before);
}

#[test]
fn a_stop_after_any_step_is_made_good() {
    for stop in [Step::Pending, Step::Note, Step::Current] {
        let place = Place::new(BUNDLE.folder);
        let straight = Place::new(BUNDLE.folder);
        for (run, text) in [
            (FIRST, TEXT),
            (FIRST, LATER),
            (SECOND, MORE),
            (SECOND, LATER),
        ] {
            let calls = Cell::new(0);
            let halt = |step| {
                calls.set(calls.get() + 1);
                if step == stop { Err("STOP") } else { Ok(()) }
            };
            assert_eq!(place.step(run, text, &halt), Err("STOP"));
            assert_eq!(calls.get(), stop as i32 + 1);
            let done = place.place(run, text).unwrap();
            assert_eq!(
                done == Done::Same,
                stop != Step::Pending,
                "{stop:?} {done:?}"
            );
            straight.place(run, text).unwrap();
            assert_eq!(place.note(), straight.note());
            assert_eq!(place.record(run), straight.record(run));
        }
        assert_eq!(place.vault().len(), 1);
    }
}

#[test]
fn a_block_without_items_is_made_again_when_the_rules_read_more() {
    let place = Place::new(BUNDLE.folder);
    place.place(FIRST, TEXT).unwrap();
    let note = place.note();
    let block = read_block(&note, 1).unwrap();
    let old = block.replace(
        "- 판: 1",
        "- 파싱 실패: 출처 줄은 있지만 읽은 항목이 없습니다\n- 판: 1",
    );
    fs::write(place.note_file(), note.replace(block, &old)).unwrap();
    let mut record = place.record(FIRST);
    record["current"]["block_sha256"] = json!(sha256(&old));
    fs::write(place.record_file(FIRST), record.to_string()).unwrap();
    assert_eq!(place.place(FIRST, TEXT), Ok(Done::Updated));
    assert_eq!(place.note(), note);
    assert_eq!(place.record(FIRST)["current"]["revision"], 1);
    assert_eq!(place.place(FIRST, TEXT), Ok(Done::Same));
}
