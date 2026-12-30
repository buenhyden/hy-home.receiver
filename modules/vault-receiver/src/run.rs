//! One run: everything that waits in the queue goes into the Vault.

use crate::config::Ready;
use crate::gateway::{Gateway, RETRY_DELAYS};
use crate::lock::Lock;
use crate::note::{RESOURCES, Run};
use crate::place::{Done, Places, Report, Step};
use crate::signal::{Outcome, Signals};
use serde::Serialize;
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::ffi::OsString;
use std::fs::{self, OpenOptions};
use std::io::{self, Write};
use std::path::Path;
use std::time::{Duration, SystemTime};
use time::{OffsetDateTime, UtcOffset};

/// What a test replaces.
pub struct Options<'a> {
    pub now: &'a dyn Fn() -> SystemTime,
    pub delays: [Duration; 2],
    /// How many bytes of repeated runs may wait in memory for their first runs.
    pub held: usize,
    /// Called behind each step of a note. An error stops there.
    pub after: &'a dyn Fn(Step) -> Result<(), &'static str>,
}

impl Default for Options<'_> {
    fn default() -> Self {
        Self {
            now: &SystemTime::now,
            delays: RETRY_DELAYS,
            held: 64 * 1024 * 1024,
            after: &|_| Ok(()),
        }
    }
}

/// How many reports ended how. It holds no ID, address, path, title or text.
#[derive(Debug, Default, PartialEq, Eq, Serialize)]
pub struct Counts {
    pub placed: u32,
    pub added: u32,
    pub updated: u32,
    pub same: u32,
    pub absent: u32,
    pub acked: u32,
    /// A newer version came while the note was written. It follows with the next run.
    pub replaced: u32,
    /// Why reports stay in the queue.
    pub codes: BTreeMap<&'static str, u32>,
}

#[derive(Debug, Default, PartialEq, Eq)]
pub struct Summary {
    pub counts: Counts,
    /// The code that ended the run early.
    pub failed: Option<&'static str>,
    /// A line could not be written to the log.
    pub log_failed: bool,
}

/// Receives once. The app keeps the summary, and the log and the signals repeat it.
pub fn run(ready: &Ready, options: &Options) -> Summary {
    let config = &ready.config;
    let mut counts = Counts::default();
    let failed = receive(ready, options, &mut counts).err();
    let mut summary = Summary {
        counts,
        failed,
        log_failed: false,
    };

    let mut log = |mut line: Value| {
        summary.log_failed |= write_log(config.state, (options.now)(), &mut line).is_err();
    };
    let mut line = json!(summary.counts);
    line["status"] = json!("completed");
    if let Some(code) = failed {
        line["status"] = json!("run_failed");
        line["code"] = json!(code);
    }
    log(line);
    let Some(signal) = config.signal else {
        return summary;
    };
    let signals = Signals {
        client: &ready.client,
        address: &ready.signal_address,
        token: signal.token,
        service: signal.service,
    };
    // The run that holds the lock sends its own.
    if failed != Some("ALREADY_RUNNING") {
        let outcome = match failed {
            Some(_) => Outcome::Failed,
            None if summary.counts.codes.is_empty() => Outcome::Done,
            None => Outcome::DoneWithCodes,
        };
        if let Err(code) = signals.send_run(outcome, (options.now)()) {
            log(json!({"status": "signal_failed", "code": code}));
        }
    }
    if let Some(file) = config.backup_file {
        match signals.send_backup(file, (options.now)()) {
            Ok(false) => {}
            Ok(true) => log(json!({"status": "backup_signal_sent"})),
            Err(code) => log(json!({"status": "backup_signal_failed", "code": code})),
        }
    }
    summary
}

/// Everything under the lock. An error ends the run.
fn receive(ready: &Ready, options: &Options, counts: &mut Counts) -> Result<(), &'static str> {
    let config = &ready.config;
    let resources = config.vault.join(RESOURCES);
    let _lock = Lock::acquire(&resources)?;
    for folder in [config.staging, config.state] {
        fs::create_dir_all(folder).or(Err("FILESYSTEM"))?;
    }
    // Only inside one volume is a rename one step.
    if volume(config.staging)? != volume(&resources)? {
        return Err("STAGING_OTHER_VOLUME");
    }
    remove_parts(config.staging);

    let korea = UtcOffset::from_hms(9, 0, 0).or(Err("FILESYSTEM"))?;
    let today = OffsetDateTime::from((options.now)()).to_offset(korea);
    let mut intake = Intake {
        places: Places {
            vault: config.vault,
            staging: config.staging,
            state: config.state,
            today: &today.date().to_string(),
            after: options.after,
        },
        gateway: Gateway {
            client: &ready.client,
            address: &ready.gateway,
            read_token: config.read_token,
            ack_token: config.ack_token,
            delays: options.delays,
        },
        ready,
        counts,
    };
    // A repeated run can stand in the list before the run whose note it needs.
    // Beyond the limit they stay in the queue, and the next run takes them.
    let mut repeated = Vec::new();
    let mut held = 0;
    let mut next = Some(0);
    while let Some(after) = next {
        let page = intake.gateway.list(after)?;
        for item in page.items {
            let run = item["run_id"].as_str().and_then(Run::parse);
            match run {
                Some(run) if run.repeat > 1 => {
                    let size = item.to_string().len();
                    if held + size <= options.held {
                        held += size;
                        repeated.push(item);
                    }
                }
                _ => intake.take(&item)?,
            }
        }
        next = page.next;
    }
    repeated.iter().try_for_each(|item| intake.take(item))
}

