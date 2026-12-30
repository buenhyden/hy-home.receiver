//! When the next run starts. It only decides; the receiver starts it.

use std::time::{Duration, Instant};

const EVERY: Duration = Duration::from_secs(15 * 60);

/// An [`Instant`] does not follow the clock of the PC, and on Windows it counts the sleep.
#[derive(Default)]
pub struct Schedule {
    ready: bool,
    started: Option<Instant>,
}

impl Schedule {
    /// Whether a run starts now, which it then counts from. It does when the app has just become
    /// ready, when a person asks for it, and 15 minutes behind the start of the last one.
    pub fn start(&mut self, now: Instant, ready: bool, asked: bool) -> bool {
        let start = ready && (asked || !self.ready || self.next(now) == Some(Duration::ZERO));
        self.ready = ready;
        if start {
            self.started = Some(now);
        }
        start
    }

    /// How long until the next run, or `None` while the app is not ready.
    pub fn next(&self, now: Instant) -> Option<Duration> {
        let passed = self
            .started
            .map_or(EVERY, |started| now.saturating_duration_since(started));
        self.ready.then(|| EVERY.saturating_sub(passed))
    }
}
