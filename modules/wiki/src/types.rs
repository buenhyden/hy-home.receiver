//! What the wiki answers, as far as the screens use it. Its texts are untrusted.
//!
//! A field that this app does not know is ignored, and an unknown value becomes `Unknown`. A
//! missing field is an error, also where the field may be null.

use serde::{Deserialize, Serialize};

macro_rules! values {
    ($(#[$note:meta])* $name:ident { $($(#[$rename:meta])* $value:ident),+ }) => {
        $(#[$note])*
        #[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
        #[serde(rename_all = "SCREAMING_SNAKE_CASE")]
        pub enum $name {
            $($(#[$rename])* $value,)+
            #[serde(other)]
            Unknown,
        }
    };
}

values!(
    /// What a search came to.
    Status {
        Found,
        WeakEvidence,
        NoEvidence,
        TimeScopeUnresolved
    }
);
values!(
    /// What the search by meaning did.
    Meaning {
        Used,
        Off,
        Unavailable,
        NotAsked
    }
);
values!(
    /// How the evidence of a page stands.
    Standing {
        Supported,
        Disputed,
        Unsupported
    }
);
values!(
    /// Why a source is missing or late.
    Reason {
        NotCollected,
        Behind,
        NotObservedYet,
        NotEmbedded
    }
);
values!(
    /// What an answer came to.
    Outcome {
        Answered,
        NoEvidence,
        AnswerRejected,
        TimeScopeUnresolved,
        ModelUnavailable,
        GenerationError,
        ExternalLimit
    }
);

values!(
    /// What became of material that was sent.
    State {
        Waiting,
        Searchable,
        Refused
    }
);
values!(
    /// Why the wiki does not take the text of material.
    Refusal {
        NoText,
        PagesWithoutText,
        Encrypted,
        Unreadable,
        TooComplex,
        /// The app has another `TOO_LARGE`, for an answer.
        #[serde(rename(deserialize = "TOO_LARGE", serialize = "MATERIAL_TOO_LARGE"))]
        TooLarge,
        SensitiveContent
    }
);
values!(
    /// Why the wiki collects nothing at the moment.
    Stop {
        FolderShrank,
        FolderWasMissing,
        SourceTooLarge
    }
);

/// The wiki has the material. That it can be found comes later.
#[derive(Debug, Serialize, Deserialize)]
pub struct Sent {
    /// The same content was there before, and nothing new was kept.
    pub already: bool,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Material {
    pub path: String,
    pub size: u64,
    pub stored_at: String,
    pub state: State,
    #[serde(deserialize_with = "Option::deserialize")]
    pub reason: Option<Refusal>,
    /// The document to open, once it can be found.
    #[serde(deserialize_with = "Option::deserialize")]
    pub document: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Library {
    pub items: Vec<Material>,
    /// There are older ones that the wiki does not list.
    pub more: bool,
    #[serde(deserialize_with = "Option::deserialize")]
    pub stopped: Option<Stop>,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Kind {
    Git,
    Document,
    #[serde(other)]
    Unknown,
}

#[derive(Serialize, Deserialize)]
pub struct Passage {
    pub evidence: String,
    pub source: String,
    pub project: String,
    pub source_kind: Kind,
    pub repository: String,
    pub path: String,
    pub first_line: u32,
    pub last_line: u32,
    pub heading: String,
    pub first_commit: String,
    pub observed_from: String,
    /// Set when this is an earlier version.
    #[serde(deserialize_with = "Option::deserialize")]
    pub observed_to: Option<String>,
}

#[derive(Serialize, Deserialize)]
pub struct Evidence {
    #[serde(flatten)]
    pub passage: Passage,
    pub body: String,
}

#[derive(Serialize, Deserialize)]
pub struct Match {
    #[serde(flatten)]
    pub passage: Passage,
    pub text: String,
    pub text_cut: bool,
}

#[derive(Serialize, Deserialize)]
pub struct Document {
    pub document: String,
    pub project: String,
    pub source_kind: Kind,
    pub repository: String,
    pub path: String,
    pub first_commit: String,
    #[serde(deserialize_with = "Option::deserialize")]
    pub observed_to: Option<String>,
    pub body: String,
}

/// Where a link of a document leads.
#[derive(Serialize, Deserialize)]
pub struct Beside {
    #[serde(deserialize_with = "Option::deserialize")]
    pub document: Option<String>,
    pub source_kind: Kind,
    pub repository: String,
    pub first_commit: String,
}

#[derive(Serialize, Deserialize)]
pub struct Gap {
    pub source: String,
    pub reason: Reason,
}

#[derive(Serialize, Deserialize)]
pub struct Source {
    pub source: String,
    pub repository: String,
}

#[derive(Serialize, Deserialize)]
pub struct Page {
    pub page: String,
    pub project: String,
    pub title: String,
    pub approved_at: String,
    pub claim: String,
    pub claim_cut: bool,
    pub standing: Standing,
}

#[derive(Serialize, Deserialize)]
pub struct Knowledge {
    pub meaning: Meaning,
    pub complete: bool,
    pub pages: Vec<Page>,
}

#[derive(Serialize, Deserialize)]
pub struct TimeScope {
    #[serde(deserialize_with = "Option::deserialize")]
    pub requested: Option<String>,
    #[serde(deserialize_with = "Option::deserialize")]
    pub resolved: Option<String>,
}

#[derive(Serialize, Deserialize)]
pub struct Found {
    pub status: Status,
    pub meaning: Meaning,
    pub complete: bool,
    pub results: Vec<Match>,
    pub gaps: Vec<Gap>,
    pub sources: Vec<Source>,
    pub knowledge: Knowledge,
    pub time_scope: TimeScope,
}

#[derive(Serialize, Deserialize)]
pub struct Excerpt {
    pub text: String,
    #[serde(deserialize_with = "Option::deserialize")]
    pub table_head: Option<String>,
    pub first_line: u32,
    pub last_line: u32,
    pub evidence: String,
    /// `None`: nobody checked it again.
    #[serde(deserialize_with = "Option::deserialize")]
    pub doubted: Option<bool>,
}

#[derive(Serialize, Deserialize)]
pub struct Cited {
    pub evidence: String,
    pub repository: String,
    pub path: String,
}

#[derive(Serialize, Deserialize)]
pub struct Generation {
    pub attempted: bool,
    pub completed: bool,
    pub succeeded: bool,
}

#[derive(Serialize, Deserialize)]
pub struct Answer {
    pub status: Outcome,
    pub excerpts: Vec<Excerpt>,
    pub evidence: Vec<Cited>,
    pub model: String,
    /// `None`: nothing was sent to another company.
    #[serde(deserialize_with = "Option::deserialize")]
    pub cost_usd: Option<f64>,
    /// Whether that is only the most it can have cost.
    pub cost_is_most: bool,
    pub generation: Generation,
    pub complete: bool,
    pub gaps: Vec<Gap>,
    pub sources: Vec<Source>,
}

#[derive(Serialize, Deserialize)]
pub struct Offer {
    pub company: String,
    pub model: String,
}

/// The models of other companies that may be asked, and the money of this month.
#[derive(Serialize, Deserialize)]
pub struct Models {
    pub models: Vec<Offer>,
    #[serde(deserialize_with = "Option::deserialize")]
    pub spent_usd: Option<f64>,
    #[serde(deserialize_with = "Option::deserialize")]
    pub limit_usd: Option<f64>,
}
