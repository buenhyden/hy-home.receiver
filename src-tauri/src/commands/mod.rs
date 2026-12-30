//! Tauri command functions: thin, validate every argument, call domain.
//!
//! They run outside the main thread, because they read files and wait for dialogs. An error is a
//! code. No command returns a token. Only Tauri answers with a text, to an argument of the wrong
//! type, and that text can repeat the argument to the window that sent it.

use crate::domain::import::import;
use crate::domain::receiver::Receiver;
use crate::domain::screen::{self, NewServer, Screen};
use crate::domain::settings::Settings;
use crate::domain::tokens::{Kind, TokenStore, wide};
use serde::Serialize;
use std::path::PathBuf;
use std::sync::Arc;
use tauri::{AppHandle, State, WebviewWindow};
use tauri_plugin_autostart::ManagerExt;
use tauri_plugin_dialog::{DialogExt, FilePath};
use windows_sys::Win32::UI::WindowsAndMessaging::{
    IDOK, MB_DEFBUTTON2, MB_ICONWARNING, MB_OKCANCEL, MessageBoxW,
};

type Answer<T> = Result<T, &'static str>;

#[derive(Serialize)]
pub struct Shown {
    #[serde(flatten)]
    screen: Screen,
    /// `None` when Windows does not tell, and in a development build, which never registers.
    autostart: Option<bool>,
}

#[derive(Serialize)]
pub struct Import {
    settings: Settings,
    study_notes: bool,
}

#[tauri::command(async)]
pub fn read_state(app: AppHandle, receiver: State<'_, Arc<Receiver>>) -> Shown {
    let autostart = || app.autolaunch().is_enabled().ok();
    Shown {
        screen: screen::screen(&receiver),
        autostart: (!crate::DEVELOPMENT).then(autostart).flatten(),
    }
}

#[tauri::command(async)]
pub fn save_settings(
    window: WebviewWindow,
    receiver: State<'_, Arc<Receiver>>,
    settings: Settings,
    confirmed: bool,
) -> Answer<()> {
    screen::save(&receiver, &settings, confirmed, |servers| {
        accepts(&window, servers)
    })
}

/// Asks in a dialog of Windows, which the code of the window cannot answer. The dialog of the
/// plugin has its yes as the default, so a key meant for another window could accept.
fn accepts(window: &WebviewWindow, servers: &[NewServer]) -> bool {
    let line = |new: &NewServer| {
        let what = match new.setting {
            "gateway" => "Gateway (읽기, 수신 확인 토큰)",
            _ => "신호 (신호 토큰)",
        };
        format!("{what}\n{}\n\n", new.server)
    };
    let lines: String = servers.iter().map(line).collect();
    let text = wide(&format!(
        "이제부터 아래 서버로 토큰을 보냅니다.\n\n{lines}직접 바꾼 주소가 맞으면 확인을, 아니면 취소를 누르세요."
    ));
    let title = wide("서버 주소 확인");
    let Ok(owner) = window.hwnd() else {
        return false;
    };
    let style = MB_OKCANCEL | MB_ICONWARNING | MB_DEFBUTTON2;
    // SAFETY: both texts end with a zero and live until the call returns.
    unsafe { MessageBoxW(owner.0, text.as_ptr(), title.as_ptr(), style) == IDOK }
}

#[tauri::command(async)]
pub fn set_autostart(app: AppHandle, on: bool) -> Answer<()> {
    if crate::DEVELOPMENT {
        return Err("DEVELOPMENT");
    }
    let autostart = app.autolaunch();
    let done = if on {
        autostart.enable()
    } else {
        autostart.disable()
    };
    done.or(Err("AUTOSTART"))?;
    // An entry that an administrator made for the whole PC stays, and the plugin does not say so.
    let is = autostart.is_enabled().or(Err("AUTOSTART"))?;
    (is == on).then_some(()).ok_or("AUTOSTART")
}

#[tauri::command(async)]
pub fn save_token(
    tokens: State<'_, TokenStore>,
    receiver: State<'_, Arc<Receiver>>,
    kind: String,
    token: String,
) -> Answer<()> {
    let saved = tokens.save(Kind::parse(&kind)?, &token);
    receiver.wake();
    saved
}

#[tauri::command(async)]
pub fn delete_token(
    tokens: State<'_, TokenStore>,
    receiver: State<'_, Arc<Receiver>>,
    kind: String,
) -> Answer<()> {
    let deleted = tokens.delete(Kind::parse(&kind)?);
    receiver.wake();
    deleted
}

/// `None` when the person chose nothing.
#[tauri::command(async)]
pub fn pick_path(window: WebviewWindow, folder: bool) -> Answer<Option<String>> {
    let dialog = window.dialog().file().set_parent(&window);
    let picked = if folder {
        dialog.blocking_pick_folder()
    } else {
        dialog.blocking_pick_file()
    };
    let text = |path: PathBuf| path.into_os_string().into_string().or(Err("PATH"));
    path(picked)?.map(text).transpose()
}

/// Fills the settings of the screen from a file that the person chooses. It saves nothing.
#[tauri::command(async)]
pub fn import_settings(window: WebviewWindow, settings: Settings) -> Answer<Option<Import>> {
    let dialog = window.dialog().file().set_parent(&window);
    let picked = dialog.add_filter("JSON", &["json"]).blocking_pick_file();
    let Some(file) = path(picked)? else {
        return Ok(None);
    };
    let found = import(&file, &settings)?;
    Ok(Some(Import {
        settings: found.settings,
        study_notes: found.study_notes,
    }))
}

#[tauri::command(async)]
pub fn receive_now(receiver: State<'_, Arc<Receiver>>) -> Answer<()> {
    receiver.receive_now()
}

fn path(picked: Option<FilePath>) -> Answer<Option<PathBuf>> {
    let path = |file: FilePath| file.into_path().or(Err("PATH"));
    picked.map(path).transpose()
}
