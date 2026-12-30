mod common;

use common::Credentials;
use hy_home_receiver::domain::tokens::{Kind, TokenStore};

#[test]
fn a_token_is_stored_replaced_and_deleted() {
    let store = Credentials::new();
    let store = &store.0;
    assert_eq!(store.load(Kind::Read), Ok(None));
    store.save(Kind::Read, "synthetic-first").unwrap();
    store.save(Kind::Ack, "synthetic-ack").unwrap();
    store.save(Kind::Read, "synthetic-second").unwrap();
    assert_eq!(store.load(Kind::Read), Ok(Some("synthetic-second".into())));
    assert_eq!(store.load(Kind::Ack), Ok(Some("synthetic-ack".into())));
    assert_eq!(store.load(Kind::Signal), Ok(None));
    store.delete(Kind::Read).unwrap();
    assert_eq!(store.load(Kind::Read), Ok(None));
    assert_eq!(store.load(Kind::Ack), Ok(Some("synthetic-ack".into())));
    assert_eq!(store.delete(Kind::Read), Ok(()));
}

#[test]
fn a_token_that_cannot_be_stored_leaves_the_earlier_one() {
    let store = Credentials::new();
    let store = &store.0;
    store.save(Kind::Signal, "synthetic-signal").unwrap();
    for bad in [String::new(), "x".repeat(2561)] {
        assert_eq!(store.save(Kind::Signal, &bad), Err("CONFIG_TOKEN"));
    }
    let kept = store.load(Kind::Signal);
    assert_eq!(kept, Ok(Some("synthetic-signal".into())));
}

#[test]
fn another_app_has_other_tokens() {
    let (one, two) = (Credentials::new(), Credentials::new());
    one.0.save(Kind::Read, "synthetic-one").unwrap();
    assert_eq!(two.0.load(Kind::Read), Ok(None));
    let _: &TokenStore = &two.0;
}
