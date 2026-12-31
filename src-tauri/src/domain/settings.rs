//! The settings of the app: one file, without any token.

use super::tokens::{Kind, TokenStore};
use serde::{Deserialize, Serialize};
use std::fs::{self, File};
use std::io::{self, ErrorKind, Write};
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use vault_receiver::config::{Config, Problem, Signal, check_config, on_a_drive};
use vault_receiver::note;
use wiki::{Question, Scope, Wiki, check};

const FILE: &str = "settings.json";

/// What the screen shows and the file holds. An empty text is a setting that nobody filled in.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct Settings {
    /// The switches of the module, of reading the queue and of the signals.
    pub receiver: bool,
    pub queue: bool,
    pub signals: bool,
    pub gateway: String,
    pub ca_file: String,
    pub timeout_seconds: u64,
    pub vault: String,
    pub staging: String,
    pub state: String,
    pub bundles: Vec<Bundle>,
    pub signal_address: String,
    pub signal_service: String,
    pub backup_file: String,
    /// The switch of the wiki.
    pub wiki: bool,
    pub wiki_address: String,
    pub wiki_ca_file: String,
    /// Where a search starts. Empty is the whole wiki.
    pub wiki_project: String,
}

#[derive(Clone, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct Bundle {
    pub folder: String,
    pub research_id: String,
    pub title: String,
}

impl Default for Settings {
    fn default() -> Self {
        Settings {
            receiver: false,
            queue: false,
            signals: false,
            gateway: String::new(),
            ca_file: String::new(),
            timeout_seconds: 30,
            vault: String::new(),
            staging: String::new(),
            state: String::new(),
            bundles: Vec::new(),
            signal_address: String::new(),
            signal_service: String::new(),
            backup_file: String::new(),
            wiki: false,
            wiki_address: String::new(),
            wiki_ca_file: String::new(),
            wiki_project: String::new(),
        }
    }
}

/// The folder of the app that holds the settings file. The app has one store.
pub struct SettingsStore {
    folder: PathBuf,
    saving: Mutex<()>,
}

impl SettingsStore {
    pub fn new(folder: PathBuf) -> Self {
        SettingsStore {
            folder,
            saving: Mutex::new(()),
        }
    }

    /// Reads the settings when the app starts. Only a first run, which has no file yet, writes the
    /// defaults and then calls `register` for the start at sign-in. A development build gives none.
    pub fn open(&self, register: Option<&dyn Fn()>) -> Result<Settings, &'static str> {
        if let Some(settings) = self.load()? {
            return Ok(settings);
        }
        let settings = Settings::default();
        self.save(&settings)?;
        if let Some(register) = register {
            register();
        }
        Ok(settings)
    }

    /// `None` when there is no file. A damaged file stays as it is.
    pub fn load(&self) -> Result<Option<Settings>, &'static str> {
        match fs::read(self.folder.join(FILE)) {
            Ok(bytes) => serde_json::from_slice(&bytes)
                .map(Some)
                .or(Err("SETTINGS_DAMAGED")),
            Err(error) if error.kind() == ErrorKind::NotFound => Ok(None),
            Err(_) => Err("SETTINGS_FILE"),
        }
    }

    /// Replaces the file in one step. A damaged file is copied to a new name first.
    pub fn save(&self, settings: &Settings) -> Result<(), &'static str> {
        // Two saves at once would write into the same temporary file.
        let _one = self
            .saving
            .lock()
            .unwrap_or_else(|error| error.into_inner());
        match self.load() {
            Err("SETTINGS_DAMAGED") => self.keep_damaged()?,
            other => {
                other?;
            }
        }
        let text = serde_json::to_vec_pretty(settings).or(Err("SETTINGS_FILE"))?;
        let part = self.folder.join("settings.json.part");
        fs::create_dir_all(&self.folder)
            .and_then(|()| File::create(&part))
            .and_then(|file| write(file, &text))
            .and_then(|()| fs::rename(&part, self.folder.join(FILE)))
            .or(Err("SETTINGS_FILE"))
    }

    fn keep_damaged(&self) -> Result<(), &'static str> {
        let name = format!("settings.damaged-{}.json", uuid::Uuid::new_v4());
        fs::read(self.folder.join(FILE))
            .and_then(|bytes| write(File::create_new(self.folder.join(name))?, &bytes))
            .or(Err("SETTINGS_FILE"))
    }
}

/// Writes a file down to the disk.
fn write(mut file: File, bytes: &[u8]) -> io::Result<()> {
    file.write_all(bytes)?;
    file.sync_all()
}

/// Whether the new settings leave a Vault or a state folder that was received into. Without its
/// records a note that a person removed could come back, so the screen asks first.
pub fn leaves_records(old: &Settings, new: &Settings) -> bool {
    let moved = old.vault != new.vault || old.state != new.state;
    let rounds = Path::new(&old.state).join("rounds");
    // Records that cannot be seen may be there.
    moved && on_a_drive(&rounds) && rounds.try_exists().unwrap_or(true)
}

