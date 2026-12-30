//! Puts one report into the Vault.
//!
//! A small record for each run remembers what was written. `pending` is written before the note, so
//! a stop in between is told apart from an edit by a person, and a note that a person removed is
//! told apart from a new round.

use crate::note::{
    Bundle, Export, RESOURCES, Run, corrections_of, has_marks, insert_block, read_block,
    replace_block, sha256,
};
use crate::report::{render_report, short_day};
use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::fs::{self, File};
use std::io::{ErrorKind, Write};
use std::path::{Path, PathBuf};
use std::sync::LazyLock;
use uuid::Uuid;

const FILES: &str = "FILESYSTEM";

/// One item of the queue that passed every check.
pub struct Report<'a> {
    pub(crate) id: &'a str,
    run: Run,
    bundle: &'a Bundle<'a>,
    doc_modified: &'a str,
    source_url: &'a str,
    content: &'a str,
    pub(crate) sha256: &'a str,
}

impl<'a> Report<'a> {
    /// Reads an item with its content. Nothing of it reaches a path or a note unchecked.
    pub fn read(item: &'a Value, bundles: &'a [Bundle<'a>]) -> Result<Self, &'static str> {
        static ID: LazyLock<Regex> = LazyLock::new(|| {
            Regex::new(r"\A[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}\z").unwrap()
        });
        static DOC: LazyLock<Regex> =
            LazyLock::new(|| Regex::new(r"\A[A-Za-z0-9_-]{1,128}\z").unwrap());
        let text = |key: &str| item[key].as_str();
        let form = || {
            let run = Run::parse(text("run_id")?)?;
            let doc = text("doc_id").filter(|doc| DOC.is_match(doc))?;
            let address = format!("https://docs.google.com/document/d/{doc}");
            let source_url = text("source_url").filter(|url| *url == address)?;
            let doc_modified = text("doc_modified").filter(|time| is_utc_time(time))?;
            let id = text("id").filter(|id| ID.is_match(id))?;
            Some((id, run, source_url, doc_modified))
        };
        let (id, run, source_url, doc_modified) = form().ok_or("INVALID_EXPORT")?;
        let bundle = text("bundle")
            .and_then(|name| bundles.iter().find(|bundle| bundle.folder == name))
            .ok_or("UNKNOWN_BUNDLE")?;
        let (content, hash) = text("content")
            .zip(text("sha256"))
            .filter(|(content, hash)| sha256(content) == *hash)
            .ok_or("HASH_MISMATCH")?;
        Ok(Self {
            id,
            run,
            bundle,
            doc_modified,
            source_url,
            content,
            sha256: hash,
        })
    }

    /// It names sources, and not one of its items could be read.
    pub(crate) fn unread(&self) -> bool {
        render_report(self.content, &self.run.round, self.run.repeat).failed
    }
}

/// `YYYY-MM-DDThh:mm:ss[.f]Z` with one to three digits for the fraction, and a day that exists.
fn is_utc_time(text: &str) -> bool {
    static TIME: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(
            r"\A([0-9]{4})-([0-9]{2})-([0-9]{2})T(?:[01][0-9]|2[0-3])(?::[0-5][0-9]){2}(?:\.[0-9]{1,3})?Z\z",
        )
        .unwrap()
    });
    TIME.captures(text)
        .is_some_and(|c| short_day(&format!("{}{}{}", &c[1], &c[2], &c[3])).is_some())
}

/// What was done with a report.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Done {
    Placed,
    Added,
    Updated,
    Same,
    /// A person removed what was written once.
    Absent,
}

/// The steps of one change, for a test that stops behind one of them.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Step {
    Pending,
    Note,
    Current,
}

/// Where the notes, the temporary files and the records are.
pub struct Places<'a> {
    pub vault: &'a Path,
    /// On the volume of the Vault.
    pub staging: &'a Path,
    pub state: &'a Path,
    /// `YYYY-MM-DD`
    pub today: &'a str,
    /// Called behind each step. An error stops there.
    pub after: &'a dyn Fn(Step) -> Result<(), &'static str>,
}

#[derive(Clone, PartialEq, Serialize, Deserialize)]
struct Version {
    revision: u32,
    sha256: String,
    block_sha256: String,
}

#[derive(Serialize, Deserialize)]
struct Record {
    round: String,
    path: String,
    current: Option<Version>,
    pending: Option<Version>,
}

/// One report on its way, with the names that every step needs.
struct Job<'a> {
    places: &'a Places<'a>,
    report: &'a Report<'a>,
    export: Export<'a>,
    path: String,
    target: PathBuf,
}

impl Places<'_> {
    /// Decides what a report asks for and does it. The caller holds the lock.
    ///
    /// A report whose sources could not be read is placed too, and its note says so. The caller has to
    /// keep it in the queue.
    pub fn place(&self, report: &Report) -> Result<Done, &'static str> {
        let path = report.run.note_path(report.bundle.folder);
        Job {
            places: self,
            report,
            export: Export {
                run: &report.run,
                doc_modified: report.doc_modified,
                source_url: report.source_url,
                content: report.content,
            },
            target: self.vault.join(&path),
            path,
        }
        .place()
    }
}

