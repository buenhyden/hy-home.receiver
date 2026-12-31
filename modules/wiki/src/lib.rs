//! Speaks with the wiki: search, answers, evidence and documents, and sending material to it.
//!
//! Every value comes in as an argument, and every failure is a stable code. No text of the wiki is
//! ever used as a code.

pub mod library;
pub mod types;

use https_client::Client;
pub use https_client::check;
use serde::Deserialize;
use serde::de::DeserializeOwned;
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::time::Duration;
use time::{Date, Month};
use types::{Answer, Beside, Document, Evidence, Found, Models};
use url::form_urlencoded::byte_serialize;
use uuid::Uuid;

/// The largest answer that is read.
const LIMIT: u64 = 8 * 1024 * 1024;

const CODES: [&str; 12] = [
    "UNAUTHENTICATED",
    "DENIED",
    "ORIGIN_DENIED",
    "NOT_FOUND",
    "INVALID",
    "AUTH_UNAVAILABLE",
    "AUTH_UNCONFIGURED",
    "BUSY",
    "UNAVAILABLE",
    "RECOVERY_UNCERTAIN",
    "ANSWERS_OFF",
    "EXTERNAL_OFF",
];

/// How long one request may take. Nothing is sent a second time.
pub struct Times {
    pub usual: Duration,
    pub answer: Duration,
    pub file: Duration,
    pub link: Duration,
}

impl Default for Times {
    fn default() -> Self {
        Self {
            usual: Duration::from_secs(60),
            answer: Duration::from_secs(180),
            // The wiki gives up after 60 seconds for a file and 80 for a page.
            file: Duration::from_secs(75),
            link: Duration::from_secs(100),
        }
    }
}

/// A setting that has to be corrected.
#[derive(Debug, PartialEq, Eq)]
pub struct Problem {
    pub setting: &'static str,
    pub code: &'static str,
}

/// Where to look. The whole wiki is never the result of a value that is missing.
#[derive(Clone, Copy)]
pub enum Scope<'a> {
    Everything,
    Project(&'a str),
}

#[derive(Clone, Copy)]
pub struct Question<'a> {
    pub text: &'a str,
    pub scope: Scope<'a>,
    /// Looks at the state at the end of this day, `YYYY-MM-DD`.
    pub day: Option<&'a str>,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Model {
    Local,
    Anthropic,
    Openai,
    Google,
}

impl Model {
    pub fn parse(name: &str) -> Result<Self, &'static str> {
        let all = [Self::Local, Self::Anthropic, Self::Openai, Self::Google];
        let found = all.into_iter().find(|model| model.name() == name);
        found.ok_or("INVALID")
    }

    pub fn name(self) -> &'static str {
        match self {
            Self::Local => "local",
            Self::Anthropic => "anthropic",
            Self::Openai => "openai",
            Self::Google => "google",
        }
    }
}

pub struct Wiki {
    usual: Client,
    answer: Client,
    file: Client,
    link: Client,
    address: String,
    token: String,
}

/// Checks every setting and names each faulty one. Sends nothing.
pub fn connect(address: &str, ca: Option<&Path>, token: &str) -> Result<Wiki, Vec<Problem>> {
    let mut problems = Vec::new();
    let mut note = |setting, code| problems.push(Problem { setting, code });
    if let Err(code) = check::origin(address) {
        note("wiki_address", code);
    }
    let read = |path| fs::read(check::local(path)?).or(Err("CONFIG_PATH"));
    let ca = ca.map(read).transpose().and_then(|text| {
        Client::new(text.as_deref(), Times::default().usual)?;
        Ok(text)
    });
    if let Err(code) = ca {
        note("wiki_ca_file", code);
    }
    if let Err(code) = check::token(token) {
        note("wiki_token", code);
    }
    match ca {
        Ok(ca) if problems.is_empty() => {
            let wiki = Wiki::new(address, ca.as_deref(), token, Times::default());
            wiki.map_err(|code| {
                let setting = "wiki_address";
                vec![Problem { setting, code }]
            })
        }
        _ => Err(problems),
    }
}

