//! Notes of format 1: the whole note, its synchronized blocks and their corrections.

use crate::report::{render_report, short_day};
use crate::text::NOT_END;
use regex::Regex;
use sha2::{Digest, Sha256};
use std::sync::LazyLock;

pub(crate) const RESOURCES: &str = "30_PARA/33_Resources";
const TEMPLATE: &str = "00_System/Templates/Vault/Bundles/Resource/resource-report.md";
const PERSON_HEADING: &str = "## 내 메모";

/// The parts of a run ID.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Run {
    pub run_id: String,
    /// The run ID without the ending of a repeated run.
    pub round: String,
    /// 1 for the first run of a round, else the number of the repeated run.
    pub repeat: u32,
    pub job: String,
    /// `YYYY-MM-DD`
    pub day: String,
    /// `HHMM`
    pub time: String,
    pub slot: String,
}

impl Run {
    /// Reads `<job>-<YYYYMMDD>-<HHMM>-<slot>[-rN]`. The ID becomes a file name, so nothing else
    /// is accepted.
    pub fn parse(run_id: &str) -> Option<Run> {
        let mut parts: Vec<&str> = run_id.split('-').collect();
        let plain = |p: &&str| !p.is_empty() && p.bytes().all(|b| b.is_ascii_alphanumeric());
        if run_id.len() > 128 || run_id.starts_with("RPT-") || !parts.iter().all(plain) {
            return None;
        }
        // A slot never starts with `r` and a digit, so such an ending is always a number.
        let numbered =
            |p: &str| p.starts_with('r') && p[1..].starts_with(|c: char| c.is_ascii_digit());
        let mut repeat = 1;
        let mut round = run_id;
        if let Some(last) = parts.last().filter(|p| numbered(p)) {
            let digits = &last[1..];
            repeat = digits.parse().ok().filter(|n| (2..=9999).contains(n))?;
            if digits.starts_with('0') {
                return None;
            }
            round = &run_id[..run_id.len() - last.len() - 1];
            parts.pop();
        }
        let slot = parts.pop().filter(|p| !numbered(p))?;
        let time = parts.pop().filter(|t| is_time(t))?;
        let date = parts
            .pop()
            .filter(|d| d.len() == 8 && d.starts_with("20"))?;
        let day = short_day(date)?;
        if parts.is_empty() {
            return None;
        }
        Some(Run {
            run_id: run_id.to_owned(),
            round: round.to_owned(),
            repeat,
            job: parts.join("-"),
            day,
            time: time.to_owned(),
            slot: slot.to_owned(),
        })
    }

    /// The path of the note in the Vault, with `/`.
    pub fn note_path(&self, folder: &str) -> String {
        let (year, month) = (&self.day[..4], &self.day[5..7]);
        format!(
            "{RESOURCES}/{folder}/reports/{year}/{month}/{}.md",
            self.round
        )
    }
}

fn is_time(text: &str) -> bool {
    text.len() == 4
        && text.bytes().all(|b| b.is_ascii_digit())
        && &text[..2] <= "23"
        && &text[2..] <= "59"
}

/// What the note says about its bundle.
pub struct Bundle<'a> {
    /// The name of its folder in the Vault, which is also its name in the queue.
    pub folder: &'a str,
    pub research_id: &'a str,
    pub title: &'a str,
}

/// One report as the queue gives it.
pub struct Export<'a> {
    pub run: &'a Run,
    pub doc_modified: &'a str,
    pub source_url: &'a str,
    pub content: &'a str,
}

impl Export<'_> {
    /// The report names sources, and not one item could be read.
    pub fn parse_failed(&self) -> bool {
        render_report(self.content, &self.run.round, 1).failed
    }

    /// The synchronized block of this report, markers included.
    pub fn block(&self, revision: u32, corrections: &[String]) -> String {
        let run = self.run;
        let report = render_report(self.content, &run.round, run.repeat);
        let mut facts = vec![
            format!("- run ID: `{}`", run.run_id),
            format!("- 시간대: `{}`", run.slot),
            format!("- 묶음: `{}`", run.job),
            format!("- 항목 수: {}", report.items.len()),
        ];
        if report.failed {
            facts.push("- 파싱 실패: 출처 줄은 있지만 읽은 항목이 없습니다".to_owned());
        }
        facts.extend([
            format!("- 판: {revision}"),
            format!(
                "- 출처 확인: `{}`",
                if report.quotes { "quoted" } else { "none" }
            ),
            format!("- 원본 문서: [Google Docs](<{}>)", self.source_url),
            format!("- 원본 수정 시각: {}", self.doc_modified),
            format!("- 원본 SHA-256: `{}`", sha256(self.content)),
        ]);
        facts.extend_from_slice(corrections);
        let facts = facts.join("\n");
        let list = if report.items.is_empty() {
            "출처가 표시된 항목이 없습니다.".to_owned()
        } else {
            let line = |item: &crate::report::Item| {
                let (id, anchor, title) = (&item.id, &item.anchor, &item.title);
                format!("- {title} · `{id}` ([[#^{anchor}|본문]])")
            };
            report.items.iter().map(line).collect::<Vec<_>>().join("\n")
        };
        let (start, end) = (mark("start", run.repeat), mark("end", run.repeat));
        let markdown = report.markdown;
        // Headings of level 2 are the sections of the note, so an addition starts at level 3.
        if run.repeat > 1 {
            let number = run.repeat;
            return format!(
                "{start}\n\n### 추가분 r{number}\n\n\
                 같은 구간을 다시 돌린 보고서이며, 앞 보고서에 없던 항목을 담습니다. 내용은 아무도 확인하지 않았습니다.\n\n\
                 {facts}\n\n포함 항목:\n\n{list}\n\n{markdown}\n\n{end}"
            );
        }
        format!(
            "{start}\n\n## 보고서 정보\n\n{facts}\n\n## 포함 항목\n\n{list}\n\n## 원본 보고서\n\n\
             Drive의 보고서를 옮긴 글이며, 내용은 아무도 확인하지 않았습니다.\n\n{markdown}\n\n## 검토\n\n\
             - 이 블록은 수신기가 바꿉니다. 메모는 아래 `내 메모`에 적습니다.\n\
             - 분석은 `analyses/`에 새 노트로 작성합니다.\n\n{end}"
        )
    }

    /// The whole note as it is written the first time.
    pub fn note(&self, bundle: &Bundle, block: &str, today: &str) -> String {
        let Run {
            day, time, round, ..
        } = self.run;
        let (hour, minute) = time.split_at(2);
        let title = format!("{} {day} {hour}:{minute} 보고서", bundle.title);
        let quoted = serde_json::Value::from(title.as_str());
        let topic = serde_json::Value::from(vec!["drive-export", bundle.research_id]);
        format!(
            "---\ntitle: {quoted}\ntype: vault/resource/report\nstatus: draft\ncreated: \"{day}\"\n\
             updated: \"{today}\"\ntemplate: {TEMPLATE}\nsource: \"drive-export:{round}\"\n\
             topic: {topic}\nstack: []\n---\n\n# {title}\n\n{block}\n\n{PERSON_HEADING}\n"
        )
    }

    /// The line for a later version of the block.
    pub fn correction_line(&self, revision: u32) -> String {
        let which = match self.run.repeat {
            1 => "원 회차".to_owned(),
            number => format!("추가분 r{number}"),
        };
        format!("- 정정: {} · {which} · 판 {revision}", self.doc_modified)
    }
}

