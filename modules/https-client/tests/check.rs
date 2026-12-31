//! The real path of a local file.

use https_client::check::local;
use std::path::Path;

#[test]
fn a_file_keeps_its_name_and_can_be_opened() {
    let file = Path::new(env!("CARGO_MANIFEST_DIR")).join("Cargo.toml");
    // The tools may write the path of this folder with `..`, which is refused.
    let real = file.canonicalize().unwrap();
    let plain = real.display().to_string();
    let plain = Path::new(plain.trim_start_matches(r"\\?\"));
    let checked = local(plain).unwrap();
    // Paths compare without a separator at their end, so the text is compared.
    assert_eq!(checked.as_os_str(), real.as_os_str());
    assert!(std::fs::read(checked).is_ok());
    let missing = plain.with_file_name("not-there.txt");
    assert!(local(&missing).unwrap().ends_with("not-there.txt"));
}
