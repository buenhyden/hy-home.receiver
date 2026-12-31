//! The only tests that touch the Credential Manager of the PC. It loses changes that come at the
//! same time, so they run one behind the other, and each one shows that it left nothing.

mod common;

use hy_home_receiver::domain::receiver::Receiver;
use hy_home_receiver::domain::screen::screen;
use hy_home_receiver::domain::settings::{SettingsStore, Tokens};
use hy_home_receiver::domain::tokens::{Kind, TokenStore};
use std::sync::{Mutex, MutexGuard};
use std::thread;
use vault_receiver::config::Ready;
use vault_receiver::run::Summary;
use windows_sys::Win32::Security::Credentials::{
    CRED_PERSIST_LOCAL_MACHINE, CRED_TYPE_GENERIC, CREDENTIALW, CredWriteW,
};

const KINDS: [Kind; 5] = [
    Kind::Read,
    Kind::Ack,
    Kind::Signal,
    Kind::Wiki,
    Kind::WikiSend,
];

static TURN: Mutex<()> = Mutex::new(());

/// Credentials with a name of their own, which go away with the test.
struct Credentials {
    store: TokenStore,
    name: String,
    _turn: MutexGuard<'static, ()>,
}

impl Credentials {
    fn new() -> Self {
        let turn = TURN.lock().unwrap_or_else(|error| error.into_inner());
        let name = format!("hy-home-receiver-test-{}", uuid::Uuid::new_v4());
        Credentials {
            store: TokenStore::new(&name),
            name,
            _turn: turn,
        }
    }
}

impl Drop for Credentials {
    fn drop(&mut self) {
        let deleted = KINDS.map(|kind| self.store.delete(kind));
        let left = KINDS.map(|kind| self.store.load(kind));
        if !thread::panicking() {
            assert_eq!(deleted, [Ok(()); 5]);
            assert_eq!(left, [const { Ok(None) }; 5]);
        }
    }
}

#[test]
fn a_token_is_stored_replaced_and_deleted() {
    let credentials = Credentials::new();
    let store = &credentials.store;
    assert_eq!(store.load(Kind::Read), Ok(None));
    store.save(Kind::Read, "synthetic-first").unwrap();
    store.save(Kind::Ack, "synthetic-ack").unwrap();
    store.save(Kind::Read, "synthetic-second").unwrap();
    assert_eq!(store.load(Kind::Read), Ok(Some("synthetic-second".into())));
    assert_eq!(store.load(Kind::Ack), Ok(Some("synthetic-ack".into())));
    assert_eq!(store.load(Kind::Signal), Ok(None));
    assert_eq!(store.load(Kind::Wiki), Ok(None));
    store.save(Kind::Wiki, "synthetic-wiki").unwrap();
    store.delete(Kind::Read).unwrap();
    assert_eq!(store.load(Kind::Read), Ok(None));
    assert_eq!(store.load(Kind::Ack), Ok(Some("synthetic-ack".into())));
    assert_eq!(store.load(Kind::Wiki), Ok(Some("synthetic-wiki".into())));
    assert_eq!(store.load(Kind::WikiSend), Ok(None));
    store.save(Kind::WikiSend, "synthetic-send").unwrap();
    assert_eq!(store.load(Kind::Wiki), Ok(Some("synthetic-wiki".into())));
    assert_eq!(store.delete(Kind::Read), Ok(()));
    // Another app, such as the development build, has other tokens.
    let other = TokenStore::new(&format!("{}-other", credentials.name));
    assert_eq!(other.load(Kind::Ack), Ok(None));
}

#[test]
fn a_token_that_cannot_be_stored_leaves_the_earlier_one() {
    let credentials = Credentials::new();
    let store = &credentials.store;
    store.save(Kind::Signal, "synthetic-signal").unwrap();
    for bad in [String::new(), "x".repeat(2561)] {
        assert_eq!(store.save(Kind::Signal, &bad), Err("CONFIG_TOKEN"));
    }
    let kept = store.load(Kind::Signal);
    assert_eq!(kept, Ok(Some("synthetic-signal".into())));
}

#[test]
fn each_token_has_its_own_place_and_its_own_fault() {
    let credentials = Credentials::new();
    for kind in [Kind::Read, Kind::Ack] {
        let token = format!("synthetic-{kind:?}");
        credentials.store.save(kind, &token).unwrap();
    }
    // Another program put bytes that are no text into the place of the third one.
    let mut target: Vec<u16> = format!("{}/signal-token\0", credentials.name)
        .encode_utf16()
        .collect();
    let mut bytes = [0xff, 0xfe];
    let credential = CREDENTIALW {
        Type: CRED_TYPE_GENERIC,
        TargetName: target.as_mut_ptr(),
        CredentialBlobSize: 2,
        CredentialBlob: bytes.as_mut_ptr(),
        Persist: CRED_PERSIST_LOCAL_MACHINE,
        ..CREDENTIALW::default()
    };
    // SAFETY: every pointer lives until the call returns, and the name ends with a zero.
    assert_ne!(unsafe { CredWriteW(&credential, 0) }, 0);
    let tokens = Tokens::load(&credentials.store);
    assert_eq!(tokens.read, Ok(Some("synthetic-Read".into())));
    assert_eq!(tokens.ack, Ok(Some("synthetic-Ack".into())));
    assert_eq!(tokens.signal, Err("TOKEN_STORE"));
}

/// The app as it runs: the screen follows the store, and no answer or file has the token.
#[test]
fn the_screen_follows_the_store_without_the_token() {
    let credentials = Credentials::new();
    let folder = common::Folder::new();
    let store = TokenStore::new(&credentials.name);
    let receiver = Receiver::new(
        SettingsStore::new(folder.0.clone()),
        move || Tokens::load(&store),
        |_: &Ready| Summary::default(),
    );
    receiver.settings().open(None).unwrap();
    assert_eq!(screen(&receiver).tokens.read, "missing");
    let token = "synthetic-marked-token";
    credentials.store.save(Kind::Read, token).unwrap();
    assert_eq!(screen(&receiver).tokens.read, "set");
    let answer = serde_json::to_string(&screen(&receiver)).unwrap();
    let file = std::fs::read_to_string(folder.0.join("settings.json")).unwrap();
    assert!(!answer.contains("marked") && !file.contains("marked"));
    credentials.store.delete(Kind::Read).unwrap();
    assert_eq!(screen(&receiver).tokens.read, "missing");
}

/// Without the turns of the store some of these are lost.
#[test]
fn changes_at_the_same_time_are_all_kept() {
    let credentials = Credentials::new();
    thread::scope(|scope| {
        for kind in KINDS {
            let store = &credentials.store;
            scope.spawn(move || {
                for count in 0..15 {
                    let token = format!("synthetic-{count}");
                    assert_eq!(store.save(kind, &token), Ok(()));
                    assert_eq!(store.load(kind), Ok(Some(token)));
                    assert_eq!(store.delete(kind), Ok(()));
                    assert_eq!(store.load(kind), Ok(None));
                }
            });
        }
    });
}
