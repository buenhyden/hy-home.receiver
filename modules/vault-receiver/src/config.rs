//! The settings of a run, checked before anything is read or written.

use crate::gateway::Client;
use crate::lock::no_link;
use crate::note::{Bundle, RESOURCES};
use std::collections::HashSet;
use std::fs;
use std::path::{Component, Path, PathBuf, Prefix};
use std::time::Duration;
use url::Url;

/// Everything that a run needs. The module reads no environment variable and no settings file.
#[derive(Clone, Copy)]
pub struct Config<'a> {
    pub gateway: &'a str,
    pub read_token: &'a str,
    pub ack_token: &'a str,
    pub vault: &'a Path,
    pub staging: &'a Path,
    pub state: &'a Path,
    pub bundles: &'a [Bundle<'a>],
    /// Without one the list of Mozilla counts.
    pub ca_file: Option<&'a Path>,
    pub timeout_seconds: u64,
    /// Without one no signal is sent.
    pub signal: Option<Signal<'a>>,
    /// Where the backup leaves a signal that it could not send.
    pub backup_file: Option<&'a Path>,
}

#[derive(Clone, Copy)]
pub struct Signal<'a> {
    pub address: &'a str,
    pub token: &'a str,
    pub service: &'a str,
}

/// A setting that breaks its rule. It never holds the value.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Problem {
    /// The name of the field, or of a field of the signal with `signal_` before it.
    pub setting: &'static str,
    pub code: &'static str,
}

/// Settings that passed every check.
pub struct Ready<'a> {
    pub(crate) config: Config<'a>,
    pub(crate) client: Client,
    pub(crate) gateway: String,
    pub(crate) signal_address: String,
}

/// Checks every setting. Files can change, so the app checks before each run.
pub fn check_config<'a>(config: &Config<'a>) -> Result<Ready<'a>, Vec<Problem>> {
    let mut problems = Problems(Vec::new());
    let gateway = problems.keep("gateway", origin(config.gateway));
    problems.keep("read_token", token(config.read_token));
    problems.keep("ack_token", token(config.ack_token));
    let vault = problems.keep("vault", vault(config.vault));
    for (setting, path) in [
        ("staging", Some(config.staging)),
        ("state", Some(config.state)),
        ("ca_file", config.ca_file),
        ("backup_file", config.backup_file),
    ] {
        if let Some(path) = path {
            problems.keep(setting, outside(path, vault.as_deref()));
        }
    }
    let good = are_bundles(config.bundles);
    problems.keep("bundles", good.then_some(()).ok_or("CONFIG_INVALID"));
    let good = (1..=120).contains(&config.timeout_seconds);
    problems.keep(
        "timeout_seconds",
        good.then_some(()).ok_or("CONFIG_INVALID"),
    );
    let mut signal_address = Some(String::new());
    if let Some(signal) = config.signal {
        signal_address = problems.keep("signal_address", address(signal.address).map(String::from));
        problems.keep("signal_token", token(signal.token));
        let good = !signal.service.trim().is_empty();
        problems.keep("signal_service", good.then_some(()).ok_or("CONFIG_INVALID"));
    }
    // One word about the CA file is enough.
    let told = problems.0.iter().any(|p| p.setting == "ca_file");
    let client = (!told).then(|| {
        let ca = config.ca_file.map(fs::read).transpose();
        let timeout = Duration::from_secs(config.timeout_seconds.clamp(1, 120));
        Client::new(ca.or(Err("CONFIG_PATH"))?.as_deref(), timeout)
    });
    let client = client.and_then(|client| problems.keep("ca_file", client));
    match (gateway, signal_address, client) {
        (Some(gateway), Some(signal_address), Some(client)) if problems.0.is_empty() => Ok(Ready {
            config: *config,
            client,
            gateway,
            signal_address,
        }),
        _ => Err(problems.0),
    }
}

struct Problems(Vec<Problem>);

impl Problems {
    fn keep<T>(&mut self, setting: &'static str, result: Result<T, &'static str>) -> Option<T> {
        result
            .map_err(|code| self.0.push(Problem { setting, code }))
            .ok()
    }
}

fn address(text: &str) -> Result<Url, &'static str> {
    let good = |url: &Url| {
        url.scheme() == "https"
            && url.username().is_empty()
            && url.password().is_none()
            && url.query().is_none()
            && url.fragment().is_none()
    };
    Url::parse(text).ok().filter(good).ok_or("CONFIG_URL")
}

