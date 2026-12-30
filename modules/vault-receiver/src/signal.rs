//! Tells the collector how a run and a backup ended.
//!
//! Alerts of another system read these gauges, so their names and values stay as they are. The two
//! outcomes are no one scale: 1 is good for a run, 0 is good for a backup.

use crate::gateway::{Client, LIMIT};
use serde_json::{Value, json};
use std::fs;
use std::path::Path;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const LAST_SUCCESS: &str = "blog_receiver_last_success_timestamp_seconds";
const LAST_OUTCOME: &str = "blog_receiver_last_outcome";
const BACKUP: [&str; 3] = [
    "blog_receiver_backup_stalled_notes",
    "blog_receiver_backup_last_run_timestamp_seconds",
    "blog_receiver_backup_last_outcome",
];

/// How a run ended.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Outcome {
    Done,
    /// Done, but a report stays in the queue with a code.
    DoneWithCodes,
    Failed,
}

/// The collector at one address.
pub struct Signals<'a> {
    pub client: &'a Client,
    /// The whole address, path included.
    pub address: &'a str,
    pub token: &'a str,
    /// The collector drops a signal with any other name.
    pub service: &'a str,
}

impl Signals<'_> {
    pub fn send_run(&self, outcome: Outcome, now: SystemTime) -> Result<(), &'static str> {
        let outcome = match outcome {
            Outcome::Done => 1.0,
            Outcome::DoneWithCodes => 0.0,
            Outcome::Failed => return self.send(&[(LAST_OUTCOME, -1.0)], now),
        };
        let time = since_1970(now).as_secs_f64();
        self.send(&[(LAST_SUCCESS, time), (LAST_OUTCOME, outcome)], now)
    }

    /// Sends what the last backup left in this file and deletes it. `false` means that nothing waits,
    /// or nothing that can be read.
    pub fn send_backup(&self, file: &Path, now: SystemTime) -> Result<bool, &'static str> {
        let Some(sent) = waiting(file) else {
            return Ok(false);
        };
        let gauges = [0, 1, 2].map(|i| (BACKUP[i], sent[i]));
        self.send(&gauges, now)?;
        // A backup can end meanwhile. What is newer, or cannot be read just now, still waits.
        // ponytail: a check just before the deletion, no lock. The signal of a backup that ends in
        // between is lost, and the next one brings its own.
        if waiting(file).is_some_and(|found| found[1] <= sent[1]) {
            // When another program holds it, the next run sends it once more.
            let _ = fs::remove_file(file);
        }
        Ok(true)
    }

    fn send(&self, gauges: &[(&str, f64)], now: SystemTime) -> Result<(), &'static str> {
        let nanos = since_1970(now).as_nanos().to_string();
        let metric = |(name, number): &(&str, f64)| {
            let points = json!([{ "timeUnixNano": nanos, "asDouble": number }]);
            json!({ "name": name, "gauge": { "dataPoints": points } })
        };
        let metrics: Vec<Value> = gauges.iter().map(metric).collect();
        let service = json!({ "key": "service.name", "value": { "stringValue": self.service } });
        let body = json!({ "resourceMetrics": [{
            "resource": { "attributes": [service] },
            "scopeMetrics": [{ "scope": { "name": self.service }, "metrics": metrics }],
        }] });
        let answer = self
            .client
            .send(self.address, self.token, Some(&body), LIMIT)?;
        match answer.status {
            200..=299 => Ok(()),
            401 | 403 => Err("AUTH"),
            _ => Err("UNEXPECTED_STATUS"),
        }
    }
}

/// The three gauges in their order.
fn waiting(file: &Path) -> Option<[f64; 3]> {
    let gauges: Value = serde_json::from_slice(&fs::read(file).ok()?).ok()?;
    let [stalled, last_run, outcome] = BACKUP.map(|name| gauges[name].as_f64());
    Some([stalled?, last_run?, outcome?])
}

fn since_1970(time: SystemTime) -> Duration {
    time.duration_since(UNIX_EPOCH).unwrap_or_default()
}
