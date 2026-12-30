//! Fills the settings from the file of the earlier receiver. Nothing is saved here.

use super::settings::{Bundle, Settings};
use serde::Deserialize;
use serde::de::IgnoredAny;
use std::fs::File;
use std::io::Read;
use std::path::Path;

const LIMIT: u64 = 1024 * 1024;

/// Fields that are not here, such as the places of the tokens, are ignored.
#[derive(Deserialize)]
struct Earlier {
    schema: String,
    base_url: String,
    vault_root: String,
    staging_dir: String,
    state_dir: String,
    destinations: Vec<String>,
    ca_file: Option<String>,
    timeout_seconds: Option<u64>,
    signal_url: Option<String>,
    study_areas: Option<IgnoredAny>,
}

pub struct Imported {
    pub settings: Settings,
    /// The earlier receiver takes study notes too, so it cannot be replaced yet.
    pub study_notes: bool,
}

/// Returns the settings on the screen with the values of the file. The switches stay, and so does
/// every bundle that is there already.
pub fn import(file: &Path, screen: &Settings) -> Result<Imported, &'static str> {
    let mut bytes = Vec::new();
    File::open(file)
        .and_then(|file| file.take(LIMIT + 1).read_to_end(&mut bytes))
        .or(Err("IMPORT_FILE"))?;
    let earlier: Earlier = serde_json::from_slice(&bytes)
        .ok()
        .filter(|earlier: &Earlier| {
            bytes.len() as u64 <= LIMIT && earlier.schema == "drive-receiver-config/1"
        })
        .ok_or("IMPORT_INVALID")?;
    let mut settings = screen.clone();
    settings.gateway = earlier.base_url;
    settings.vault = earlier.vault_root;
    settings.staging = earlier.staging_dir;
    settings.state = earlier.state_dir;
    for (setting, value) in [
        (&mut settings.ca_file, earlier.ca_file),
        (&mut settings.signal_address, earlier.signal_url),
    ] {
        if let Some(value) = value {
            *setting = value;
        }
    }
    if let Some(seconds) = earlier.timeout_seconds {
        settings.timeout_seconds = seconds;
    }
    for folder in earlier.destinations {
        // Windows does not tell letter cases apart, and neither does the module.
        let same = |bundle: &Bundle| bundle.folder.to_lowercase() == folder.to_lowercase();
        if !settings.bundles.iter().any(same) {
            settings.bundles.push(Bundle {
                folder,
                ..Bundle::default()
            });
        }
    }
    Ok(Imported {
        settings,
        study_notes: earlier.study_areas.is_some(),
    })
}
