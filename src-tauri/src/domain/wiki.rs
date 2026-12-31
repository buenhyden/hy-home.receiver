//! Reads the wiki for the window, and lets a person open links in the browser.
//!
//! An error is a code. No code, and nothing that this app writes down, holds a question, an
//! address or a text of the wiki.

use super::receiver::Receiver;
use super::screen::only;
use super::settings::{self, Token, Tokens};
use serde::Deserialize;
use std::sync::{Arc, Mutex};
use tauri::Url;
use wiki::types::{Answer, Beside, Document, Evidence, Found, Kind, Models};
use wiki::{Model, Question, Scope, Wiki, check_question};

/// The longest address that a person can still judge.
const LONGEST: usize = 2048;

/// A question of the window. A part that is missing is an error, never the whole wiki or today.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Ask {
    text: String,
    project: Place,
    #[serde(deserialize_with = "Option::deserialize")]
    day: Option<String>,
}

/// `"everything"`, or `{"project": "name"}`.
#[derive(Deserialize)]
#[serde(rename_all = "snake_case")]
enum Place {
    Everything,
    Project(String),
}

impl Ask {
    fn question(&self) -> Question<'_> {
        Question {
            text: &self.text,
            scope: match &self.project {
                Place::Everything => Scope::Everything,
                Place::Project(name) => Scope::Project(name),
            },
            day: self.day.as_deref(),
        }
    }
}

pub struct Reader {
    receiver: Arc<Receiver>,
    /// Held while an answer is on its way, because every answer may cost money.
    answering: Mutex<()>,
    /// Held while a source is opened.
    opening: Mutex<()>,
    /// Held while material is chosen, shown and sent.
    pub(super) sending: Mutex<()>,
}

impl Reader {
    pub fn new(receiver: Arc<Receiver>) -> Self {
        Reader {
            receiver,
            answering: Mutex::default(),
            opening: Mutex::default(),
            sending: Mutex::default(),
        }
    }

    pub fn projects(&self) -> Result<Vec<String>, &'static str> {
        self.wiki()?.projects()
    }

    pub fn search(&self, ask: &Ask) -> Result<Found, &'static str> {
        self.wiki()?.search(&ask.question())
    }

    pub fn models(&self) -> Result<Models, &'static str> {
        self.wiki()?.models()
    }

    /// `accepts` asks the person outside the window, before a question goes to another company.
    pub fn answer(
        &self,
        ask: &Ask,
        model: &str,
        accepts: impl FnOnce(&str) -> bool,
    ) -> Result<Answer, &'static str> {
        let _one = only(&self.answering).ok_or("ANSWERING")?;
        let (question, model) = (ask.question(), Model::parse(model)?);
        check_question(&question)?;
        self.wiki()?;
        if let Some(company) = company(model) {
            if question.day.is_some() {
                return Err("INVALID");
            }
            self.ask(accepts, &about_a_company(company, question.text))?;
        }
        // Read again: the settings and the token may have changed while the question was open.
        self.wiki()?.answer(&question, model)
    }

    pub fn evidence(&self, document: &str, ordinal: u32) -> Result<Evidence, &'static str> {
        self.wiki()?.evidence(document, ordinal)
    }

    pub fn document(&self, document: &str) -> Result<Document, &'static str> {
        self.wiki()?.document(document)
    }

    pub fn beside(&self, document: &str, path: &str) -> Result<Beside, &'static str> {
        self.wiki()?.beside(document, path)
    }

    /// Opens the lines of a document on GitHub. The window names the document only, and the
    /// address is made of what the wiki says, so nobody is asked.
    pub fn open_source(
        &self,
        document: &str,
        lines: (u32, u32),
        open: impl FnOnce(&str) -> bool,
    ) -> Result<(), &'static str> {
        let _one = only(&self.opening).ok_or("OPENING")?;
        let address = on_github(&self.document(document)?, lines).ok_or("NO_SOURCE")?;
        open(address.as_str()).then_some(()).ok_or("BROWSER")
    }

    /// Shows the address as the browser will get it, and opens exactly that one after a yes.
    pub fn open_link(
        &self,
        address: &str,
        accepts: impl FnOnce(&str) -> bool,
        open: impl FnOnce(&str) -> bool,
    ) -> Result<(), &'static str> {
        let address = link(address).ok_or("LINK_REFUSED")?;
        self.ask(accepts, &about_a_link(&address))?;
        open(address.as_str()).then_some(()).ok_or("BROWSER")
    }

    fn wiki(&self) -> Result<Wiki, &'static str> {
        self.wiki_with(|tokens| &tokens.wiki)
    }

    /// The wiki with the token that may add documents, for nothing but sending and its list.
    pub(super) fn sender(&self) -> Result<Wiki, &'static str> {
        self.wiki_with(|tokens| &tokens.wiki_send)
    }

    /// The wiki of the settings of this moment. Nothing keeps it.
    fn wiki_with(&self, token: fn(&Tokens) -> &Token) -> Result<Wiki, &'static str> {
        let settings = self.receiver.settings().load()?.unwrap_or_default();
        if !settings.wiki {
            return Err("WIKI_OFF");
        }
        settings::wiki(&settings, token(&self.receiver.tokens())).or(Err("WIKI_SETTINGS"))
    }

    pub(super) fn ask(
        &self,
        accepts: impl FnOnce(&str) -> bool,
        text: &str,
    ) -> Result<(), &'static str> {
        let _one = only(&self.receiver.asking).ok_or("ASKING")?;
        accepts(text).then_some(()).ok_or("CANCELLED")
    }
}