/// The server that an address leads to, as `https://`, host and port. `None` when `check_config`
/// refuses the address, so that no request can go there.
pub fn server(text: &str) -> Option<String> {
    Some(address(text).ok()?.origin().ascii_serialization())
}

/// The address without a `/` at its end, as the requests need it.
fn origin(text: &str) -> Result<String, &'static str> {
    let url = address(text)?;
    match url.path() {
        "/" => Ok(url.origin().ascii_serialization()),
        _ => Err("CONFIG_URL"),
    }
}

fn token(text: &str) -> Result<(), &'static str> {
    let good = (16..=512).contains(&text.len()) && text.bytes().all(|b| b.is_ascii_graphic());
    good.then_some(()).ok_or("CONFIG_TOKEN")
}

/// Whether the path starts at the letter of a drive. Nothing opens another path, because Windows
/// would sign in to the computer that a network path names. A mapped letter or a link can still
/// lead to a network; `local` refuses those.
pub fn on_a_drive(path: &Path) -> bool {
    path.to_str().is_some_and(|text| {
        let bytes = text.as_bytes();
        bytes.len() > 2
            && bytes[0].is_ascii_alphabetic()
            && bytes[1..3] == *b":\\"
            && !text[2..].contains(':')
    })
}

/// The real path of a local path without links, with the letter case of the disk. What does not
/// exist yet keeps its name.
fn local(path: &Path) -> Result<PathBuf, &'static str> {
    let climbs = path.components().any(|part| part == Component::ParentDir);
    if !on_a_drive(path) || climbs || no_link(path).is_err() {
        return Err("CONFIG_PATH");
    }
    // A short name and a replaced drive letter have another real name.
    let real = path.ancestors().find_map(|known| {
        let rest = path.strip_prefix(known).ok()?;
        Some(fs::canonicalize(known).ok()?.join(rest))
    });
    let on_disk = |real: &PathBuf| {
        // Not a share of the network behind a drive letter.
        let first = real.components().next();
        matches!(first, Some(Component::Prefix(p)) if matches!(p.kind(), Prefix::VerbatimDisk(_)))
    };
    real.filter(on_disk).ok_or("CONFIG_PATH")
}

fn vault(path: &Path) -> Result<PathBuf, &'static str> {
    let real = local(path)?;
    match path.join(RESOURCES).is_dir() {
        true => Ok(real),
        false => Err("VAULT_MISSING"),
    }
}

/// Neither in the Vault nor around it, and in no Git repository.
fn outside(path: &Path, vault: Option<&Path>) -> Result<(), &'static str> {
    let real = local(path)?;
    let apart = vault.is_none_or(|vault| !real.starts_with(vault) && !vault.starts_with(&real));
    let git = real
        .ancestors()
        .any(|folder| folder.join(".git").symlink_metadata().is_ok());
    (apart && !git).then_some(()).ok_or("CONFIG_PATH")
}

/// Windows keeps these names for devices, also with an ending.
fn is_device(name: &str) -> bool {
    let stem = name.split('.').next().unwrap_or_default().trim_end();
    let stem = stem.to_ascii_uppercase();
    let port = stem.strip_prefix("COM").or(stem.strip_prefix("LPT"));
    let number = |rest: &str| {
        let mut chars = rest.chars();
        let first = chars
            .next()
            .is_some_and(|c| c.is_ascii_digit() || "¹²³".contains(c));
        first && chars.next().is_none()
    };
    matches!(&*stem, "CON" | "PRN" | "AUX" | "NUL" | "CONIN$" | "CONOUT$")
        || port.is_some_and(number)
}

fn are_bundles(bundles: &[Bundle]) -> bool {
    let mut seen = HashSet::new();
    let good = |bundle: &Bundle| {
        let Bundle {
            folder,
            research_id,
            title,
        } = bundle;
        let line = |text: &str| !text.trim().is_empty() && !text.contains(char::is_control);
        // One plain name, because it becomes a part of a path.
        line(folder)
            && !folder.contains(['/', '\\', ':', '*', '?', '"', '<', '>', '|'])
            && !folder.starts_with(' ')
            && !folder.ends_with(['.', ' '])
            && !is_device(folder)
            && line(research_id)
            && line(title)
            && seen.insert(folder.to_lowercase())
    };
    !bundles.is_empty() && bundles.iter().all(good)
}
