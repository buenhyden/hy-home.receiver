//! The lock file, its recovery and its release.

use serde_json::{Value, json};
use std::fs::{self, File};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Duration, SystemTime};
use vault_receiver::lock::Lock;

const LOCK: &str = ".hermes-layout.lock";
const RECOVERY: &str = ".hermes-layout-recovery.lock";
/// The System process: it always runs, and no one may open it.
const SYSTEM: u32 = 4;

/// An empty folder that is gone after the test.
struct Folder(PathBuf);

impl Folder {
    fn new() -> Self {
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
    fn file(&self, name: &str) -> PathBuf {
        self.0.join(name)
    }
    fn owned_by(&self, pid: u32) {
        let owner = json!({"pid": pid, "nonce": "n"}).to_string();
        fs::write(self.file(LOCK), owner).unwrap();
    }
    fn refused(&self) -> &'static str {
        Lock::acquire(&self.0).unwrap_err()
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

/// The ID of a process that has ended.
fn ended() -> u32 {
    let mut child = Command::new("cmd").args(["/c", "exit"]).spawn().unwrap();
    child.wait().unwrap();
    child.id()
}

fn age(file: &Path) {
    let year = Duration::from_secs(365 * 86_400);
    let file = File::options().write(true).open(file).unwrap();
    file.set_modified(SystemTime::now() - year).unwrap();
}

#[test]
fn one_holder_at_a_time() {
    let folder = Folder::new();
    let lock = Lock::acquire(&folder.0).unwrap();
    let text = fs::read_to_string(folder.file(LOCK)).unwrap();
    let owner: Value = serde_json::from_str(&text).unwrap();
    assert_eq!(owner["pid"], std::process::id());
    assert!(uuid::Uuid::parse_str(owner["nonce"].as_str().unwrap()).is_ok());
    assert_eq!(owner.as_object().unwrap().len(), 2);
    assert_eq!(folder.refused(), "ALREADY_RUNNING");
    drop(lock);
    assert_eq!(fs::read_dir(&folder.0).unwrap().count(), 0);
    drop(Lock::acquire(&folder.0).unwrap());
}

#[test]
fn a_stale_lock_is_recovered() {
    let folder = Folder::new();
    folder.owned_by(ended());
    drop(Lock::acquire(&folder.0).unwrap());
    // Its process ID was given to another process after a restart of the PC.
    folder.owned_by(SYSTEM);
    age(&folder.file(LOCK));
    drop(Lock::acquire(&folder.0).unwrap());
    assert_eq!(fs::read_dir(&folder.0).unwrap().count(), 0);
}

#[test]
fn the_lock_of_a_living_process_stays() {
    let folder = Folder::new();
    for pid in [std::process::id(), SYSTEM] {
        folder.owned_by(pid);
        let before = fs::read(folder.file(LOCK)).unwrap();
        assert_eq!(folder.refused(), "ALREADY_RUNNING");
        assert_eq!(fs::read(folder.file(LOCK)).unwrap(), before);
        assert!(!folder.file(RECOVERY).exists());
    }
}

#[test]
fn a_lock_of_another_form_is_never_recovered() {
    let folder = Folder::new();
    let pid = ended();
    for owner in [
        String::new(),
        "{".to_owned(),
        "null".to_owned(),
        format!("[{pid}]"),
        format!("{{\"pid\":{pid}}}"),
        format!("{{\"pid\":{pid},\"nonce\":1}}"),
        format!("{{\"pid\":\"{pid}\",\"nonce\":\"n\"}}"),
        "{\"pid\":0,\"nonce\":\"n\"}".to_owned(),
        "{\"pid\":-1,\"nonce\":\"n\"}".to_owned(),
        "{\"pid\":1.5,\"nonce\":\"n\"}".to_owned(),
        "{\"pid\":9007199254740992,\"nonce\":\"n\"}".to_owned(),
    ] {
        fs::write(folder.file(LOCK), &owner).unwrap();
        age(&folder.file(LOCK));
        assert_eq!(folder.refused(), "ALREADY_RUNNING", "{owner}");
        assert_eq!(fs::read_to_string(folder.file(LOCK)).unwrap(), owner);
    }
}

#[test]
fn a_recovery_by_another_run_stops_this_one() {
    let folder = Folder::new();
    folder.owned_by(ended());
    fs::write(folder.file(RECOVERY), "").unwrap();
    assert_eq!(folder.refused(), "ALREADY_RUNNING");
    assert!(folder.file(LOCK).exists() && folder.file(RECOVERY).exists());
}

#[test]
fn a_release_leaves_the_file_of_another_run() {
    let folder = Folder::new();
    let lock = Lock::acquire(&folder.0).unwrap();
    fs::rename(folder.file(LOCK), folder.file("moved")).unwrap();
    folder.owned_by(SYSTEM);
    drop(lock);
    assert!(folder.file(LOCK).exists());
    assert!(!folder.file("moved").exists());
}

#[test]
fn a_link_or_a_missing_folder_is_refused() {
    let folder = Folder::new();
    fs::create_dir(folder.file("real")).unwrap();
    let link = folder.file("link");
    let made = Command::new("cmd")
        .args(["/c", "mklink", "/J"])
        .args([&link, &folder.file("real")])
        .output()
        .unwrap();
    assert!(made.status.success());
    for path in [link.clone(), link.join("inner"), folder.file("missing")] {
        assert_eq!(Lock::acquire(&path).err(), Some("UNSAFE_PATH"), "{path:?}");
    }
    assert_eq!(fs::read_dir(folder.file("real")).unwrap().count(), 0);
    fs::remove_dir(link).unwrap();
}

#[test]
fn only_one_of_many_recovers() {
    let folder = Folder::new();
    for _ in 0..50 {
        folder.owned_by(ended_once());
        let start = std::sync::Barrier::new(8);
        let taken: Vec<_> = std::thread::scope(|scope| {
            let runs: Vec<_> = (0..8)
                .map(|_| {
                    scope.spawn(|| {
                        start.wait();
                        Lock::acquire(&folder.0)
                    })
                })
                .collect();
            runs.into_iter().map(|run| run.join().unwrap()).collect()
        });
        // Every lock is still held here.
        assert!(taken.iter().filter(|lock| lock.is_ok()).count() <= 1);
        for refused in taken.iter().filter_map(|lock| lock.as_ref().err()) {
            assert_eq!(*refused, "ALREADY_RUNNING");
        }
        drop(taken);
        let _ = fs::remove_file(folder.file(LOCK));
    }
}

fn ended_once() -> u32 {
    static PID: std::sync::LazyLock<u32> = std::sync::LazyLock::new(ended);
    *PID
}

/// Runs in a process of its own for the test below.
#[test]
#[ignore = "a helper"]
fn hold_until_killed() {
    let folder = std::env::var("LOCK_TEST_FOLDER").unwrap();
    let _lock = Lock::acquire(Path::new(&folder)).unwrap();
    std::thread::sleep(Duration::from_secs(60));
}

#[test]
fn a_killed_process_leaves_no_lock() {
    let folder = Folder::new();
    let mut child = Command::new(std::env::current_exe().unwrap())
        .args(["--exact", "hold_until_killed", "--ignored"])
        .env("LOCK_TEST_FOLDER", &folder.0)
        .stdout(std::process::Stdio::null())
        .spawn()
        .unwrap();
    let mut waited = 0;
    while !folder.file(LOCK).exists() && waited < 200 {
        std::thread::sleep(Duration::from_millis(50));
        waited += 1;
    }
    let held = folder.file(LOCK).exists();
    child.kill().unwrap();
    child.wait().unwrap();
    assert!(held);
    drop(Lock::acquire(&folder.0).unwrap());
}