impl Job<'_> {
    fn place(&self) -> Result<Done, &'static str> {
        let run = &self.report.run;
        let addition = run.repeat > 1;
        let first = match addition {
            true => self.record(&run.round)?,
            false => None,
        };
        let state = self.record(&run.run_id)?;
        let written =
            |record: &Option<Record>| record.as_ref().is_some_and(|r| r.current.is_some());
        // A new bundle needs its root note first, which a person makes.
        let bundle = self
            .places
            .vault
            .join(RESOURCES)
            .join(self.report.bundle.folder);
        if !bundle.try_exists().or(Err(FILES))? {
            return Err("BUNDLE_MISSING");
        }
        // Behind a link whose disk is away, a note would look removed.
        self.folder(false)?;
        let Some(note) = read(&self.target)? else {
            match fs::symlink_metadata(&self.target) {
                Err(error) if error.kind() == ErrorKind::NotFound => {}
                Err(_) => return Err(FILES),
                Ok(_) => return Err("UNSAFE_PATH"),
            }
            if written(&state) || written(&first) {
                return Ok(Done::Absent);
            }
            if addition {
                return Err("FIRST_RUN_MISSING");
            }
            self.create()?;
            return Ok(Done::Placed);
        };
        if addition && !has_marks(&note, run.repeat) {
            if written(&state) {
                return Ok(Done::Absent);
            }
            read_block(&note, 1).ok_or("BLOCK_CHANGED")?;
            let block = self.export.block(1, &[]);
            self.rewrite(&note, None, 1, &block, insert_block)?;
            return Ok(Done::Added);
        }

        let foreign = !addition && !written(&state);
        let old = read_block(&note, run.repeat).ok_or(match foreign {
            true => "NOTE_EXISTS",
            false => "BLOCK_CHANGED",
        })?;
        let settled = state.as_ref().is_some_and(|r| r.pending.is_none());
        let current = self.standing(old, state)?;
        if current.sha256 != self.report.sha256 {
            let revision = current.revision.checked_add(1).ok_or("STATE_INVALID")?;
            let mut corrections = corrections_of(old);
            corrections.push(self.export.correction_line(revision));
            let block = self.export.block(revision, &corrections);
            self.rewrite(&note, Some(current), revision, &block, replace_block)?;
            return Ok(Done::Updated);
        }
        // Written when no item could be read. The rules may read more now. The text from Drive is
        // the same, and so are its revision and its corrections.
        if old.contains("\n- 파싱 실패: ") {
            let block = self.export.block(current.revision, &corrections_of(old));
            if block != old {
                let revision = current.revision;
                self.rewrite(&note, Some(current), revision, &block, replace_block)?;
                return Ok(Done::Updated);
            }
        }
        if !settled {
            self.save(Some(current), None)?;
        }
        Ok(Done::Same)
    }

    /// The version that stands in the note, or an error when the block is not ours.
    fn standing(&self, old: &str, state: Option<Record>) -> Result<Version, &'static str> {
        let block_sha256 = sha256(old);
        if let Some(record) = state {
            return [record.current, record.pending]
                .into_iter()
                .flatten()
                .find(|version| version.block_sha256 == block_sha256)
                .ok_or("BLOCK_CHANGED");
        }
        // Without a record, only a block that is byte for byte what this report gives is ours.
        static REVISION: LazyLock<Regex> =
            LazyLock::new(|| Regex::new(r"(?m)^- 판: ([0-9]{1,6})$").unwrap());
        REVISION
            .captures(old)
            .and_then(|c| c[1].parse().ok())
            .filter(|&revision| {
                revision > 0 && self.export.block(revision, &corrections_of(old)) == old
            })
            .map(|revision| self.version(revision, old))
            .ok_or("NOTE_EXISTS")
    }

    fn version(&self, revision: u32, block: &str) -> Version {
        Version {
            revision,
            sha256: self.report.sha256.to_owned(),
            block_sha256: sha256(block),
        }
    }

    fn create(&self) -> Result<(), &'static str> {
        let block = self.export.block(1, &[]);
        let note = self
            .export
            .note(self.report.bundle, &block, self.places.today);
        self.folder(true)?;
        self.save(None, Some(self.version(1, &block)))?;
        (self.places.after)(Step::Pending)?;
        self.publish(&note, |part| {
            // Unlike a rename, a link never replaces a name that appeared in the meantime.
            fs::hard_link(part, &self.target).map_err(|error| match error.kind() {
                ErrorKind::AlreadyExists => "NOTE_EXISTS",
                _ => FILES,
            })
        })?;
        (self.places.after)(Step::Note)?;
        self.save(Some(self.version(1, &block)), None)?;
        (self.places.after)(Step::Current)
    }

    /// Writes the next version into the note. `current` is what stands in it until then.
    fn rewrite(
        &self,
        note: &str,
        current: Option<Version>,
        revision: u32,
        block: &str,
        change: fn(&str, &str, &str, u32) -> Option<String>,
    ) -> Result<(), &'static str> {
        let next = change(note, block, self.places.today, self.report.run.repeat)
            .ok_or("FRONTMATTER_CHANGED")?;
        self.folder(true)?;
        self.save(current, Some(self.version(revision, block)))?;
        (self.places.after)(Step::Pending)?;
        self.publish(&next, |part| {
            // ponytail: a check just before the rename, no lock. An editor that saves in between
            // loses to it.
            if read(&self.target)?.as_deref() != Some(note) {
                return Err("NOTE_BUSY");
            }
            fs::rename(part, &self.target).or(Err(FILES))
        })?;
        (self.places.after)(Step::Note)?;
        self.save(Some(self.version(revision, block)), None)?;
        (self.places.after)(Step::Current)
    }

    /// Checks the folder of the note as far as it exists, and makes the rest when asked to. A link or
    /// another letter case below the bundles is refused.
    fn folder(&self, make: bool) -> Result<(), &'static str> {
        let mut folder = self.places.vault.join(RESOURCES);
        let mut real = fs::canonicalize(&folder).or(Err(FILES))?;
        let inside = self.path.strip_prefix(RESOURCES).unwrap_or(&self.path);
        let (inside, _) = inside.rsplit_once('/').ok_or(FILES)?;
        for name in inside.split('/').filter(|name| !name.is_empty()) {
            folder.push(name);
            real.push(name);
            // The entry itself, because a link can lead nowhere.
            match fs::symlink_metadata(&folder) {
                Err(error) if error.kind() == ErrorKind::NotFound => match make {
                    true => fs::create_dir(&folder).or(Err(FILES))?,
                    false => return Ok(()),
                },
                Err(_) => return Err(FILES),
                Ok(_) => {}
            }
            // As text, because paths compare without the difference that counts here.
            let found = fs::canonicalize(&folder).or(Err("UNSAFE_PATH"))?;
            if found.as_os_str() != real.as_os_str() {
                return Err("UNSAFE_PATH");
            }
        }
        Ok(())
    }

    /// Writes the text beside the Vault and lets `put` bring it in.
    fn publish(
        &self,
        text: &str,
        put: impl FnOnce(&Path) -> Result<(), &'static str>,
    ) -> Result<(), &'static str> {
        let part = self.places.staging.join(format!("{}.part", Uuid::new_v4()));
        let done = write(&part, text).and_then(|()| put(&part));
        // The next run removes what stays here.
        let _ = fs::remove_file(&part);
        done
    }

    fn record_file(&self, id: &str) -> PathBuf {
        self.places.state.join("rounds").join(format!("{id}.json"))
    }

    fn record(&self, id: &str) -> Result<Option<Record>, &'static str> {
        let file = self.record_file(id);
        let Some(bytes) = read_bytes(&file)? else {
            return Ok(None);
        };
        let record: Record = serde_json::from_slice(&bytes).or(Err("STATE_INVALID"))?;
        // Another letter case is the same file on Windows. Another bundle would make a second note.
        if record.round != id || record.path != self.path {
            return Err("ROUND_MOVED");
        }
        Ok(Some(record))
    }

    fn save(&self, current: Option<Version>, pending: Option<Version>) -> Result<(), &'static str> {
        let id = &self.report.run.run_id;
        let record = Record {
            round: id.clone(),
            path: self.path.clone(),
            current,
            pending,
        };
        let text = serde_json::to_string(&record).or(Err(FILES))? + "\n";
        let file = self.record_file(id);
        fs::create_dir_all(self.places.state.join("rounds")).or(Err(FILES))?;
        let part = file.with_extension("json.tmp");
        write(&part, &text)?;
        fs::rename(part, file).or(Err(FILES))
    }
}

/// The text of a file, or `None` when there is none.
fn read(file: &Path) -> Result<Option<String>, &'static str> {
    read_bytes(file)?
        .map(|bytes| String::from_utf8(bytes).or(Err(FILES)))
        .transpose()
}

fn read_bytes(file: &Path) -> Result<Option<Vec<u8>>, &'static str> {
    match fs::read(file) {
        Ok(bytes) => Ok(Some(bytes)),
        Err(error) if error.kind() == ErrorKind::NotFound => Ok(None),
        Err(_) => Err(FILES),
    }
}

fn write(file: &Path, text: &str) -> Result<(), &'static str> {
    File::create(file)
        .and_then(|mut file| {
            file.write_all(text.as_bytes())
                .and_then(|()| file.sync_all())
        })
        .or(Err(FILES))
}
