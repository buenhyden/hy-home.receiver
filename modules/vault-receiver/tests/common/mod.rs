//! What more than one test file needs.

// Not every test file needs all of it.
#![allow(dead_code)]

use std::fs;
use std::path::PathBuf;
use std::process::Command;

/// An empty folder that is gone after the test.
pub struct Folder(pub PathBuf);

impl Folder {
    pub fn new() -> Self {
        let path = std::env::temp_dir().join(format!("vault-receiver-{}", uuid::Uuid::new_v4()));
        fs::create_dir(&path).unwrap();
        // The temporary folder of a runner can have a short name or stand behind a link.
        Self(PathBuf::from(
            fs::canonicalize(path)
                .unwrap()
                .to_str()
                .unwrap()
                .trim_start_matches(r"\\?\"),
        ))
    }

    pub fn file(&self, name: &str) -> PathBuf {
        self.0.join(name)
    }

    /// Makes `link` a junction to the folder `real`; both are names in this folder.
    pub fn junction(&self, link: &str, real: &str) {
        let made = Command::new("cmd")
            .args(["/c", "mklink", "/J"])
            // `cmd` takes a name behind `/` for an option.
            .args([link, real].map(|name| self.file(&name.replace('/', "\\"))))
            .output()
            .unwrap();
        assert!(made.status.success());
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}
