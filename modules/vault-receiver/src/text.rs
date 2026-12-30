//! Report text that cannot do anything in a note.
//!
//! The rules look at single characters and their neighbours, so they need no regular expression
//! with look-around, and no line is too long for them. `\s`, `.` and `\w` have the meaning of the
//! earlier receiver, which differs from the one in Rust.

use regex::Regex;
use std::sync::LazyLock;
use url::Url;

/// The inside of a character class for `\s`.
pub const SPACE: &str = r"\t\n\x0B\x0C\r \u{a0}\u{1680}\u{2000}-\u{200a}\u{2028}\u{2029}\u{202f}\u{205f}\u{3000}\u{feff}";
/// `.`: no line end of any kind.
pub const NOT_END: &str = r"[^\n\r\u{2028}\u{2029}]";
/// Without width; it keeps two parts from joining into something active.
pub const JOINER: char = '\u{2060}';

/// `\s`: it has U+FEFF and lacks U+0085.
pub fn is_space(c: char) -> bool {
    c == '\u{feff}' || (c.is_whitespace() && c != '\u{85}')
}

pub fn trim(text: &str) -> &str {
    text.trim_matches(is_space)
}

/// Drops each backslash that escapes ASCII punctuation.
pub fn unescape(text: &str) -> String {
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

fn is_word(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}

/// A test for one character by its Unicode properties.
macro_rules! class {
    ($name:ident, $class:literal) => {
        fn $name(c: char) -> bool {
            static CLASS: LazyLock<Regex> = LazyLock::new(|| Regex::new($class).unwrap());
            CLASS.is_match(c.encode_utf8(&mut [0; 4]))
        }
    };
}
class!(is_letter_or_number, r"[\p{L}\p{N}]");
class!(is_number, r"\p{N}");
class!(is_symbol, r"[\p{P}\p{S}]");
class!(is_tag_part, r"[\p{L}\p{M}\p{Extended_Pictographic}_/-]");

/// Whether the character at `i` would do something where it stands. Every other character stays as
/// the report has it, so `10~20`, `12%`, `#1284`, `[단독]` and `run_id` are kept.
fn is_active(s: &[char], i: usize, cell: bool) -> bool {
    let next = s.get(i + 1).copied();
    let before = i.checked_sub(1).map(|p| s[p]);
    let twice = next == Some(s[i]) || before == Some(s[i]);
    match s[i] {
        // Code, formula, block ID.
        '`' | '$' | '^' => true,
        // A backslash that would escape.
        '\\' => next.is_none_or(|n| n.is_ascii_punctuation()),
        // HTML entity.
        '&' => {
            let name = &s[i + 1..];
            let name = name.strip_prefix(&['#']).unwrap_or(name);
            let length = name.iter().take_while(|c| is_word(**c)).count();
            length > 0 && name.get(length) == Some(&';')
        }
        // HTML, `<%` of Templater, `<!--` of the marks of a block.
        '<' => next.is_some_and(|n| n.is_ascii_alphabetic() || n == '/'),
        '!' | '?' => before == Some('<'),
        '%' => matches!(before, Some('<' | '%')),
        // Wiki link, embed, callout, link, definition.
        '[' => matches!(next, Some('[' | '!')) || matches!(before, Some('[' | '!')),
        ']' => matches!(next, Some('[' | '(' | ':')),
        // Emphasis.
        '*' => !before.is_some_and(is_space) || !next.is_some_and(is_space),
        '_' => {
            // At most three more underscores may stand between it and a letter.
            let beyond = |c: Option<&char>| c.is_some_and(|c| is_letter_or_number(*c));
            let after = s[i + 1..].iter().take(4).find(|c| **c != '_');
            let ahead = s[..i].iter().rev().take(4).find(|c| **c != '_');
            !beyond(after) || !beyond(ahead)
        }
        // Strikethrough and fence, template variable.
        '~' | '{' => twice,
        // Tag.
        '#' => {
            let mut rest = s[i + 1..].iter();
            rest.find(|c| is_tag_part(**c) || !is_number(**c))
                .is_some_and(|c| is_tag_part(*c))
        }
        // Dataview field.
        ':' => before == Some(':'),
        '|' => cell,
        _ => false,
    }
}

/// Plain text without anything active. `open`: a link or bold comes right behind it, and a bracket
/// or `!` would join that.
fn readable(raw: &str, cell: bool, open: bool) -> String {
    let text: Vec<char> = unescape(raw).chars().collect();
    let mut safe = Vec::with_capacity(text.len());
    for (i, c) in text.iter().enumerate() {
        let joins = open && i + 1 == text.len() && matches!(c, '[' | ']' | '!');
        if joins || is_active(&text, i, cell) {
            safe.push('\\');
        }
        safe.push(*c);
    }
    // A joiner keeps an address without a safe link from becoming one.
    let mut out = String::with_capacity(raw.len());
    for (i, c) in safe.iter().enumerate() {
        let www = *c == '.' && i >= 3 && safe[i - 3..i].iter().all(|w| matches!(w, 'w' | 'W'));
        // The two others are letters for the case folding of the earlier receiver.
        let inside = |b: char| is_word(b) || matches!(b, '\u{17f}' | '\u{212a}');
        if www && !(i >= 4 && inside(safe[i - 4])) {
            out.push(JOINER);
        }
        out.push(*c);
        if is_word(*c) && safe[i + 1..].starts_with(&[':', '/', '/']) {
            out.push(JOINER);
        }
    }
    out
}

/// Whether nothing in this host can be read as Markdown when it is the name of a link. The `url`
/// package leaves characters such as `*`, `$` and a backtick in a host.
fn is_plain_host(host: &str) -> bool {
    let s: Vec<char> = host.chars().collect();
    let plain = |i: usize| s[i].is_ascii_alphanumeric() || matches!(s[i], '.' | '-' | '_');
    (0..s.len()).all(|i| plain(i) && !is_active(&s, i, false))
}

fn without_numeric_entities(text: &str) -> String {
    static ENTITY: LazyLock<Regex> =
        LazyLock::new(|| Regex::new(r"&#(?:[xX]([0-9A-Fa-f]{1,6})|([0-9]{1,7}));").unwrap());
    let decoded = ENTITY.replace_all(text, |found: &regex::Captures| {
        let code = match (found.get(1), found.get(2)) {
            (Some(hex), _) => u32::from_str_radix(hex.as_str(), 16).ok(),
            (_, Some(digits)) => digits.as_str().parse().ok(),
            _ => None,
        };
        code.and_then(char::from_u32)
            .unwrap_or('\u{fffd}')
            .to_string()
    });
    decoded.into_owned()
}

/// A link named by its host, or `None` for an address with credentials, a sensitive parameter or a
/// host that is not plain.
fn web_link(raw: &str) -> Option<String> {
    static SENSITIVE: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(r"(?i)\A(?:token|key|api[_-]?key|sig|signature|password|passwd|secret|auth|session|code|access[_-]?token)\z").unwrap()
    });
    // Two newspapers number their articles with `code` and `key`, so exactly these addresses,
    // with digits only, are links too.
    static ARTICLE: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(concat!(
            r"\Ahttps://(?:((?:www|mobile)\.busan\.com)/view/busan/view\.php\?code=[0-9]{8,25}",
            r"|(www\.kookje\.co\.kr)/news2011/asp/newsbody\.asp\?code=[0-9]{1,6}&key=[0-9]{8}\.[0-9]{1,15})\z",
        ))
        .unwrap()
    });
    // Markdown reads an HTML entity in an address, so a name can begin behind one, as in
    // `&amp;token=`, or be written with some.
    let is_sensitive = |url: &Url| {
        url.query_pairs()
            .any(|(key, _)| SENSITIVE.is_match(key.rsplit(';').next().unwrap_or(&key)))
    };
    let url = Url::parse(raw).ok()?;
    if Url::parse(&without_numeric_entities(raw)).is_ok_and(|url| is_sensitive(&url))
        && !is_sensitive(&url)
    {
        return None;
    }
    let plain = matches!(url.scheme(), "http" | "https")
        && url.username().is_empty()
        && url.password().is_none_or(str::is_empty);
    let (host, href) = if plain && !is_sensitive(&url) {
        let host = url.host_str().filter(|host| is_plain_host(host))?;
        let port = url.port().map(|p| format!(":{p}")).unwrap_or_default();
        (format!("{host}{port}"), url.as_str())
    } else {
        let found = ARTICLE.captures(raw)?;
        let host = found.get(1).or(found.get(2))?;
        (host.as_str().to_owned(), raw)
    };
    // These would still be read inside an address: table, link, code, formula, block ID,
    // Obsidian comment (`%%`), Dataview field (`::`) and template variable. A backslash at the end
    // would keep the address open.
    let mut safe = String::with_capacity(href.len());
    let mut before = None;
    for (i, c) in href.char_indices() {
        let hex = |at: usize| href.as_bytes().get(at).is_some_and(u8::is_ascii_hexdigit);
        let read = match c {
            '|' | '[' | ']' | '`' | '$' | '^' | '{' | '}' | '\\' => true,
            '%' => !(hex(i + 1) && hex(i + 2)),
            ':' => before == Some(':'),
            _ => false,
        };
        if read {
            safe.push_str(&format!("%{:02X}", c as u32));
        } else {
            safe.push(c);
        }
        before = Some(c);
    }
    Some(format!("[{host}](<{safe}>)"))
}