struct Intake<'a> {
    places: Places<'a>,
    gateway: Gateway<'a>,
    ready: &'a Ready<'a>,
    counts: &'a mut Counts,
}

impl Intake<'_> {
    /// One report. Only what the Gateway says about the acknowledgement can end the run.
    fn take(&mut self, item: &Value) -> Result<(), &'static str> {
        let report = Report::read(item, self.ready.config.bundles);
        let placed = report.and_then(|report| Ok((self.places.place(&report)?, report)));
        let (done, report) = match placed {
            Ok(placed) => placed,
            Err(code) => {
                self.stays(code);
                return Ok(());
            }
        };
        *match done {
            Done::Placed => &mut self.counts.placed,
            Done::Added => &mut self.counts.added,
            Done::Updated => &mut self.counts.updated,
            Done::Same => &mut self.counts.same,
            Done::Absent => &mut self.counts.absent,
        } += 1;
        // The note says so, and the report waits until its sources can be read.
        if done != Done::Absent && report.unread() {
            self.stays("PARSE_FAILED");
            return Ok(());
        }
        match self.gateway.ack(report.id, report.sha256) {
            Ok(()) => self.counts.acked += 1,
            Err("GONE") => self.counts.replaced += 1,
            Err(code) => return Err(code),
        }
        Ok(())
    }

    fn stays(&mut self, code: &'static str) {
        *self.counts.codes.entry(code).or_default() += 1;
    }
}

/// The drive of the real path. Links are refused in the settings, so no other volume is behind one.
fn volume(folder: &Path) -> Result<Option<OsString>, &'static str> {
    let real = fs::canonicalize(folder).or(Err("FILESYSTEM"))?;
    let drive = real.components().next();
    Ok(drive.map(|drive| drive.as_os_str().to_owned()))
}

/// Removes what a stopped run left. A file that another program holds waits for the next run.
fn remove_parts(staging: &Path) {
    let is_part = |name: &str| {
        let id = name.strip_suffix(".part").unwrap_or_default();
        id.len() == 36
            && id
                .bytes()
                .all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f' | b'-'))
    };
    for entry in fs::read_dir(staging).into_iter().flatten().flatten() {
        if entry.file_name().to_str().is_some_and(is_part) {
            let _ = fs::remove_file(entry.path());
        }
    }
}

const KEPT: Duration = Duration::from_secs(14 * 24 * 60 * 60);

/// Adds one line to the log of the day and removes the logs that are too old.
fn write_log(state: &Path, now: SystemTime, line: &mut Value) -> io::Result<()> {
    let folder = state.join("logs");
    fs::create_dir_all(&folder)?;
    let is_log = |name: &str| {
        let day = name.strip_prefix("drive-receiver-");
        let day = day.and_then(|name| name.strip_suffix(".jsonl"));
        day.is_some_and(|day| day.len() == 8 && day.bytes().all(|b| b.is_ascii_digit()))
    };
    for entry in fs::read_dir(&folder)?.flatten() {
        let changed = entry.metadata().and_then(|found| found.modified());
        let age = changed.map(|changed| now.duration_since(changed));
        let old = age.is_ok_and(|age| age.is_ok_and(|age| age > KEPT));
        if old && entry.file_name().to_str().is_some_and(is_log) {
            let _ = fs::remove_file(entry.path());
        }
    }
    let now = OffsetDateTime::from(now);
    let (date, (hour, minute, second, milli)) = (now.date(), now.to_hms_milli());
    line["time"] = json!(format!(
        "{date}T{hour:02}:{minute:02}:{second:02}.{milli:03}Z"
    ));
    let day = date.to_string().replace('-', "");
    let mut file = OpenOptions::new()
        .create(true)
        .append(true)
        .open(folder.join(format!("drive-receiver-{day}.jsonl")))?;
    file.write_all(format!("{line}\n").as_bytes())
}