impl Wiki {
    /// With the text of the CA file instead of its path.
    pub fn new(
        address: &str,
        ca: Option<&[u8]>,
        token: &str,
        times: Times,
    ) -> Result<Self, &'static str> {
        check::token(token)?;
        Ok(Self {
            usual: Client::new(ca, times.usual)?,
            answer: Client::new(ca, times.answer)?,
            file: Client::new(ca, times.file)?,
            link: Client::new(ca, times.link)?,
            address: check::origin(address)?,
            token: token.to_owned(),
        })
    }

    /// The projects whose evidence may be read.
    pub fn projects(&self) -> Result<Vec<String>, &'static str> {
        self.projects_with("evidence:read")
    }

    fn projects_with(&self, right: &str) -> Result<Vec<String>, &'static str> {
        #[derive(Deserialize)]
        struct Me {
            projects: BTreeMap<String, Vec<String>>,
        }
        let me: Me = self.get("/v1/auth/me")?;
        let has = |rights: &Vec<String>| rights.iter().any(|one| one == right);
        let projects = me.projects.into_iter().filter(|(_, rights)| has(rights));
        Ok(projects.map(|(project, _)| project).collect())
    }

    pub fn search(&self, question: &Question) -> Result<Found, &'static str> {
        let body = body_of(question)?;
        self.send(&self.usual, "/v1/search", Some(&body))
    }

    pub fn models(&self) -> Result<Models, &'static str> {
        let mut models: Models = self.get("/v1/answers/models")?;
        let known = |name: &str| Model::parse(name).is_ok_and(|model| model != Model::Local);
        models.models.retain(|offer| known(&offer.company));
        Ok(models)
    }

    pub fn answer(&self, question: &Question, model: Model) -> Result<Answer, &'static str> {
        // The wiki looks for another company only at what is public now.
        if model != Model::Local && question.day.is_some() {
            return Err("INVALID");
        }
        let mut body = body_of(question)?;
        body["model"] = model.name().into();
        self.send(&self.answer, "/v1/answers", Some(&body))
    }

    /// One passage of a document. The address in `Passage::evidence` names both.
    pub fn evidence(&self, document: &str, ordinal: u32) -> Result<Evidence, &'static str> {
        let id = id(document)?;
        if i32::try_from(ordinal).is_err() {
            return Err("INVALID");
        }
        self.get(&format!("/v1/evidence/{id}/{ordinal}"))
    }

    pub fn document(&self, document: &str) -> Result<Document, &'static str> {
        self.get(&format!("/v1/documents/{}", id(document)?))
    }

    /// The document that a link of this document leads to.
    pub fn beside(&self, document: &str, path: &str) -> Result<Beside, &'static str> {
        let id = id(document)?;
        if !(1..=4096).contains(&path.chars().count()) {
            return Err("INVALID");
        }
        let path: String = byte_serialize(path.as_bytes()).collect();
        self.get(&format!("/v1/documents/{id}/beside?path={path}"))
    }

    fn get<T: DeserializeOwned>(&self, path: &str) -> Result<T, &'static str> {
        self.send(&self.usual, path, None)
    }

    fn send<T: DeserializeOwned>(
        &self,
        client: &Client,
        path: &str,
        body: Option<&Value>,
    ) -> Result<T, &'static str> {
        let url = format!("{}{path}", self.address);
        let answer = client.send(&url, &self.token, body, LIMIT)?;
        if answer.status != 200 {
            return Err(refusal(answer.status, answer.body.as_ref()));
        }
        if !is_the_contract(&answer) {
            return Err("CONTRACT");
        }
        let body = answer.body.ok_or("INVALID_RESPONSE")?;
        serde_json::from_value(body).or(Err("INVALID_RESPONSE"))
    }
}

fn is_the_contract(answer: &https_client::Answer) -> bool {
    let contract = answer.headers.get("wiki-contract");
    contract.is_some_and(|number| number.as_bytes().starts_with(b"1."))
}

fn refusal(status: u16, body: Option<&Value>) -> &'static str {
    let said = body.and_then(|body| body["code"].as_str());
    let known = CODES.into_iter().find(|code| said == Some(*code));
    known.unwrap_or(match status {
        401 => "UNAUTHENTICATED",
        403 => "DENIED",
        _ => "UNEXPECTED",
    })
}

/// Whether the wiki takes the question. Sends nothing.
pub fn check_question(question: &Question) -> Result<(), &'static str> {
    body_of(question).map(drop)
}

/// Of a usual length and more than spaces.
fn is_short(text: &str) -> bool {
    !text.trim().is_empty() && text.chars().count() <= 200
}

fn is_a_project(name: &str) -> bool {
    is_short(name) && !name.contains(char::is_control)
}

fn body_of(question: &Question) -> Result<Value, &'static str> {
    let project = match question.scope {
        Scope::Everything => None,
        Scope::Project(name) => Some(name),
    };
    let good = is_short(question.text)
        && !question.text.contains('\0')
        && project.is_none_or(is_a_project)
        && question.day.is_none_or(is_a_day);
    // The wiki takes a day as its end in Korea, and today as now.
    good.then(|| json!({"query": question.text, "project": project, "as_of": question.day}))
        .ok_or("INVALID")
}

fn is_a_day(text: &str) -> bool {
    let form = text.char_indices().all(|(at, c)| match at {
        4 | 7 => c == '-',
        _ => c.is_ascii_digit(),
    });
    let parsed = || {
        let month: u8 = text[5..7].parse().ok()?;
        let month = Month::try_from(month).ok()?;
        let (year, day) = (text[..4].parse().ok()?, text[8..].parse().ok()?);
        Date::from_calendar_date(year, month, day).ok()
    };
    form && text.len() == 10 && parsed().is_some()
}

/// Only the usual form with hyphens, so that nothing else gets into an address.
fn id(text: &str) -> Result<Uuid, &'static str> {
    let id = Uuid::try_parse(text).ok().filter(|_| text.len() == 36);
    id.ok_or("INVALID")
}
