use serde_json::Value;
use std::collections::BTreeSet;
use std::process::Command;

/// A module needs neither the window nor another module (PROD-ADR-0001), but may share the HTTPS
/// client (PROD-ADR-0002).
#[test]
fn no_tauri_and_no_local_package() {
    let output = Command::new(env!("CARGO"))
        .args(["metadata", "--locked", "--offline", "--format-version=1"])
        // The packages of other systems are not on this PC.
        .args(["--filter-platform", "x86_64-pc-windows-msvc"])
        .current_dir(env!("CARGO_MANIFEST_DIR"))
        .output()
        .unwrap();
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let metadata: Value = serde_json::from_slice(&output.stdout).unwrap();
    let find = |list: &Value, key: &str, value: &str| {
        let found = list.as_array().unwrap().iter().find(|p| p[key] == value);
        found.unwrap().clone()
    };
    let own = find(&metadata["packages"], "name", env!("CARGO_PKG_NAME"));
    let own = own["id"].as_str().unwrap().to_owned();

    let mut seen = BTreeSet::new();
    let mut open = vec![own.clone()];
    while let Some(id) = open.pop() {
        if !seen.insert(id.clone()) {
            continue;
        }
        let package = find(&metadata["packages"], "id", &id);
        let name = package["name"].as_str().unwrap();
        assert!(!name.starts_with("tauri"), "{name}");
        let local = package["source"].is_null() && name != "https-client";
        assert!(id == own || !local, "{name} is local");
        let node = find(&metadata["resolve"]["nodes"], "id", &id);
        let needs = node["dependencies"].as_array().unwrap();
        open.extend(needs.iter().map(|d| d.as_str().unwrap().to_owned()));
    }
    assert!(seen.len() > 1);
}

/// Every value comes in as an argument, so no variable of the earlier receiver has a say either.
#[test]
fn no_environment_variable() {
    let folder = concat!(env!("CARGO_MANIFEST_DIR"), "/src");
    let mut files = 0;
    for entry in std::fs::read_dir(folder).unwrap() {
        let path = entry.unwrap().path();
        let text = std::fs::read_to_string(&path).unwrap();
        for word in ["env::", "env!", "::env"] {
            assert!(!text.contains(word), "{word} in {}", path.display());
        }
        files += 1;
    }
    assert!(files > 1);
}
