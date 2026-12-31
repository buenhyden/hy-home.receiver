//! The tokens, in the Windows Credential Manager and nowhere else.

use std::ptr::null_mut;
use std::sync::{Mutex, MutexGuard};
use windows_sys::Win32::Foundation::{ERROR_NOT_FOUND, GetLastError};
use windows_sys::Win32::Security::Credentials::{
    CRED_MAX_CREDENTIAL_BLOB_SIZE, CRED_PERSIST_LOCAL_MACHINE, CRED_TYPE_GENERIC, CREDENTIALW,
    CredDeleteW, CredFree, CredReadW, CredWriteW,
};

const FAILED: &str = "TOKEN_STORE";

/// Windows loses changes that come at the same time: a stored credential is gone, or a deleted one
/// is back. Every call of this app waits for the one before.
static ONE: Mutex<()> = Mutex::new(());

fn one() -> MutexGuard<'static, ()> {
    ONE.lock().unwrap_or_else(|error| error.into_inner())
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Kind {
    Read,
    Ack,
    Signal,
    Wiki,
    WikiSend,
}

impl Kind {
    /// The name that the screen uses.
    pub fn parse(name: &str) -> Result<Kind, &'static str> {
        match name {
            "read" => Ok(Kind::Read),
            "ack" => Ok(Kind::Ack),
            "signal" => Ok(Kind::Signal),
            "wiki" => Ok(Kind::Wiki),
            "wiki_send" => Ok(Kind::WikiSend),
            _ => Err("TOKEN_KIND"),
        }
    }
}

/// The credentials of one app. A development build has another name, and so other tokens.
pub struct TokenStore {
    app: String,
}

impl TokenStore {
    pub fn new(app: &str) -> Self {
        TokenStore { app: app.into() }
    }

    fn target(&self, kind: Kind) -> Vec<u16> {
        let kind = match kind {
            Kind::Read => "read",
            Kind::Ack => "ack",
            Kind::Signal => "signal",
            Kind::Wiki => "wiki",
            Kind::WikiSend => "wiki-send",
        };
        wide(&format!("{}/{kind}-token", self.app))
    }

    /// Stores a token for this user on this PC. The credential does not roam to another one.
    /// It is read again, because a change of another program can undo it.
    pub fn save(&self, kind: Kind, token: &str) -> Result<(), &'static str> {
        if token.is_empty() || token.len() > CRED_MAX_CREDENTIAL_BLOB_SIZE as usize {
            return Err("CONFIG_TOKEN");
        }
        let mut target = self.target(kind);
        let mut user = wide(&self.app);
        let credential = CREDENTIALW {
            Type: CRED_TYPE_GENERIC,
            TargetName: target.as_mut_ptr(),
            UserName: user.as_mut_ptr(),
            CredentialBlobSize: token.len() as u32,
            // Windows only reads the token through this pointer.
            CredentialBlob: token.as_ptr().cast_mut(),
            Persist: CRED_PERSIST_LOCAL_MACHINE,
            ..CREDENTIALW::default()
        };
        let _one = one();
        // SAFETY: every pointer lives until the call returns, and both names end with a zero.
        let good = unsafe { CredWriteW(&credential, 0) != 0 };
        let stored = good && self.read(kind)?.as_deref() == Some(token);
        stored.then_some(()).ok_or(FAILED)
    }

    /// `None` when there is no token.
    pub fn load(&self, kind: Kind) -> Result<Option<String>, &'static str> {
        let _one = one();
        self.read(kind)
    }

    /// Only the one whose turn it is calls this.
    fn read(&self, kind: Kind) -> Result<Option<String>, &'static str> {
        let target = self.target(kind);
        let mut found: *mut CREDENTIALW = null_mut();
        // SAFETY: the name ends with a zero, and `found` is a valid place for the result.
        if unsafe { CredReadW(target.as_ptr(), CRED_TYPE_GENERIC, 0, &mut found) } == 0 {
            return if not_found() { Ok(None) } else { Err(FAILED) };
        }
        // SAFETY: after success `found` points to one credential until CredFree. Its blob has the
        // given size, and an empty one may have no pointer.
        let bytes = unsafe {
            let credential = &*found;
            let bytes = match credential.CredentialBlob.cast_const() {
                blob if blob.is_null() => Vec::new(),
                blob => std::slice::from_raw_parts(blob, credential.CredentialBlobSize as usize)
                    .to_vec(),
            };
            CredFree(found.cast_const().cast());
            bytes
        };
        String::from_utf8(bytes).map(Some).or(Err(FAILED))
    }

    /// A token that is not there is deleted already.
    pub fn delete(&self, kind: Kind) -> Result<(), &'static str> {
        let _one = one();
        let target = self.target(kind);
        // SAFETY: the name ends with a zero.
        let good = unsafe { CredDeleteW(target.as_ptr(), CRED_TYPE_GENERIC, 0) } != 0;
        (good || not_found()).then_some(()).ok_or(FAILED)
    }
}

fn not_found() -> bool {
    // SAFETY: it only reads the last error of this thread.
    unsafe { GetLastError() == ERROR_NOT_FOUND }
}

/// The text as Windows takes it, with a zero at the end.
pub(crate) fn wide(text: &str) -> Vec<u16> {
    text.encode_utf16().chain([0]).collect()
}
