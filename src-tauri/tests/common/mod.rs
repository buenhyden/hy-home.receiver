#![allow(dead_code)]

use hy_home_receiver::domain::tokens::{Kind, TokenStore};
use std::fs;
use std::path::PathBuf;
use windows_sys::Win32::Security::Credentials::{
    CRED_PERSIST_LOCAL_MACHINE, CRED_TYPE_GENERIC, CREDENTIALW, CredWriteW,
};

/// A new folder that goes away with the test.
pub struct Folder(pub PathBuf);

impl Folder {
    pub fn new() -> Self {
        let name = format!("hy-home-receiver-test-{}", uuid::Uuid::new_v4());
        let path = std::env::temp_dir().join(name);
        fs::create_dir_all(&path).unwrap();
        Folder(fs::canonicalize(&path).map(plain).unwrap())
    }

    pub fn text(&self, name: &str) -> String {
        self.0.join(name).to_str().unwrap().into()
    }

    pub fn names(&self) -> Vec<String> {
        let entries = fs::read_dir(&self.0).unwrap();
        let mut names: Vec<String> = entries
            .map(|entry| entry.unwrap().file_name().into_string().unwrap())
            .collect();
        names.sort();
        names
    }
}

fn plain(path: PathBuf) -> PathBuf {
    path.to_str().unwrap().trim_start_matches(r"\\?\").into()
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

/// Credentials with a name of their own, which go away with the test.
pub struct Credentials(pub TokenStore, String);

impl Credentials {
    pub fn new() -> Self {
        let name = format!("hy-home-receiver-test-{}", uuid::Uuid::new_v4());
        Credentials(TokenStore::new(&name), name)
    }

    /// Puts bytes that are no text into the place of a token.
    pub fn break_token(&self, kind: Kind) {
        let kind = format!("{kind:?}").to_lowercase();
        let target = format!("{}/{kind}-token", self.1);
        let mut target: Vec<u16> = target.encode_utf16().chain([0]).collect();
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
    }
}

impl Drop for Credentials {
    fn drop(&mut self) {
        for kind in [Kind::Read, Kind::Ack, Kind::Signal] {
            let _ = self.0.delete(kind);
        }
    }
}