/// The name that a person knows, or `None` for the model of the wiki itself.
fn company(model: Model) -> Option<&'static str> {
    match model {
        Model::Local => None,
        Model::Anthropic => Some("Anthropic"),
        Model::Openai => Some("OpenAI"),
        Model::Google => Some("Google"),
    }
}

/// The question stands last, so that nothing in it can pass for words of the app.
fn about_a_company(company: &str, question: &str) -> String {
    format!(
        "이 질문과 위키에서 찾은 공개 자료를 {company}에 보냅니다. 비용이 들 수 있습니다.\n\
        보내려면 확인을, 아니면 취소를 누르세요.\n\n질문:\n{}",
        shown(question)
    )
}

fn about_a_link(address: &Url) -> String {
    format!(
        "기본 브라우저로 아래 주소를 엽니다.\n\n서버:\n{}\n\n주소:\n{address}\n\n\
        이 주소가 맞으면 확인을, 아니면 취소를 누르세요.",
        address.origin().ascii_serialization()
    )
}

/// The text with every sign that cannot be seen, or that breaks the line, as `[U+000A]`. So is a
/// space after another one: many of them would move the rest to a line of its own.
pub(super) fn shown(text: &str) -> String {
    let mut shown = String::new();
    let mut before = None;
    for sign in text.chars() {
        let again = before.replace(sign) == Some(' ') && sign == ' ';
        // Letters for Unicode, and empty on the screen.
        let empty = matches!(
            sign,
            '\u{115F}' | '\u{1160}' | '\u{2800}' | '\u{3164}' | '\u{FFA0}'
        );
        // Rust writes what cannot be printed as an escape. A quote and a backslash get one too.
        let escaped = !matches!(sign, '"' | '\'' | '\\') && sign.escape_debug().count() > 1;
        if empty || escaped || again {
            shown += &format!("[U+{:04X}]", u32::from(sign));
        } else {
            shown.push(sign);
        }
    }
    shown
}

pub(super) fn link(text: &str) -> Option<Url> {
    let address = (text.len() <= LONGEST).then(|| Url::parse(text).ok())??;
    let good = address.scheme() == "https"
        && address.username().is_empty()
        && address.password().is_none()
        && address.as_str().len() <= LONGEST;
    good.then_some(address)
}

fn on_github(document: &Document, (first, last): (u32, u32)) -> Option<Url> {
    let name = |part: &str| {
        let usual = |c: char| c.is_ascii_alphanumeric() || "._-".contains(c);
        !matches!(part, "" | "." | "..") && part.chars().all(usual)
    };
    let (owner, repository) = document.repository.split_once('/')?;
    let commit = &document.first_commit;
    let hexadecimal = |c: char| matches!(c, '0'..='9' | 'a'..='f');
    let good = document.source_kind == Kind::Git
        && name(owner)
        && name(repository)
        && (40..=64).contains(&commit.len())
        && commit.chars().all(hexadecimal)
        // The address would lose these signs and parts and lead to another file.
        && !document.path.contains(['\t', '\n', '\r'])
        && !document.path.split('/').any(|part| matches!(part, "" | "." | ".."))
        && (1..=last).contains(&first);
    if !good {
        return None;
    }
    let mut address = Url::parse("https://github.com").ok()?;
    address
        .path_segments_mut()
        .ok()?
        .extend([owner, repository, "blob", commit])
        .extend(document.path.split('/'));
    address.set_fragment(Some(&format!("L{first}-L{last}")));
    link(address.as_str())
}
