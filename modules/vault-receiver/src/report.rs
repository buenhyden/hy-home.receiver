//! A report as inert Markdown, with its items.

use crate::item_id::{item_hash, mail_hash, words};
use crate::text::{JOINER, NOT_END, SPACE, address_end, inline, is_space, trim, unescape};
use regex::Regex;
use std::collections::HashMap;
use std::sync::LazyLock;

pub struct Item {
    pub id: String,
    pub anchor: String,
    pub title: String,
}

pub struct Report {
    pub markdown: String,
    pub items: Vec<Item>,
    /// The report quotes its sources.
    pub quotes: bool,
    /// The report names sources, and not one item could be read.
    pub failed: bool,
}

/// `{s}` stands for `\s`, `{S}` for `\S`, `{n}` for the other characters but `<` and `>`, and `{.}`
/// for `.`, each as in the earlier receiver.
macro_rules! pattern {
    ($name:ident, $pattern:literal) => {
        static $name: LazyLock<Regex> = LazyLock::new(|| {
            let pattern = $pattern
                .replace("{s}", &format!("[{SPACE}]"))
                .replace("{S}", &format!("[^{SPACE}]"))
                .replace("{n}", &format!("[^{SPACE}<>]"))
                .replace("{.}", NOT_END);
            regex::RegexBuilder::new(&pattern)
                .size_limit(1 << 26)
                .build()
                .unwrap()
        });
    };
}
pattern!(HEADING, r"\A{s}{0,3}\\?#(#{0,5}){s}+({S}{.}*)\z");
pattern!(LIST, r"\A({s}*)([-*+]|[0-9]{1,9}[.)]){s}+({S}{.}*)\z");
pattern!(QUOTE, r"\A{s}*\\?>{s}?({.}*)\z");
pattern!(RULE, r"\A{s}*(?:-{3,}|\*{3,}|_{3,}){s}*\z");
pattern!(UNDERLINE, r"\A{s}*(?:-+|=+){s}*\z");
pattern!(IMAGE_DATA, r"\A{s}*\[[^\]]{1,200}\]:{s}*<data:");
pattern!(DIVIDER, r"\A{s}*:?-+:?{s}*\z");
pattern!(
    YAML,
    r"\A(?:[A-Za-z_][A-Za-z0-9_-]*:(?:{s}{.}*)?|{s}+{S}{.}*|- {.}*)\z"
);
pattern!(SOURCE, r"\A(?:{s}|\*)*출처(?:{s}|\*)*\\?:");
pattern!(
    ADDRESS,
    r"\A{s}*출처:{s}*(?:\[{.}{0,500}\]\(<?(https?://{n}{1,2000}?)>?\)|<?(https?://{n}{1,2000}?)>?){s}*\z"
);
pattern!(
    ANY_ADDRESS,
    r#"https?://[^\t\n\x0B\x0C\r \u{a0}\u{1680}\u{2000}-\u{200a}\u{2028}\u{2029}\u{202f}\u{205f}\u{3000}\u{feff}<>()|"\]]+"#
);
pattern!(MAIL_DAY, r"{S} ?\(([0-9]{4}-[0-9]{2}-[0-9]{2})\)\z");
pattern!(BLANK_LINES, r"\n{3,}");

/// `YYYYMMDD` as `YYYY-MM-DD`, or `None` when there is no such day.
pub fn short_day(digits: &str) -> Option<String> {
    if digits.len() != 8 || !digits.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    let (year, month, day) = (&digits[..4], &digits[4..6], &digits[6..]);
    let number = |text: &str| text.parse::<u32>().ok();
    let leap = |y: u32| y.is_multiple_of(4) && (!y.is_multiple_of(100) || y.is_multiple_of(400));
    let days = match number(month)? {
        2 if leap(number(year)?) => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        1..=12 => 31,
        _ => return None,
    };
    let exists = year != "0000" && (1..=days).contains(&number(day)?);
    exists.then(|| format!("{year}-{month}-{day}"))
}