/// A part of a line that is more than text. The ranges are the parts of its content.
enum Token {
    Picture(usize, usize),
    Link {
        label: (usize, usize),
        target: (usize, usize),
    },
    Bare(usize, usize),
    Bold(usize, usize),
}

/// The end of `http://` or `https://` at `i`. An export writes a typed one as `https\://`.
fn scheme(s: &[char], i: usize, escaped: bool) -> Option<usize> {
    let mut at = i + 4;
    if s.get(i..at)? != ['h', 't', 't', 'p'] {
        return None;
    }
    at += usize::from(s.get(at) == Some(&'s'));
    at += usize::from(escaped && s.get(at) == Some(&'\\'));
    s[at..].starts_with(&[':', '/', '/']).then_some(at + 3)
}

/// The end of an address in a link: no space or angle bracket, and parentheses only in pairs.
pub fn address_end(s: &[char], i: usize) -> Option<usize> {
    let plain = |c: &char| !is_space(*c) && !matches!(c, '<' | '>' | '(' | ')');
    let start = scheme(s, i, false)?;
    let mut at = start;
    // Every repetition has a bound, so one long line cannot make the search quadratic.
    for _ in 0..2000 {
        match s.get(at) {
            Some(c) if plain(c) => at += 1,
            Some('(') => {
                let inside = s[at + 1..]
                    .iter()
                    .take(201)
                    .take_while(|c| plain(c))
                    .count();
                if inside > 200 || s.get(at + 1 + inside) != Some(&')') {
                    break;
                }
                at += inside + 2;
            }
            _ => break,
        }
    }
    (at > start).then_some(at)
}