/// The tokens of one run or one check. Nothing keeps them.
pub struct Tokens {
    pub read: Token,
    pub ack: Token,
    pub signal: Token,
    pub wiki: Token,
    pub wiki_send: Token,
}

/// `None` when there is no token, or the code of the store.
pub type Token = Result<Option<String>, &'static str>;

impl Tokens {
    pub fn load(store: &TokenStore) -> Tokens {
        Tokens {
            read: store.load(Kind::Read),
            ack: store.load(Kind::Ack),
            signal: store.load(Kind::Signal),
            wiki: store.load(Kind::Wiki),
            wiki_send: store.load(Kind::WikiSend),
        }
    }
}

/// Hands the settings to the module. Without the switch of the signals it gets none of them.
pub fn with_config<T>(
    settings: &Settings,
    tokens: &Tokens,
    use_it: impl FnOnce(&Config) -> T,
) -> T {
    let bundles: Vec<note::Bundle> = settings
        .bundles
        .iter()
        .map(|bundle| note::Bundle {
            folder: &bundle.folder,
            research_id: &bundle.research_id,
            title: &bundle.title,
        })
        .collect();
    let path = |text: &'_ String| (!text.is_empty()).then(|| PathBuf::from(text));
    let (ca_file, backup_file) = (path(&settings.ca_file), path(&settings.backup_file));

    use_it(&Config {
        gateway: &settings.gateway,
        read_token: text(&tokens.read),
        ack_token: text(&tokens.ack),
        vault: Path::new(&settings.vault),
        staging: Path::new(&settings.staging),
        state: Path::new(&settings.state),
        bundles: &bundles,
        ca_file: ca_file.as_deref(),
        timeout_seconds: settings.timeout_seconds,
        signal: settings.signals.then_some(Signal {
            address: &settings.signal_address,
            token: text(&tokens.signal),
            service: &settings.signal_service,
        }),
        backup_file: backup_file.as_deref().filter(|_| settings.signals),
    })
}

/// The module refuses an empty token.
fn text(token: &Token) -> &str {
    token.as_ref().ok().and_then(|t| t.as_deref()).unwrap_or("")
}

/// Every setting that keeps the app from receiving. The module judges the values; the app only
/// tells a token that is not there, or that cannot be read, from one of a wrong form.
pub fn problems(settings: &Settings, tokens: &Tokens) -> Vec<Problem> {
    let found = with_config(settings, tokens, |config| check_config(config).err());
    let without = |setting| {
        let token = match setting {
            "read_token" => &tokens.read,
            "ack_token" => &tokens.ack,
            "signal_token" => &tokens.signal,
            _ => return None,
        };
        match token {
            Ok(Some(_)) => None,
            Ok(None) => Some("TOKEN_MISSING"),
            Err(code) => Some(*code),
        }
    };
    let mut found = found.unwrap_or_default();
    for problem in &mut found {
        if let Some(code) = without(problem.setting) {
            problem.code = code;
        }
    }
    found
}

/// The wiki of the settings with one of its tokens. Its faults never keep the receiver from
/// working.
pub fn wiki(settings: &Settings, token: &Token) -> Result<Wiki, Vec<wiki::Problem>> {
    let ca = &settings.wiki_ca_file;
    let ca = (!ca.is_empty()).then(|| Path::new(ca));
    wiki::connect(&settings.wiki_address, ca, text(token))
}

/// Every setting that keeps the app from reading the wiki, and a token for sending that is no good.
/// One that is missing is no fault, because the person may only want to read.
pub fn wiki_problems(settings: &Settings, tokens: &Tokens) -> Vec<wiki::Problem> {
    let mut found = wiki(settings, &tokens.wiki).err().unwrap_or_default();
    let without = match &tokens.wiki {
        Ok(Some(_)) => None,
        Ok(None) => Some("TOKEN_MISSING"),
        Err(code) => Some(*code),
    };
    if let (Some(code), Some(problem)) = (
        without,
        found.iter_mut().find(|p| p.setting == "wiki_token"),
    ) {
        problem.code = code;
    }
    let sending = match &tokens.wiki_send {
        Ok(token) => token.as_deref().and_then(|token| check::token(token).err()),
        Err(code) => Some(*code),
    };
    found.extend(sending.map(|code| wiki::Problem {
        setting: "wiki_send_token",
        code,
    }));
    let start = Question {
        text: "x",
        scope: Scope::Project(&settings.wiki_project),
        day: None,
    };
    if !settings.wiki_project.is_empty() && wiki::check_question(&start).is_err() {
        found.push(wiki::Problem {
            setting: "wiki_project",
            code: "CONFIG_PROJECT",
        });
    }
    found
}
