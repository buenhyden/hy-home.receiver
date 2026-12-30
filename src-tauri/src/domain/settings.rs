//! The settings of the app: one file, without any token.

use super::tokens::{Kind, TokenStore};
use serde::{Deserialize, Serialize};
use std::fs::{self, File};
use std::io::{ErrorKind, Write};
use std::path::{Path, PathBuf};
use vault_receiver::config::{Config, Problem, Signal, check_config};
use vault_receiver::note;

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
        }
    }
}

/// The folder of the app that holds the settings file.
pub struct SettingsStore {
    folder: PathBuf,
}

impl SettingsStore {
    pub fn new(folder: PathBuf) -> Self {
        SettingsStore { folder }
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
            .and_then(|mut file| file.write_all(&text).and_then(|()| file.sync_all()))
            .and_then(|()| fs::rename(&part, self.folder.join(FILE)))
            .or(Err("SETTINGS_FILE"))
    }

    fn keep_damaged(&self) -> Result<(), &'static str> {
        let name = format!("settings.damaged-{}.json", uuid::Uuid::new_v4());
        fs::copy(self.folder.join(FILE), self.folder.join(name))
            .and(Ok(()))
            .or(Err("SETTINGS_FILE"))
    }
}

/// Whether the new settings leave a Vault or a state folder that was received into. Without its
/// records a note that a person removed could come back, so the screen asks first.
pub fn leaves_records(old: &Settings, new: &Settings) -> bool {
    let moved = old.vault != new.vault || old.state != new.state;
    moved && !old.state.is_empty() && Path::new(&old.state).join("rounds").exists()
}

/// The tokens of one run or one check. Nothing keeps them.
pub struct Tokens {
    read: Option<String>,
    ack: Option<String>,
    signal: Option<String>,
}

impl Tokens {
    pub fn load(store: &TokenStore) -> Result<Tokens, &'static str> {
        Ok(Tokens {
            read: store.load(Kind::Read)?,
            ack: store.load(Kind::Ack)?,
            signal: store.load(Kind::Signal)?,
        })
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
    let token = |token: &'_ Option<String>| token.clone().unwrap_or_default();
    let (read, ack, signal) = (
        token(&tokens.read),
        token(&tokens.ack),
        token(&tokens.signal),
    );
    use_it(&Config {
        gateway: &settings.gateway,
        read_token: &read,
        ack_token: &ack,
        vault: Path::new(&settings.vault),
        staging: Path::new(&settings.staging),
        state: Path::new(&settings.state),
        bundles: &bundles,
        ca_file: ca_file.as_deref(),
        timeout_seconds: settings.timeout_seconds,
        signal: settings.signals.then_some(Signal {
            address: &settings.signal_address,
            token: &signal,
            service: &settings.signal_service,
        }),
        backup_file: backup_file.as_deref().filter(|_| settings.signals),
    })
}

/// Every setting that keeps the app from receiving. The module judges the values; the app only
/// tells a token that is not there from one of a wrong form.
pub fn problems(settings: &Settings, tokens: &Tokens) -> Vec<Problem> {
    let found = with_config(settings, tokens, |config| check_config(config).err());
    let missing = |setting| match setting {
        "read_token" => tokens.read.is_none(),
        "ack_token" => tokens.ack.is_none(),
        "signal_token" => tokens.signal.is_none(),
        _ => false,
    };
    let mut found = found.unwrap_or_default();
    for problem in &mut found {
        if missing(problem.setting) {
            problem.code = "TOKEN_MISSING";
        }
    }
    found
}