/// The place of the first `stop` when at most `most` characters stand before it.
fn until(s: &[char], from: usize, stop: char, most: usize) -> Option<usize> {
    let length = s
        .get(from..)?
        .iter()
        .take(most + 1)
        .position(|c| *c == stop)?;
    Some(from + length)
}

/// The token that starts at `i`, and the place behind it.
fn token(s: &[char], i: usize) -> Option<(Token, usize)> {
    let is = |at: usize, c: char| s.get(at) == Some(&c);
    let escaped = i > 0 && s[i - 1] == '\\';
    match s[i] {
        '!' if !escaped && is(i + 1, '[') => {
            let alt = until(s, i + 2, ']', 500)?;
            let end = match s.get(alt + 1)? {
                '(' => until(s, alt + 2, ')', 2000)?,
                '[' => until(s, alt + 2, ']', 200)?,
                _ => return None,
            };
            Some((Token::Picture(i + 2, alt), end + 1))
        }
        '[' if !escaped => {
            let mut at = i + 1;
            for _ in 0..500 {
                match s.get(at)? {
                    ']' => break,
                    '\\' => {
                        let next = s.get(at + 1)?;
                        if matches!(next, '\n' | '\r' | '\u{2028}' | '\u{2029}') {
                            return None;
                        }
                        at += 2;
                    }
                    _ => at += 1,
                }
            }
            if !is(at, ']') || !is(at + 1, '(') {
                return None;
            }
            let from = at + 2 + usize::from(is(at + 2, '<'));
            let to = address_end(s, from)?;
            let mut end = to + usize::from(is(to, '>'));
            let spaces = s[end..].iter().take_while(|c| is_space(**c)).count();
            if spaces > 0 && is(end + spaces, '"') {
                end = until(s, end + spaces + 1, '"', 500)? + 1;
            }
            let link = Token::Link {
                label: (i + 1, at),
                target: (from, to),
            };
            is(end, ')').then_some((link, end + 1))
        }
        '<' | 'h' => {
            let from = i + usize::from(s[i] == '<');
            let start = scheme(s, from, true)?;
            // It ends where other than ASCII begins, because a report can have its quote right
            // behind the address.
            let plain = |c: &&char| {
                c.is_ascii_graphic() && !matches!(c, '<' | '>' | '(' | ')' | '|' | ']' | '"')
            };
            let to = start + s[start..].iter().take(2000).take_while(plain).count();
            (to > start).then(|| (Token::Bare(from, to), to + usize::from(is(to, '>'))))
        }
        '*' if !escaped && is(i + 1, '*') => {
            let from = i + 2;
            let to = until(s, from, '*', 1002)?;
            let inner = &s[from..to];
            let last = *inner.last()?;
            let closes = inner.len() == 1 || !(is_space(last) || last == '\\');
            (!is_space(inner[0]) && closes && is(to + 1, '*'))
                .then_some((Token::Bold(from, to), to + 2))
        }
        _ => None,
    }
}

