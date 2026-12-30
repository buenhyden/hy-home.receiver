//! The published notes of format 1. The steps of a case run one after another on one note.

use serde_json::Value;
use std::collections::HashMap;
use vault_receiver::note::{
    Bundle, Export, Run, corrections_of, has_marks, insert_block, read_block, replace_block, sha256,
};

fn text<'a>(value: &'a Value, key: &str) -> &'a str {
    value[key].as_str().unwrap_or_else(|| panic!("{key}"))
}

#[test]
fn every_step_gives_the_published_note() {
    let vectors: Value =
        serde_json::from_str(include_str!("data/note-output-v1.vectors.json")).unwrap();
    let bundle = Bundle {
        folder: text(&vectors, "bundle"),
        research_id: text(&vectors["research"], "research_id"),
        title: text(&vectors["research"], "title"),
    };
    let cases = vectors["cases"].as_array().unwrap();
    assert_eq!(cases.len(), 12);
    for case in cases {
        let mut note = String::new();
        let mut revisions = HashMap::new();
        for step in case["steps"].as_array().unwrap() {
            let run = Run::parse(text(step, "run_id")).unwrap();
            let expected = &step["expected"];
            let export = Export {
                run: &run,
                doc_modified: text(step, "doc_modified"),
                source_url: text(&vectors, "source_url"),
                content: text(step, "content"),
            };
            let today = text(step, "today");
            let revision = revisions.entry(run.run_id.clone()).or_insert(1);
            match text(expected, "outcome") {
                "placed" => note = export.note(&bundle, &export.block(1, &[]), today),
                "added" => {
                    note = insert_block(&note, &export.block(1, &[]), today, run.repeat).unwrap()
                }
                "updated" => {
                    *revision += 1;
                    let mut lines = corrections_of(read_block(&note, run.repeat).unwrap());
                    lines.push(export.correction_line(*revision));
                    let block = export.block(*revision, &lines);
                    note = replace_block(&note, &block, today, run.repeat).unwrap();
                }
                outcome => assert_eq!(outcome, "same"),
            }
            let covers = text(case, "covers");
            assert_eq!(note, text(expected, "note"), "{covers}");
            assert_eq!(
                run.note_path(text(&vectors, "bundle")),
                text(expected, "path")
            );
            let current = &expected["record"]["current"];
            assert_eq!(sha256(export.content), text(expected, "sha256"));
            assert_eq!(
                sha256(read_block(&note, run.repeat).unwrap()),
                text(current, "block_sha256")
            );
        }
    }
}

#[test]
fn a_report_without_a_readable_source_has_failed() {
    let run = Run::parse("it-20261224-0700-am").unwrap();
    let failed = |content| {
        let export = Export {
            run: &run,
            doc_modified: "",
            source_url: "",
            content,
        };
        export.parse_failed()
    };
    assert!(failed("### a\n출처: 신문"));
    assert!(!failed("### a\n출처: https://example.com/a"));
    assert!(!failed("### a\n글"));
}

#[test]
fn run_ids() {
    let run = Run::parse("a-b2-20261224-0700-am-r12").unwrap();
    assert_eq!(
        (run.job.as_str(), run.day.as_str(), run.time.as_str()),
        ("a-b2", "2026-12-24", "0700")
    );
    assert_eq!(
        (run.round.as_str(), run.slot.as_str(), run.repeat),
        ("a-b2-20261224-0700-am", "am", 12)
    );
    for refused in [
        "",
        "20261224-0700-am",
        "RPT-a-20261224-0700-am",
        "a-20261324-0700-am",
        "a-20260229-0700-am",
        "a-19991224-0700-am",
        "a-20261224-2400-am",
        "a-20261224-0760-am",
        "a-20261224-0700-am-r1",
        "a-20261224-0700-am-r02",
        "a-20261224-0700-am-r10000",
        "a-20261224-0700-r2",
        "a-20261224-0700-r2-r3",
        "a--20261224-0700-am",
        "a-20261224-0700-..",
        "a/b-20261224-0700-am",
        "a\\b-20261224-0700-am",
        "a:b-20261224-0700-am",
        "가-20261224-0700-am",
        "a-20261224-0700-am\n",
    ] {
        assert_eq!(Run::parse(refused), None, "{refused:?}");
    }
    assert_eq!(
        Run::parse(&format!("{}-20261224-0700-am", "a".repeat(112))),
        None
    );
    assert!(Run::parse(&format!("{}-20261224-0700-am", "a".repeat(111))).is_some());
}

#[test]
fn a_note_that_a_person_changed_is_refused() {
    let note =
        "---\ntitle: a\nupdated: \"2026-12-24\"\n---\n<!-- sync:start -->\n<!-- sync:end -->\n";
    let changed = replace_block(note, "$1 $&", "2026-12-25", 1).unwrap();
    assert_eq!(
        changed,
        "---\ntitle: a\nupdated: \"2026-12-25\"\n---\n$1 $&\n"
    );
    assert!(has_marks("<!-- sync:start -->", 1) && has_marks("<!-- sync:end r2 -->", 2));
    assert!(!has_marks(note, 2));
    // The block of the first run begins in what is left of the front matter.
    let open = "---\nupdated: a\n<!-- sync:start -->\n---\n<!-- sync:end -->\n";
    assert_eq!(insert_block(open, "b", "2026-12-25", 2), None);
    for broken in [
        // The closing line of the front matter is gone, so the block stands before the next rule.
        "---\nupdated: a\n<!-- sync:start -->\n<!-- sync:end -->\n---\nx".to_owned(),
        note.replace("updated", "date"),
        note.replace("title: a", "updated: a"),
        note.replace("---\n", "--\n"),
        note.replace("<!-- sync:end -->", ""),
        note.replace("<!-- sync:end -->", "<!-- sync:end --><!-- sync:end -->"),
        note.replace("start", "x")
            .replace("end", "start")
            .replace("x", "end"),
    ] {
        assert_eq!(
            replace_block(&broken, "b", "2026-12-25", 1),
            None,
            "{broken}"
        );
        assert_eq!(
            insert_block(&broken, "b", "2026-12-25", 2),
            None,
            "{broken}"
        );
    }
}
