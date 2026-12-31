//! What the screen is told, and what it may save. No answer holds a token.

use super::receiver::Receiver;
use super::settings::{Settings, Token, leaves_records, problems, wiki_problems};
use serde::Serialize;
use std::sync::{Mutex, MutexGuard, TryLockError};
use std::time::UNIX_EPOCH;
use vault_receiver::config::server;
use vault_receiver::run::Counts;

#[derive(PartialEq, Serialize)]
pub struct Screen {
    pub settings: Settings,
    /// Why the settings of the file could not be read. The screen shows the defaults then.
    pub settings_error: Option<&'static str>,
    pub tokens: Present,
    pub problems: Vec<Reason>,
    /// Apart from the others, because they do not stop the receiver.
    pub wiki_problems: Vec<Reason>,
    pub running: bool,
    /// `None` while no run follows.
    pub next_seconds: Option<u64>,
    pub last: Option<LastRun>,
}

/// `set`, `missing`, or the code of the store.
#[derive(PartialEq, Serialize)]
pub struct Present {
    pub read: &'static str,
    pub ack: &'static str,
    pub signal: &'static str,
    pub wiki: &'static str,
    pub wiki_send: &'static str,
}

#[derive(PartialEq, Serialize)]
pub struct Reason {
    pub setting: &'static str,
    pub code: &'static str,
}

#[derive(PartialEq, Serialize)]
pub struct LastRun {
    pub ended_ms: u64,
    pub counts: Counts,
    pub failed: Option<&'static str>,
    pub log_failed: bool,
}

pub fn screen(receiver: &Receiver) -> Screen {
    let (settings, settings_error) = match receiver.settings().load() {
        Ok(found) => (found.unwrap_or_default(), None),
        Err(code) => (Settings::default(), Some(code)),
    };
    let tokens = receiver.tokens();
    let problems = problems(&settings, &tokens).into_iter();
    let of_the_wiki = wiki_problems(&settings, &tokens).into_iter();
    let status = receiver.status();
    // The schedule sees a switch that went off only when it looks again.
    let on = settings.receiver && settings.queue;
    Screen {
        settings_error,
        tokens: Present {
            read: present(&tokens.read),
            ack: present(&tokens.ack),
            signal: present(&tokens.signal),
            wiki: present(&tokens.wiki),
            wiki_send: present(&tokens.wiki_send),
        },
        problems: problems
            .map(|problem| Reason {
                setting: problem.setting,
                code: problem.code,
            })
            .collect(),
        wiki_problems: of_the_wiki
            .map(|problem| Reason {
                setting: problem.setting,
                code: problem.code,
            })
            .collect(),
        running: status.running,
        next_seconds: status.next.filter(|_| on).map(|next| next.as_secs()),
        last: status.last.map(|last| LastRun {
            ended_ms: last
                .ended
                .duration_since(UNIX_EPOCH)
                .map_or(0, |time| time.as_millis() as u64),
            counts: last.summary.counts,
            failed: last.summary.failed,
            log_failed: last.summary.log_failed,
        }),
        settings,
    }
}

/// What the screen was told last, so that it is not told the same again.
#[derive(Default)]
pub struct News(Mutex<Option<Screen>>);

impl News {
    /// Whether something changed. The time to the next run always does and does not count.
    pub fn are(&self, mut now: Screen) -> bool {
        now.next_seconds = now.next_seconds.map(|_| 0);
        let mut last = self.0.lock().unwrap_or_else(|error| error.into_inner());
        let new = last.as_ref() != Some(&now);
        *last = Some(now);
        new
    }
}

fn present(token: &Token) -> &'static str {
    match token {
        Ok(Some(_)) => "set",
        Ok(None) => "missing",
        Err(code) => code,
    }
}

/// `https://`, the longest name that DNS has, and a port.
const LONGEST: usize = 8 + 253 + 6;

/// A server that would get a token from now on.
#[derive(Debug)]
pub struct NewServer {
    pub setting: &'static str,
    pub server: String,
}

fn new_servers(old: &Settings, new: &Settings) -> Vec<NewServer> {
    let addresses = [
        ("gateway", &old.gateway, &new.gateway),
        ("signal_address", &old.signal_address, &new.signal_address),
        ("wiki_address", &old.wiki_address, &new.wiki_address),
    ];
    let changed = |(setting, old, new): (_, &String, &String)| {
        let found = server(new)?;
        let known = server(old).as_ref() == Some(&found);
        (!known).then_some(NewServer {
            setting,
            server: found,
        })
    };
    addresses.into_iter().filter_map(changed).collect()
}

/// What the person is asked. Windows breaks a long name into lines and cuts nothing.
pub fn question(servers: &[NewServer]) -> String {
    let mut text = String::from("이제부터 아래 서버로 토큰을 보냅니다.\n\n");
    for new in servers {
        text += match new.setting {
            "gateway" => "Gateway (읽기, 수신 확인 토큰)",
            "wiki_address" => "위키 (위키 읽기, 보내기 토큰)",
            _ => "신호 (신호 토큰)",
        };
        text += "\n";
        text += &new.server;
        text += "\n\n";
    }
    text + "직접 바꾼 주소가 맞으면 확인을, 아니면 취소를 누르세요."
}

/// `None` while another one has it.
pub(super) fn only(lock: &Mutex<()>) -> Option<MutexGuard<'_, ()>> {
    match lock.try_lock() {
        Err(TryLockError::WouldBlock) => None,
        Err(TryLockError::Poisoned(error)) => Some(error.into_inner()),
        Ok(guard) => Some(guard),
    }
}

/// Saves what the screen holds. `CONFIRM_RECORDS` asks for a yes of the person first. `accepts`
/// asks the person outside the window, because its code could send the tokens somewhere else.
pub fn save(
    receiver: &Receiver,
    new: &Settings,
    confirmed: bool,
    accepts: impl FnOnce(&[NewServer]) -> bool,
) -> Result<(), &'static str> {
    let _saving = only(&receiver.asking).ok_or("SAVING")?;
    // Settings that cannot be read have accepted no server, and leave no folder that is known.
    let old = receiver.settings().load().ok().flatten();
    let old = old.unwrap_or_default();
    if !confirmed && leaves_records(&old, new) {
        return Err("CONFIRM_RECORDS");
    }
    let servers = new_servers(&old, new);
    let known = |new: &NewServer| new.server.len() <= LONGEST;
    if !servers.is_empty() && !(servers.iter().all(known) && accepts(&servers)) {
        return Err("ADDRESS_REFUSED");
    }
    receiver.settings().save(new)?;
    receiver.wake();
    Ok(())
}
