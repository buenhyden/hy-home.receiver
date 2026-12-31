//! Sends material to the wiki, and reads what became of it.
//!
//! Everything here needs a token that may add documents. It is another one than the token for
//! reading.

use super::{LIMIT, Wiki, is_a_project, is_the_contract};
use crate::types::{Library, Sent};
use https_client::Client;
use serde_json::json;
use url::form_urlencoded::byte_serialize;

/// The largest file that the wiki takes.
pub const LARGEST: usize = 20_000_000;

/// After the material left, everything that is not a clear answer. Whoever reads "failed" would
/// send again.
const UNKNOWN: &str = "SENT_UNKNOWN";

/// What the wiki says when it kept nothing, and the code of this app for it. The app has a
/// `TOO_LARGE` and a `DENIED` of another meaning.
type Refusals = &'static [(&'static str, &'static str)];

macro_rules! refusals {
    ($($said:literal),+) => { &[$(($said, concat!("SEND_", $said))),+] };
}

const ANY: Refusals = refusals!("DENIED", "NO_FOLDER", "LIBRARY_FULL", "INTAKE_OFF", "BUSY");
const FILE: Refusals = refusals!("NOT_A_PDF", "TOO_LARGE", "TOO_SLOW", "NAME_NOT_ALLOWED");
const LINK: Refusals = refusals!(
    "LINK_NOT_ALLOWED",
    "LINK_IS_PDF",
    "PAGE_NEEDS_LOGIN",
    "PAGE_BLOCKED",
    "PAGE_EMPTY",
    "PAGE_UNREADABLE",
    "PAGE_NOT_FOUND",
    "PAGE_BUSY",
    "READER_UNAVAILABLE"
);

/// Whether the wiki could take the file. Sends nothing.
pub fn check_file(name: &str, pdf: &[u8]) -> Result<(), &'static str> {
    if !(1..=500).contains(&name.chars().count()) || name.contains(char::is_control) {
        return Err("FILE_NAME");
    }
    if pdf.len() > LARGEST {
        return Err("FILE_TOO_LARGE");
    }
    pdf.starts_with(b"%PDF-")
        .then_some(())
        .ok_or("FILE_NOT_A_PDF")
}

impl Wiki {
    /// The projects that take material. A person is asked with the name, so a faulty one is left out.
    pub fn takers(&self) -> Result<Vec<String>, &'static str> {
        let mut names = self.projects_with("document:add")?;
        names.retain(|name| is_a_project(name));
        Ok(names)
    }

    pub fn send_file(&self, project: &str, name: &str, pdf: &[u8]) -> Result<Sent, &'static str> {
        check_file(name, pdf)?;
        let [name, place] = [name, project].map(encoded);
        let path = format!("/v1/library/files?name={name}&project={place}");
        self.give(&self.file, project, &path, ("application/pdf", pdf), FILE)
    }

    /// The wiki opens the address itself and keeps the text of the page.
    pub fn send_link(&self, project: &str, address: &str) -> Result<Sent, &'static str> {
        let body = json!({"url": address, "project": project}).to_string();
        let body = ("application/json", body.as_bytes());
        self.give(&self.link, project, "/v1/library/links", body, LINK)
    }

    /// What was sent to a project last, and what a person put there.
    pub fn library(&self, project: &str) -> Result<Library, &'static str> {
        if !is_a_project(project) {
            return Err("INVALID");
        }
        self.get(&format!("/v1/library?project={}", encoded(project)))
    }

    /// Sends material once. The right and the contract are read first, because nothing brings the
    /// material back.
    fn give(
        &self,
        client: &Client,
        project: &str,
        path: &str,
        body: (&str, &[u8]),
        refusals: Refusals,
    ) -> Result<Sent, &'static str> {
        if !self.takers()?.iter().any(|taker| taker == project) {
            return Err("DENIED");
        }
        let url = format!("{}{path}", self.address);
        // The client does not tell a connection that never stood from one that broke.
        let answer = client
            .post(&url, &self.token, body, LIMIT)
            .or(Err(UNKNOWN))?;
        let good = answer.status == 202 && is_the_contract(&answer);
        let said = answer.body.ok_or(UNKNOWN)?;
        if good {
            return serde_json::from_value(said).or(Err(UNKNOWN));
        }
        let known = |(name, _): &&(&str, &str)| said["code"] == *name;
        let refusal = ANY.iter().chain(refusals).find(known);
        let refusal = refusal.filter(|_| answer.status >= 400);
        Err(refusal.map_or(UNKNOWN, |(_, code)| code))
    }
}

fn encoded(text: &str) -> String {
    byte_serialize(text.as_bytes()).collect()
}
