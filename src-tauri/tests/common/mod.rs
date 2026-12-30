#![allow(dead_code)]

use std::fs;
use std::path::PathBuf;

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
