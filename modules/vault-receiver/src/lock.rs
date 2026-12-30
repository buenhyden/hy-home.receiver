//! The lock that keeps two receivers out of one Vault.
//!
//! The holder keeps the file open, and Windows deletes it with the last handle. So a release can
//! only delete the file of its own run, and a crash leaves no lock. The recovery below is for the
//! locks of the earlier receiver and of a PC that lost its power.

use serde_json::{Value, json};
use std::fs::{File, OpenOptions};
use std::io::{self, ErrorKind, Read, Seek, Write};
use std::os::windows::fs::OpenOptionsExt;
use std::os::windows::io::AsRawHandle;
use std::path::Path;
use std::time::{Duration, SystemTime};
use windows_sys::Win32::Foundation::{
    CloseHandle, ERROR_INVALID_PARAMETER, GENERIC_READ, GENERIC_WRITE, GetLastError, WAIT_OBJECT_0,
};
use windows_sys::Win32::Storage::FileSystem::{
    DELETE, FILE_DISPOSITION_INFO, FILE_FLAG_DELETE_ON_CLOSE, FILE_SHARE_READ, FileDispositionInfo,
    SetFileInformationByHandle,
};
use windows_sys::Win32::System::SystemInformation::GetTickCount64;
use windows_sys::Win32::System::Threading::{
    OpenProcess, PROCESS_SYNCHRONIZE, WaitForSingleObject,
};

const BUSY: &str = "ALREADY_RUNNING";
const UNSAFE: &str = "UNSAFE_PATH";

/// Held as long as the value lives.
#[derive(Debug)]
pub struct Lock {
    _file: File,
}

impl Lock {
    /// Takes the lock in the resources folder of the Vault.
    pub fn acquire(resources: &Path) -> Result<Self, &'static str> {
        let path = resources.join(".hermes-layout.lock");
        let recovery = resources.join(".hermes-layout-recovery.lock");
        for _ in 0..3 {
            if let Some(mut file) = create(&path).map_err(|_| UNSAFE)? {
                let owner =
                    json!({"pid": std::process::id(), "nonce": uuid::Uuid::new_v4().to_string()});
                // A lock that cannot be written goes with its handle.
                file.write_all(owner.to_string().as_bytes())
                    .and_then(|()| file.sync_all())
                    .map_err(|_| UNSAFE)?;
                return Ok(Self { _file: file });
            }
            // One recovery at a time, so no run deletes the new lock of another.
            let _recovery = create(&recovery).map_err(|_| UNSAFE)?.ok_or(BUSY)?;
            recover(&path)?;
        }
        Err(BUSY)
    }
}

/// Neither the path nor a folder above it may be a link.
pub(crate) fn no_link(path: &Path) -> io::Result<()> {
    for part in path.ancestors() {
        match part.symlink_metadata() {
            Ok(found) if found.is_symlink() => return Err(ErrorKind::InvalidInput.into()),
            Err(error) if error.kind() != ErrorKind::NotFound => return Err(error),
            _ => {}
        }
    }
    Ok(())
}

/// A new file that is deleted when it is closed, or `None` when there is one already. Others may
/// read it to judge it, but not delete it: after a change of the clock a living lock looks stale.
fn create(path: &Path) -> io::Result<Option<File>> {
    let mut tries = 0;
    loop {
        let file = no_link(path).and_then(|()| {
            OpenOptions::new()
                .write(true)
                .access_mode(GENERIC_WRITE | DELETE)
                .create_new(true)
                .share_mode(FILE_SHARE_READ)
                .custom_flags(FILE_FLAG_DELETE_ON_CLOSE)
                .open(path)
        });
        match file {
            Ok(file) => return Ok(Some(file)),
            Err(error) if error.kind() == ErrorKind::AlreadyExists => return Ok(None),
            // Windows denies access for the moment in which another run deletes its file.
            Err(error) if error.kind() == ErrorKind::PermissionDenied && tries < 10 => {
                tries += 1;
                std::thread::sleep(Duration::from_millis(20));
            }
            Err(error) => return Err(error),
        }
    }
}

/// Deletes a stale lock. The handle that was judged is the one that deletes.
fn recover(path: &Path) -> Result<(), &'static str> {
    let file = OpenOptions::new()
        .read(true)
        .access_mode(GENERIC_READ | DELETE)
        .open(path);
    let mut file = match file {
        Ok(file) => file,
        Err(error) if error.kind() == ErrorKind::NotFound => return Ok(()),
        Err(_) => return Err(BUSY),
    };
    let mut read = || {
        let mut bytes = Vec::new();
        file.rewind()?;
        file.read_to_end(&mut bytes)?;
        Ok::<_, io::Error>((bytes, file.metadata()?.modified()?))
    };
    let (bytes, changed) = read().map_err(|_| BUSY)?;
    let pid = owner(&bytes).ok_or(BUSY)?;
    if is_alive(pid) && changed >= started() {
        return Err(BUSY);
    }
    if read().map_err(|_| BUSY)? != (bytes, changed) {
        return Err(BUSY);
    }
    let delete = FILE_DISPOSITION_INFO { DeleteFile: true };
    // SAFETY: the handle is open, and the pointer and the size are those of the structure.
    let deleted = unsafe {
        SetFileInformationByHandle(
            file.as_raw_handle(),
            FileDispositionInfo,
            (&raw const delete).cast(),
            size_of_val(&delete) as u32,
        )
    };
    // It fails when its holder has just deleted it.
    if deleted == 0 { Err(BUSY) } else { Ok(()) }
}

/// The process of a complete lock; a lock of another form belongs to no one we can judge.
fn owner(bytes: &[u8]) -> Option<u64> {
    let owner: Value = serde_json::from_slice(bytes).ok()?;
    owner.get("nonce")?.as_str()?;
    let pid = owner.get("pid")?.as_u64()?;
    // The largest whole number that the earlier receiver accepts.
    (1..=9_007_199_254_740_991).contains(&pid).then_some(pid)
}

/// A process that may not be opened counts as alive.
fn is_alive(pid: u64) -> bool {
    let Ok(pid) = u32::try_from(pid) else {
        return false;
    };
    // SAFETY: plain values go in, and the handle is closed once.
    unsafe {
        let process = OpenProcess(PROCESS_SYNCHRONIZE, 0, pid);
        if process.is_null() {
            return GetLastError() != ERROR_INVALID_PARAMETER;
        }
        let ended = WaitForSingleObject(process, 0) == WAIT_OBJECT_0;
        CloseHandle(process);
        !ended
    }
}

/// When the PC was started.
fn started() -> SystemTime {
    // SAFETY: the function takes nothing and cannot fail.
    SystemTime::now() - Duration::from_millis(unsafe { GetTickCount64() })
}
