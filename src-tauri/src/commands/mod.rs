//! Tauri command functions: thin, validate every argument, call domain.
//!
//! They run outside the main thread, because they read files and wait for dialogs. An error is a
//! code. No command returns a token. Only Tauri answers with a text, to an argument of the wrong
//! type, and that text can repeat the argument to the window that sent it.

use crate::domain::import::import;
use crate::domain::receiver::Receiver;
use crate::domain::screen::{self, Screen};
use crate::domain::settings::Settings;
use crate::domain::tokens::{Kind, TokenStore, wide};
use crate::domain::wiki::{Ask, Reader};
use serde::Serialize;
use std::path::PathBuf;
use std::ptr::{null, null_mut};
use std::sync::{Arc, mpsc};
use tauri::async_runtime::spawn_blocking;
use tauri::{AppHandle, State, WebviewWindow};
use tauri_plugin_autostart::ManagerExt;
use tauri_plugin_dialog::{DialogExt, FilePath};
use wiki::types;
use windows_sys::Win32::UI::Shell::ShellExecuteW;
use windows_sys::Win32::UI::WindowsAndMessaging::{
    IDOK, MB_DEFBUTTON2, MB_ICONWARNING, MB_OKCANCEL, MessageBoxW, SW_SHOWNORMAL,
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
        accepts(&window, "서버 주소 확인", &screen::question(servers))
    })
}

/// Asks in a dialog of Windows, which the code of the window cannot answer. The dialog of the
/// plugin has its yes as the default, so a key meant for another window could accept.
fn accepts(window: &WebviewWindow, title: &str, text: &str) -> bool {
    let (text, title) = (wide(text), wide(title));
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

/// Runs on a thread of its own, because the wiki may take minutes and a person may too. The other
/// commands and the receiver go on meanwhile.
async fn apart<T: Send + 'static>(
    reader: State<'_, Arc<Reader>>,
    work: impl FnOnce(&Reader) -> Answer<T> + Send + 'static,
) -> Answer<T> {
    let reader = reader.inner().clone();
    let done = spawn_blocking(move || work(&reader)).await;
    done.unwrap_or(Err("UNEXPECTED"))
}

#[tauri::command]
pub async fn wiki_projects(reader: State<'_, Arc<Reader>>) -> Answer<Vec<String>> {
    apart(reader, Reader::projects).await
}

#[tauri::command]
pub async fn wiki_search(reader: State<'_, Arc<Reader>>, ask: Ask) -> Answer<types::Found> {
    apart(reader, move |reader| reader.search(&ask)).await
}

#[tauri::command]
pub async fn wiki_answer_models(reader: State<'_, Arc<Reader>>) -> Answer<types::Models> {
    apart(reader, Reader::models).await
}

#[tauri::command]
pub async fn wiki_answer(
    window: WebviewWindow,
    reader: State<'_, Arc<Reader>>,
    ask: Ask,
    model: String,
) -> Answer<types::Answer> {
    let accepts = move |text: &str| accepts(&window, "다른 회사의 모델에 묻기", text);
    apart(reader, move |reader| reader.answer(&ask, &model, accepts)).await
}

#[tauri::command]
pub async fn wiki_evidence(
    reader: State<'_, Arc<Reader>>,
    document: String,
    ordinal: u32,
) -> Answer<types::Evidence> {
    apart(reader, move |reader| reader.evidence(&document, ordinal)).await
}

#[tauri::command]
pub async fn wiki_document(
    reader: State<'_, Arc<Reader>>,
    document: String,
) -> Answer<types::Document> {
    apart(reader, move |reader| reader.document(&document)).await
}

#[tauri::command]
pub async fn wiki_beside(
    reader: State<'_, Arc<Reader>>,
    document: String,
    path: String,
) -> Answer<types::Beside> {
    apart(reader, move |reader| reader.beside(&document, &path)).await
}

#[tauri::command]
pub async fn wiki_open_source(
    app: AppHandle,
    reader: State<'_, Arc<Reader>>,
    document: String,
    first_line: u32,
    last_line: u32,
) -> Answer<()> {
    let open = move |address: &str| browse(&app, address);
    let lines = (first_line, last_line);
    apart(reader, move |reader| {
        reader.open_source(&document, lines, open)
    })
    .await
}

#[tauri::command]
pub async fn open_link(
    window: WebviewWindow,
    app: AppHandle,
    reader: State<'_, Arc<Reader>>,
    address: String,
) -> Answer<()> {
    let accepts = move |text: &str| accepts(&window, "링크 열기", text);
    let open = move |address: &str| browse(&app, address);
    apart(reader, move |reader| {
        reader.open_link(&address, accepts, open)
    })
    .await
}

#[tauri::command]
pub async fn wiki_library_projects(reader: State<'_, Arc<Reader>>) -> Answer<Vec<String>> {
    apart(reader, Reader::takers).await
}

#[tauri::command]
pub async fn wiki_library(
    reader: State<'_, Arc<Reader>>,
    project: String,
) -> Answer<types::Library> {
    apart(reader, move |reader| reader.library(&project)).await
}

/// The person chooses the file here, so the window never names a path.
#[tauri::command]
pub async fn wiki_send_file(
    window: WebviewWindow,
    reader: State<'_, Arc<Reader>>,
    project: String,
) -> Answer<types::Sent> {
    let dialog = window.dialog().file().set_parent(&window);
    let dialog = dialog.add_filter("PDF", &["pdf"]);
    let pick = move || path(dialog.blocking_pick_file());
    let accepts = move |text: &str| accepts(&window, "위키로 파일 보내기", text);
    apart(reader, move |reader| {
        reader.send_file(&project, pick, accepts)
    })
    .await
}

#[tauri::command]
pub async fn wiki_send_link(
    window: WebviewWindow,
    reader: State<'_, Arc<Reader>>,
    project: String,
    address: String,
) -> Answer<types::Sent> {
    let accepts = move |text: &str| accepts(&window, "위키로 주소 보내기", text);
    apart(reader, move |reader| {
        reader.send_link(&project, &address, accepts)
    })
    .await
}

/// Opens an address that was checked in the browser of the person. Windows wants COM for this, and
/// the main thread has it.
fn browse(app: &AppHandle, address: &str) -> bool {
    let (verb, address) = (wide("open"), wide(address));
    let (done, opened) = mpsc::channel();
    let asked = app.run_on_main_thread(move || {
        let (verb, address) = (verb.as_ptr(), address.as_ptr());
        // SAFETY: both texts end with a zero and live until the call returns.
        let code =
            unsafe { ShellExecuteW(null_mut(), verb, address, null(), null(), SW_SHOWNORMAL) };
        let _ = done.send(code as usize > 32);
    });
    asked.is_ok() && opened.recv().unwrap_or(false)
}