/// One line of report text with its safe links and bold kept and everything else as text.
pub fn inline(text: &str, cell: bool) -> String {
    let out = parts(&text.chars().collect::<Vec<_>>(), cell);
    // At the start of a line these open a quote, a heading or a task.
    let mut start = out.chars();
    let ends = |c: Option<char>| c.is_none_or(is_space);
    let opens = match start.next() {
        Some('>') => true,
        Some('#') => {
            let more = start.clone().take_while(|c| *c == '#').count();
            more <= 5 && ends(start.nth(more))
        }
        Some('[') => {
            start.next().is_some_and(|c| !matches!(c, ']' | '\\'))
                && start.next() == Some(']')
                && ends(start.next())
        }
        _ => false,
    };
    if opens { format!("\\{out}") } else { out }
}

fn parts(s: &[char], cell: bool) -> String {
    let string = |(from, to): (usize, usize)| s[from..to].iter().collect::<String>();
    let mut out = String::new();
    // Text is held until a real link or bold comes, so two parts cannot join into something active.
    let mut held = String::new();
    let mut at = 0;
    while at < s.len() {
        let Some((found, end)) = token(s, at) else {
            held.push(s[at]);
            at += 1;
            continue;
        };
        let (name, target) = match found {
            Token::Picture(from, to) => {
                held += &string((from, to));
                held += if to > from { " (그림)" } else { "(그림)" };
                at = end;
                continue;
            }
            Token::Bold(from, to) => {
                out += &readable(&std::mem::take(&mut held), cell, true);
                // Bold that ends in a symbol does not close before a letter, as in `**[공지]**가`.
                // The earlier receiver sees only half of a character above U+FFFF here.
                let small = |c: char| c <= '\u{ffff}';
                let join = |inner: char, outer: Option<char>| {
                    let letter = outer.is_some_and(|c| small(c) && is_letter_or_number(c));
                    if letter && small(inner) && is_symbol(inner) {
                        "\u{2060}"
                    } else {
                        ""
                    }
                };
                let open = join(s[from], at.checked_sub(1).map(|p| s[p]));
                let close = join(s[to - 1], s.get(end).copied());
                let inner = inline(&string((from, to)), cell);
                out += &format!("**{open}{inner}{close}**");
                at = end;
                continue;
            }
            Token::Link { label, target } => (string(label), string(target)),
            Token::Bare(from, to) => (string((from, to)), string((from, to))),
        };
        at = end;
        let url = unescape(&target);
        let Some(link) = web_link(&url) else {
            held += &name;
            continue;
        };
        let named = trim(&unescape(&name)) != url;
        if named {
            held += &format!("{name} (");
        }
        out += &readable(&std::mem::take(&mut held), cell, true);
        out += &link;
        if named {
            held.push(')');
        }
    }
    out + &readable(&held, cell, false)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// What the earlier receiver gives. The shared vectors do not reach all of these rules.
    #[test]
    fn lines_as_the_earlier_receiver_gives_them() {
        for (line, expected) in [
            (
                "10~20 12% #1284 [단독] run_id a_b",
                "10~20 12% #1284 [단독] run_id a_b",
            ),
            ("#태그 #12a #①가", "\\#태그 \\#12a \\#①가"),
            ("`x` $y$ ^z \\", "\\`x\\` \\$y\\$ \\^z \\\\"),
            ("&amp; &#39; & x;", "\\&amp; \\&#39; & x;"),
            ("<b> </b> <% <!-- < 3", "\\<b> \\</b> <\\% <\\!-- < 3"),
            (
                "%% [[a]] [!note] [a]: b",
                "%\\% \\[\\[a]] \\[!note] [a\\]: b",
            ),
            (
                "* a *b* _c_ ____d a____b a____",
                "\\* a \\*b\\* \\_c\\_ \\_\\_\\_\\_d a____b a\\_\\_\\_\\_",
            ),
            ("~~x~~ {{y}} k:: v", "\\~\\~x\\~\\~ \\{\\{y}} k:\\: v"),
            ("> a", "\\> a"),
            ("# a", "\\# a"),
            ("###### a", "\\###### a"),
            ("####### a", "####### a"),
            ("[x] a", "\\[x] a"),
            ("[ab] a", "[ab] a"),
            (
                "www.example.com xwww.a a://b",
                "www\u{2060}.example.com xwww.a a\u{2060}://b",
            ),
            (
                "https\\://www\\.example.com/a가나",
                "[www.example.com](<https://www.example.com/a>)가나",
            ),
            (
                "[a](https://example.com/(b)_c \"t\") d",
                "a ([example.com](<https://example.com/(b)_c>)) d",
            ),
            (
                "[a](https://u:p@example.com/) [a](https://example.com/?token=1)",
                "a a",
            ),
            (
                "[https://example.com/a](https://example.com/a)",
                "[example.com](<https://example.com/a>)",
            ),
            ("![b](x) ![](y)[z]", "b (그림) (그림)[z]"),
            (
                "**굵게**가 **[공지]**가 **🔥**가",
                "**굵게**가 **[공지]\u{2060}**가 **🔥**가",
            ),
            (
                "!https://example.com/a",
                "\\![example.com](<https://example.com/a>)",
            ),
            (
                "https://example.com/a::b|c%zz",
                "[example.com](<https://example.com/a:%3Ab>)|c%zz",
            ),
            (
                "https://www.busan.com/view/busan/view.php?code=2026122400001",
                "[www.busan.com](<https://www.busan.com/view/busan/view.php?code=2026122400001>)",
            ),
            (
                "https://www.busan.com/view/busan/view.php?code=1",
                "https\u{2060}://www\u{2060}.busan.com/view/busan/view.php?code=1",
            ),
        ] {
            assert_eq!(inline(line, false), expected, "{line}");
        }
        assert_eq!(inline("a|b", true), "a\\|b");
    }

    /// The host is the name of a link, so nothing in it may be read as Markdown. The earlier
    /// receiver makes active text of these.
    #[test]
    fn a_host_with_other_characters_is_no_link() {
        for host in [
            "%60a%60.com",
            "%24a%24.com",
            "%7B%7Ba%7D%7D.com",
            "*a*.com",
            "_a_.com",
            "~~a~~.com",
            "==a==.com",
            "＊a＊.com",
            "｀a｀.com",
            "!a.com",
            "a%22b.com",
            "(a).com",
            "a&amp;b.com",
            "[::1]",
        ] {
            let line = format!("https://{host}/x [이름](https://{host}/y)");
            assert!(!inline(&line, false).contains("]("), "{host}");
        }
        for (host, name) in [
            ("a-b.example.com:8080", "a-b.example.com:8080"),
            ("a_b.example.com", "a_b.example.com"),
            ("한국.com", "xn--3e0b707e.com"),
            ("192.0.2.1", "192.0.2.1"),
        ] {
            let link = format!("이름 ([{name}](<https://{name}/y>))");
            assert_eq!(inline(&format!("[이름](https://{host}/y)"), false), link);
        }
    }

    /// The earlier receiver leaves these as they are.
    #[test]
    fn an_address_keeps_no_template_and_no_open_end() {
        for (end, safe) in [
            ("?q={{date}}", "?q=%7B%7Bdate%7D%7D"),
            ("#{{date}}", "#%7B%7Bdate%7D%7D"),
            (r"?q=\", "?q=%5C"),
            (r"#a\", "#a%5C"),
        ] {
            let line = format!("[이름](https://example.com/{end}) 뒤 >)");
            let link = format!("이름 ([example.com](<https://example.com/{safe}>)) 뒤 >)");
            assert_eq!(inline(&line, false), link);
        }
    }

    /// Markdown reads an HTML entity in an address, so `&amp;token=` opens as `&token=`.
    #[test]
    fn an_entity_hides_no_sensitive_parameter() {
        for end in [
            "?id=1&amp;token=a",
            "?id=1&&#116;oken=a",
            "?id=1&&#x74;oken=a",
            "&#63;token=a",
            "?api&lowbar;key=a",
        ] {
            let line = format!("[이름](https://example.com/{end})");
            assert_eq!(inline(&line, false), "이름");
        }
        assert_eq!(
            inline("[이름](https://example.com/?a=1&amp;b=2;c)", false),
            "이름 ([example.com](<https://example.com/?a=1&amp;b=2;c>))"
        );
        assert_eq!(
            inline("https://example.com/a&#39;", false),
            "[example.com](<https://example.com/a&#39;>)"
        );
    }

    #[test]
    fn bounds_of_a_link() {
        let link = |label: usize, inside: usize| {
            let (label, inside) = ("a".repeat(label), "b".repeat(inside));
            inline(&format!("[{label}](https://example.com/({inside}))"), false)
        };
        assert!(link(500, 200).starts_with("aaa"));
        assert!(!link(501, 200).starts_with("aaa"));
        assert!(!link(500, 201).starts_with("aaa"));
    }
}
