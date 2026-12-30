//! Item IDs of format 1: every receiver has to give the same ones.

use sha2::{Digest, Sha256};
use unicode_normalization::UnicodeNormalization;
use url::Url;

/// The ID of an item with a web address, or `None` for an address that is refused.
pub fn item_hash(address: &str) -> Option<String> {
    normalize_address(address).map(|normal| short_hash(&normal))
}

/// The address in the form that is hashed, or `None` for an address that is refused.
pub fn normalize_address(raw: &str) -> Option<String> {
    let url = Url::parse(raw).ok()?;
    let web = matches!(url.scheme(), "http" | "https");
    if !web || !url.username().is_empty() || url.password().is_some_and(|p| !p.is_empty()) {
        return None;
    }
    let host = url.host_str()?;
    let host = host.strip_prefix("www.").unwrap_or(host);
    // `port` leaves out the default of the scheme; `http` on 443 is the same page as `https`.
    let port = match url.port() {
        Some(port) if port != 443 => format!(":{port}"),
        _ => String::new(),
    };
    let path = url.path().strip_suffix('/').unwrap_or(url.path());
    // The pairs stay as the URL standard writes them, so no second encoding rule is needed.
    let mut pairs: Vec<(&str, &str)> = url
        .query()
        .unwrap_or_default()
        .split('&')
        .filter(|pair| !pair.is_empty())
        .map(|pair| (pair.split('=').next().unwrap_or_default(), pair))
        .filter(|(name, _)| !is_tracking(name))
        .collect();
    pairs.sort_unstable();
    let query: Vec<&str> = pairs.into_iter().map(|(_, pair)| pair).collect();
    let mark = if query.is_empty() { "" } else { "?" };
    Some(format!(
        "https://{host}{port}{path}{mark}{}",
        query.join("&")
    ))
}

/// The ID of an item from a mail without a web address.
pub fn mail_hash(source: &str, title: &str) -> String {
    short_hash(&format!("mail:{}\n{}", words(source), words(title)))
}

fn is_tracking(name: &str) -> bool {
    name.starts_with("utm_") || matches!(name, "fbclid" | "gclid" | "ouid" | "ref" | "source")
}

/// The first 12 hex digits of the SHA-256.
fn short_hash(text: &str) -> String {
    let digest = Sha256::digest(text.as_bytes());
    digest[..6].iter().map(|b| format!("{b:02x}")).collect()
}

/// The text without escapes and bold marks, in NFC, with single spaces.
fn words(text: &str) -> String {
    let text: String = unescape(text).replace("**", "").nfc().collect();
    let parts = text.split(is_space).filter(|part| !part.is_empty());
    parts.collect::<Vec<_>>().join(" ")
}

/// Drops each backslash that escapes ASCII punctuation.
fn unescape(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {
        match chars.peek() {
            Some(next) if c == '\\' && next.is_ascii_punctuation() => {
                out.push(*next);
                chars.next();
            }
            _ => out.push(c),
        }
    }
    out
}

/// `\s` of the earlier receiver: it has U+FEFF and lacks U+0085.
fn is_space(c: char) -> bool {
    c == '\u{feff}' || (c.is_whitespace() && c != '\u{85}')
}
