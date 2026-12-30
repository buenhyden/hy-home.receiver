//! The only tests that touch the Credential Manager of the PC. It loses changes that come at the
//! same time, so they run one behind the other, and each one shows that it left nothing.

use hy_home_receiver::domain::settings::Tokens;
use hy_home_receiver::domain::tokens::{Kind, TokenStore};
use std::sync::{Mutex, MutexGuard};
use std::thread;
use windows_sys::Win32::Security::Credentials::{
    CRED_PERSIST_LOCAL_MACHINE, CRED_TYPE_GENERIC, CREDENTIALW, CredWriteW,
};

const KINDS: [Kind; 3] = [Kind::Read, Kind::Ack, Kind::Signal];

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
            assert_eq!(deleted, [Ok(()); 3]);
            assert_eq!(left, [Ok(None), Ok(None), Ok(None)]);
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
    store.delete(Kind::Read).unwrap();
    assert_eq!(store.load(Kind::Read), Ok(None));
    assert_eq!(store.load(Kind::Ack), Ok(Some("synthetic-ack".into())));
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
