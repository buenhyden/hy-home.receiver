use serde_json::Value;
use vault_receiver::item_id::{item_hash, mail_hash, normalize_address};

fn vectors() -> Value {
    serde_json::from_str(include_str!("data/item-id-v1.vectors.json")).unwrap()
}

fn list(value: &Value) -> &[Value] {
    let list = value.as_array().unwrap();
    assert!(!list.is_empty());
    list
}

#[test]
fn addresses() {
    for v in list(&vectors()["vectors"]) {
        let address = v["address"].as_str().unwrap();
        assert_eq!(
            normalize_address(address).as_deref(),
            v["normalized"].as_str(),
            "{v}"
        );
        assert_eq!(item_hash(address).as_deref(), v["hash"].as_str(), "{v}");
    }
}

#[test]
fn mails() {
    for v in list(&vectors()["mail"]) {
        let text = |key: &str| v[key].as_str().unwrap();
        assert_eq!(
            mail_hash(text("source"), text("title")),
            text("hash"),
            "{v}"
        );
    }
}

#[test]
fn refused_addresses() {
    for v in list(&vectors()["refused"]) {
        assert_eq!(item_hash(v.as_str().unwrap()), None, "{v}");
    }
}

/// The text rules of a mail ID that no vector covers.
#[test]
fn mail_text_rules() {
    let expected = mail_hash("가 나", "[a] \\");
    // Decomposed letters, an escaped bracket and backslash, and the white space of the rule.
    assert_eq!(
        mail_hash(
            "\u{1100}\u{1161}\u{feff}\u{a0}\u{b098}\n",
            "\\[a\\]\u{3000}\\\\"
        ),
        expected
    );
    // U+0085 is white space for Rust, but not for the other receiver.
    assert_ne!(mail_hash("가\u{85}나", "[a] \\"), expected);
}
