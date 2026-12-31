//! Calls the receiver module by the schedule, one run at a time.

use super::schedule::Schedule;
use super::settings::{Settings, SettingsStore, Tokens, problems, with_config};

use std::panic::{AssertUnwindSafe, catch_unwind};
use std::sync::{Condvar, Mutex, MutexGuard};
use std::time::{Duration, Instant, SystemTime};
use vault_receiver::config::{Ready, check_config};
use vault_receiver::run::Summary;

/// A wait does not count the sleep of the PC, so it is short.
const LOOK: Duration = Duration::from_secs(30);

pub struct Receiver {
    settings: SettingsStore,
    /// Held while the screen saves and while a person is asked, so that there is one question at a
    /// time.
    pub(super) asking: Mutex<()>,
    /// Reads the tokens from their store. Only a run or a look at the settings calls it.
    tokens: Box<dyn Fn() -> Tokens + Send + Sync>,
    /// The run of the module, or that of a test.
    run: Box<dyn Fn(&Ready) -> Summary + Send + Sync>,
    state: Mutex<State>,
    woken: Condvar,
}

#[derive(Default)]
struct State {
    schedule: Schedule,
    running: bool,
    asked: bool,
    woken: bool,
    last: Option<Last>,
}

/// The last run since the app started. It holds counts and codes only.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Last {
    pub ended: SystemTime,
    pub summary: Summary,
}

pub struct Status {
    pub running: bool,
    /// How long until the next run, or `None` while the app does not receive. A switch that goes
    /// off during a run shows here once the run has ended.
    pub next: Option<Duration>,
    pub last: Option<Last>,
}

impl Receiver {
    pub fn new(
        settings: SettingsStore,
        tokens: impl Fn() -> Tokens + Send + Sync + 'static,
        run: impl Fn(&Ready) -> Summary + Send + Sync + 'static,
    ) -> Self {
        Receiver {
            settings,
            asking: Mutex::default(),
            tokens: Box::new(tokens),
            run: Box::new(run),
            state: Mutex::default(),
            woken: Condvar::new(),
        }
    }

    pub fn settings(&self) -> &SettingsStore {
        &self.settings
    }

    /// The tokens of this moment. The caller must not keep them.
    pub fn tokens(&self) -> Tokens {
        (self.tokens)()
    }

    /// Receives for as long as the app lives. Only one thread calls it, so no two runs overlap.
    /// `looked` follows every look at the settings, and so every run.
    pub fn work(&self, looked: impl Fn()) -> ! {
        loop {
            self.step(Instant::now());
            // A fault there must not end the schedule.
            let _ = catch_unwind(AssertUnwindSafe(&looked));
            self.wait(Instant::now);
        }
    }

    /// Looks at the settings of this moment and runs once if it is time.
    pub fn step(&self, now: Instant) {
        let found = self.ready();
        let mut state = self.state();
        let asked = std::mem::take(&mut state.asked);
        if !state.schedule.start(now, found.is_some(), asked) {
            return;
        }
        state.running = true;
        drop(state);

        let run = found.and_then(|(settings, tokens)| {
            catch_unwind(AssertUnwindSafe(|| {
                with_config(&settings, &tokens, |config| {
                    check_config(config).ok().map(|ready| (self.run)(&ready))
                })
            }))
            .unwrap_or(None)
        });
        // The settings were good a moment ago, or the module has a fault. The schedule goes on.
        let summary = run.unwrap_or_else(|| Summary {
            failed: Some("UNEXPECTED"),
            ..Summary::default()
        });
        let mut state = self.state();
        state.running = false;
        state.last = Some(Last {
            ended: SystemTime::now(),
            summary,
        });
    }

    /// Returns when it is time to look again: for the next run, or because something changed.
    /// While the app waits for its settings it looks every time, because a folder can come back.
    pub fn wait(&self, now: impl Fn() -> Instant) {
        let mut state = self.state();
        while !state.woken {
            let next = state.schedule.next(now());
            if next == Some(Duration::ZERO) {
                break;
            }
            let look = next.unwrap_or(LOOK).min(LOOK);
            let (found, _) = self
                .woken
                .wait_timeout(state, look)
                .unwrap_or_else(|error| error.into_inner());
            state = found;
            if next.is_none() {
                break;
            }
        }
        state.woken = false;
    }

    /// The settings or the tokens changed.
    pub fn wake(&self) {
        self.state().woken = true;
        self.woken.notify_one();
    }

    /// Asks for a run at once, or returns the code why there is none.
    pub fn receive_now(&self) -> Result<(), &'static str> {
        let ready = self.ready().is_some();
        let mut state = self.state();
        if state.running {
            return Err("ALREADY_RUNNING");
        }
        if !ready {
            return Err("NOT_READY");
        }
        state.asked = true;
        drop(state);
        self.wake();
        Ok(())
    }

    pub fn status(&self) -> Status {
        let state = self.state();
        Status {
            running: state.running,
            next: state.schedule.next(Instant::now()),
            last: state.last.clone(),
        }
    }

    /// What a run needs, when the switches are on and nothing is wrong.
    fn ready(&self) -> Option<(Settings, Tokens)> {
        let settings = self.settings.load().ok()??;
        if !settings.receiver || !settings.queue {
            return None;
        }
        let tokens = self.tokens();
        problems(&settings, &tokens)
            .is_empty()
            .then_some((settings, tokens))
    }

    fn state(&self) -> MutexGuard<'_, State> {
        self.state.lock().unwrap_or_else(|error| error.into_inner())
    }
}