/// The address at the start of a line that goes on with a quote. Only a link says where its address
/// ends. Behind a typed one the quote can start with a digit or a letter, as in `/view/126일`.
fn leading_link(line: &str) -> Option<String> {
    let rest = line.trim_start_matches(is_space).strip_prefix("출처:")?;
    let s: Vec<char> = rest.trim_start_matches(is_space).chars().collect();
    let (from, to, close) = if s.first() == Some(&'<') {
        let start = 1;
        let plain = |c: &&char| !is_space(**c) && !matches!(c, '<' | '>');
        let to = start + s[start..].iter().take(2008).take_while(plain).count();
        let head: String = s[start..to].iter().collect();
        let body = head
            .strip_prefix("https://")
            .or(head.strip_prefix("http://"))?;
        if body.is_empty() || body.chars().count() > 2000 {
            return None;
        }
        (start, to, '>')
    } else {
        if s.first() != Some(&'[') {
            return None;
        }
        let label = s[1..].iter().take(2001).position(|c| *c == ']')? + 1;
        if s.get(label + 1) != Some(&'(') {
            return None;
        }
        let from = label + 2 + usize::from(s.get(label + 2) == Some(&'<'));
        let to = address_end(&s, from)?;
        let behind = to + usize::from(s.get(to) == Some(&'>'));
        (s.get(behind) == Some(&')')).then(|| (from, to, s[to]))?
    };
    (s.get(to) == Some(&close)).then(|| s[from..to].iter().collect())
}

/// The first 2000 UTF-16 units, as the earlier receiver counts them.
fn first_units(line: &str) -> String {
    let units: Vec<u16> = line.encode_utf16().take(2000).collect();
    String::from_utf16_lossy(&units)
}

/// The hash of the source below a heading. Only the email job may name a mail with its date,
/// `출처: <subject> (<YYYY-MM-DD>)`; an address in that line goes first.
fn source_below(lines: &[&str], index: usize, title: &str, mail: bool) -> Option<String> {
    let blank = lines
        .get(index + 1)
        .is_none_or(|line| trim(line).is_empty());
    let line = unescape(lines.get(index + 1 + usize::from(blank)).unwrap_or(&""));
    if let Some(found) = ADDRESS.captures(&line) {
        return item_hash(found.get(1).or(found.get(2))?.as_str());
    }
    if let Some(address) = leading_link(&line) {
        return item_hash(&address);
    }
    if !mail {
        return None;
    }
    let named = words(&first_units(&line));
    let source = named.strip_prefix("출처:")?;
    let source = source.strip_prefix(' ').unwrap_or(source);
    if source.is_empty() {
        return None;
    }
    if let Some(address) = ANY_ADDRESS.find(source) {
        return item_hash(address.as_str());
    }
    let day = MAIL_DAY.captures(source)?;
    short_day(&day[1].replace('-', ""))?;
    Some(mail_hash(source, title))
}

/// Front matter inside a report is dropped. Text between two rules is not front matter, so every
/// line has to look like it.
fn without_front_matter<'a, 'b>(lines: &'b [&'a str]) -> &'b [&'a str] {
    let end = lines
        .iter()
        .skip(1)
        .position(|line| *line == "---")
        .map(|p| p + 1);
    match end {
        Some(end) if lines[0] == "---" && end > 1 => {
            let yaml = lines[1..end].iter().all(|line| YAML.is_match(line));
            if yaml { &lines[end + 1..] } else { lines }
        }
        _ => lines,
    }
}

/// The mark of a fence that opens here, and its length.
fn fence(line: &str) -> Option<(char, usize)> {
    let line = line.trim_start_matches(is_space);
    let mark = line.chars().next().filter(|c| matches!(c, '`' | '~'))?;
    let rest = line.trim_start_matches(mark);
    let length = line.len() - rest.len();
    (length >= 3 && (mark == '~' || !rest.contains('`'))).then_some((mark, length))
}

/// A fence longer than any run of backticks in the text, so no line of it can close the block.
fn fenced(text: &str) -> String {
    let longest = text.split(|c| c != '`').map(str::len).max().unwrap_or(0);
    let fence = "`".repeat(longest.saturating_add(1).max(3));
    format!("{fence}text\n{text}\n{fence}")
}

fn table_row(line: &str) -> String {
    let line = trim(line);
    let mut cells = Vec::new();
    let mut from = 0;
    for (i, _) in line.match_indices('|') {
        if !line[..i].ends_with('\\') {
            cells.push(&line[from..i]);
            from = i + 1;
        }
    }
    cells.push(&line[from..]);
    let cell = |text: &&str| match trim(text) {
        divider if DIVIDER.is_match(text) => divider.to_owned(),
        other => inline(other, true),
    };
    let row = cells.iter().map(cell).collect::<Vec<_>>().join(" | ");
    trim(&row).to_owned()
}