/// The SHA-256 of the UTF-8 bytes, in hex.
pub fn sha256(text: &str) -> String {
    let digest = Sha256::digest(text.as_bytes());
    digest.iter().map(|b| format!("{b:02x}")).collect()
}

// The first run of a round has the plain marks. What a repeated run adds has a block of its own.
fn mark(edge: &str, repeat: u32) -> String {
    match repeat {
        1 => format!("<!-- sync:{edge} -->"),
        number => format!("<!-- sync:{edge} r{number} -->"),
    }
}

/// The correction lines in the list at the top of a block. Such a line in the report is text.
pub fn corrections_of(block: &str) -> Vec<String> {
    static LINES: LazyLock<Regex> = LazyLock::new(|| {
        let rest = NOT_END;
        let start = r"(?:\A|[\n\r\u{2028}\u{2029}])";
        Regex::new(&format!(
            r"{start}- 원본 SHA-256: {rest}*((?:\n- 정정: {rest}*)*)"
        ))
        .unwrap()
    });
    let found = LINES.captures(block);
    let lines = found.as_ref().map_or("", |c| c.get(1).unwrap().as_str());
    lines.split('\n').skip(1).map(str::to_owned).collect()
}

/// The synchronized block of one run, or `None` when its marks are not there exactly once.
pub fn read_block(text: &str, repeat: u32) -> Option<&str> {
    let (first, last) = (mark("start", repeat), mark("end", repeat));
    let start = text.find(&first)?;
    let end = text.find(&last)?;
    let once = text.rfind(&first) == Some(start) && text.rfind(&last) == Some(end);
    (once && end > start).then(|| &text[start..end + last.len()])
}

/// Whether a note holds a mark of this run, also when its pair is broken.
pub fn has_marks(text: &str, repeat: u32) -> bool {
    text.contains(&mark("start", repeat)) || text.contains(&mark("end", repeat))
}

/// The note with another day, split behind its front matter; `None` without exactly one `updated`.
fn with_day<'a>(text: &'a str, today: &str) -> Option<(String, &'a str)> {
    let inner = text.strip_prefix("---\n")?;
    let (head, body) = text.split_at(4 + inner.find("\n---\n")? + 5);
    static KEY: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(&format!(
            r"(\A|[\n\r\u{{2028}}\u{{2029}}])updated:{NOT_END}*"
        ))
        .unwrap()
    });
    let mut keys = KEY.captures_iter(head);
    let (key, None) = (keys.next()?, keys.next()) else {
        return None;
    };
    let found = key.get(0).unwrap();
    let from = found.start() + key[1].len();
    let head = format!(
        "{}updated: \"{today}\"{}",
        &head[..from],
        &head[found.end()..]
    );
    Some((head, body))
}

/// The note with another block and day, and nothing else changed.
pub fn replace_block(text: &str, block: &str, today: &str, repeat: u32) -> Option<String> {
    let old = read_block(text, repeat)?;
    let (head, body) = with_day(text, today)?;
    // A block before the end of the front matter would stay while the note looks changed.
    body.contains(old)
        .then(|| head + &body.replacen(old, block, 1))
}

/// The note with the first block of a repeated run, below the blocks of the runs before it.
pub fn insert_block(text: &str, block: &str, today: &str, repeat: u32) -> Option<String> {
    static ENDS: LazyLock<Regex> =
        LazyLock::new(|| Regex::new(r"<!-- sync:end(?: r([0-9]+))? -->").unwrap());
    read_block(text, 1)?;
    let (head, body) = with_day(text, today)?;
    // In the front matter it is no block that a person sees.
    read_block(body, 1)?;
    let before = ENDS.captures_iter(body).filter(|c| {
        // A number too large to read belongs to no run before this one.
        c.get(1)
            .map_or(1, |n| n.as_str().parse().unwrap_or(u32::MAX))
            < repeat
    });
    let at = before.map(|c| c.get(0).unwrap().end()).max()?;
    Some(format!("{head}{}\n\n{block}{}", &body[..at], &body[at..]))
}
