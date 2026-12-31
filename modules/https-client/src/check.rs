//! The checks of an address, a token and a local path.

use std::fs;
use std::io::{self, ErrorKind};
use std::path::{Component, Path, PathBuf, Prefix};
use url::Url;

/// An `https` address without a name, a password, a query and a fragment.
pub fn address(text: &str) -> Result<Url, &'static str> {
    let good = |url: &Url| {
        url.scheme() == "https"
            && url.username().is_empty()
            && url.password().is_none()
            && url.query().is_none()
            && url.fragment().is_none()
    };
    Url::parse(text).ok().filter(good).ok_or("CONFIG_URL")
}

/// The server that an address leads to, as `https://`, host and port. `None` when [`address`]
/// refuses it, so that no request can go there.
pub fn server(text: &str) -> Option<String> {
    Some(address(text).ok()?.origin().ascii_serialization())
}

/// The address without a `/` at its end, as the requests need it.
pub fn origin(text: &str) -> Result<String, &'static str> {
    let url = address(text)?;
    match url.path() {
        "/" => Ok(url.origin().ascii_serialization()),
        _ => Err("CONFIG_URL"),
    }
}

/// Printable ASCII of a usual length, so that it fits into a header.
pub fn token(text: &str) -> Result<(), &'static str> {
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
pub fn local(path: &Path) -> Result<PathBuf, &'static str> {
    let climbs = path.components().any(|part| part == Component::ParentDir);
    if !on_a_drive(path) || climbs || no_link(path).is_err() {
        return Err("CONFIG_PATH");
    }
    // A short name and a replaced drive letter have another real name.
    let real = path.ancestors().find_map(|known| {
        let rest = path.strip_prefix(known).ok()?;
        let known = fs::canonicalize(known).ok()?;
        // Joining nothing would add a `\` and turn a file into a folder.
        Some(if rest.as_os_str().is_empty() {
            known
        } else {
            known.join(rest)
        })
    });
    let on_disk = |real: &PathBuf| {
        // Not a share of the network behind a drive letter.
        let first = real.components().next();
        matches!(first, Some(Component::Prefix(p)) if matches!(p.kind(), Prefix::VerbatimDisk(_)))
    };
    real.filter(on_disk).ok_or("CONFIG_PATH")
}

/// Neither the path nor a folder above it may be a link.
pub fn no_link(path: &Path) -> io::Result<()> {
    for part in path.ancestors() {
        match part.symlink_metadata() {
            Ok(found) if found.is_symlink() => return Err(ErrorKind::InvalidInput.into()),
            Err(error) if error.kind() != ErrorKind::NotFound => return Err(error),
            _ => {}
        }
    }
    Ok(())
}