/// The report with its headings two levels down, everything active made text, and its items.
/// For a repeated run they go three levels down, and the anchors end in `-rN`, because the first
/// run can hold the same page.
pub fn render_report(content: &str, round: &str, repeat: u32) -> Report {
    let content = content.strip_prefix('\u{feff}').unwrap_or(content);
    let content = content.replace("\r\n", "\n").replace('\r', "\n");
    let lines: Vec<&str> = content.split('\n').collect();
    let lines = without_front_matter(&lines);
    let mut out: Vec<String> = Vec::new();
    let apart = |out: &mut Vec<String>, text: String| {
        out.extend([String::new(), text, String::new()]);
    };
    let mut items: Vec<Item> = Vec::new();
    let mut seen: HashMap<String, u32> = HashMap::new();
    let (mut quotes, mut sources) = (false, false);
    let mut i = 0;
    while i < lines.len() {
        let line = lines[i];
        i += 1;
        if let Some((mark, length)) = fence(line) {
            let closes = |line: &&&str| {
                let line = trim(line);
                line.len() >= length && line.chars().all(|c| c == mark)
            };
            let end = lines[i..].iter().position(|line| closes(&line));
            let end = end.map_or(lines.len(), |p| i + p);
            // Text in a fence stays as it is, apart from what a tool reads in the raw file.
            let body = lines[i..end].join("\n");
            let body = body.replace("<!", &format!("<{JOINER}!"));
            let body = body.replace("<%", &format!("<{JOINER}%"));
            apart(&mut out, fenced(&body));
            i = end + 1;
            continue;
        }
        // Google writes images as references to data at the end of the text.
        if IMAGE_DATA.is_match(line) {
            continue;
        }
        if let Some(heading) = HEADING.captures(line) {
            let level = heading[1].len() + 1;
            let title = inline(heading[2].trim_end_matches(is_space), false);
            // The world news writes its articles as heading 2, the other jobs their items as
            // heading 4 since 2026-12-29 and as heading 3 before.
            let key = (2..=4)
                .contains(&level)
                .then(|| source_below(lines, i - 1, &heading[2], round.starts_with("mail-")))
                .flatten();
            let mut end = String::new();
            if let Some(key) = key {
                let count = seen.entry(key.clone()).or_insert(0);
                *count += 1;
                let mut anchor = key.clone();
                if repeat > 1 {
                    anchor += &format!("-r{repeat}");
                }
                if *count > 1 {
                    anchor += &format!("-{count}");
                }
                end = format!(" ^{anchor}");
                items.push(Item {
                    id: format!("{round}:{key}"),
                    anchor,
                    title: title.clone(),
                });
            }
            let down = if repeat > 1 { 3 } else { 2 };
            apart(
                &mut out,
                format!("{} {title}{end}", "#".repeat((level + down).min(6))),
            );
            continue;
        }
        if RULE.is_match(line) {
            apart(&mut out, "---".to_owned());
            continue;
        }
        // A line of `-` or `=` would turn the text above it into a heading.
        let bare = unescape(line);
        if UNDERLINE.is_match(&bare) {
            out.push(trim(&bare).chars().flat_map(|c| ['\\', c]).collect());
            continue;
        }
        sources |= SOURCE.is_match(line);
        let end = if line.ends_with("  ") { "  " } else { "" };
        out.push(if let Some(quote) = QUOTE.captures(line) {
            quotes |= !trim(&quote[1]).is_empty();
            let text = inline(quote[1].trim_end_matches(is_space), false);
            format!("> {text}{end}")
                .trim_end_matches(is_space)
                .to_owned()
        } else if let Some(list) = LIST.captures(line) {
            let text = inline(list[3].trim_end_matches(is_space), false);
            format!("{}{} {text}{end}", &list[1], &list[2])
        } else if line.trim_start_matches(is_space).starts_with('|') {
            table_row(line)
        } else if trim(line).is_empty() {
            String::new()
        } else {
            inline(trim(line), false) + end
        });
    }
    let markdown = out.join("\n");
    let markdown = trim(&BLANK_LINES.replace_all(&markdown, "\n\n")).to_owned();
    let failed = sources && items.is_empty();
    Report {
        markdown,
        items,
        quotes,
        failed,
    }
}
