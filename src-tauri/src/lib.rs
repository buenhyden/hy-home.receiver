pub mod commands;
pub mod domain;
mod tray;
pub mod window;

use domain::receiver::Receiver;
use domain::screen::{News, screen};
use domain::settings::{SettingsStore, Tokens};
use domain::tokens::TokenStore;
use domain::wiki::Reader;
use std::panic::{AssertUnwindSafe, catch_unwind};
use std::sync::Arc;
use std::thread;
use tauri::{App, Emitter, Manager, RunEvent};
use tauri_plugin_autostart::ManagerExt;
use vault_receiver::run::{Options, run as receive};

/// A build for development is another app for Windows: it has its own settings, tokens and place
/// in the tray, and it never starts at sign-in.
pub const DEVELOPMENT: bool = cfg!(debug_assertions);

/// Windows starts the app with this, and then no window opens.
const SIGN_IN: &str = "--sign-in";
/// Tells the screen to read the state again. It carries nothing.
const CHANGED: &str = "state-changed";

pub fn run() {
    let mut context = tauri::generate_context!();
    if DEVELOPMENT {
        context.config_mut().identifier.push_str(".dev");
    }
    tauri::Builder::default()
        // First, so that a second app ends before it does anything.
        .plugin(tauri_plugin_single_instance::init(|app, args, _| {
            if !args.iter().any(|arg| arg == SIGN_IN) {
                window::open(app);
            }
        }))
        .plugin(tauri_plugin_autostart::Builder::new().arg(SIGN_IN).build())
        .plugin(tauri_plugin_dialog::init())
        .invoke_handler(tauri::generate_handler![
            commands::read_state,
            commands::save_settings,
            commands::set_autostart,
            commands::save_token,
            commands::delete_token,
            commands::pick_path,
            commands::import_settings,
            commands::receive_now,
            commands::wiki_projects,
            commands::wiki_search,
            commands::wiki_answer_models,
            commands::wiki_answer,
            commands::wiki_evidence,
            commands::wiki_document,
            commands::wiki_beside,
            commands::wiki_open_source,
            commands::wiki_library_projects,
            commands::wiki_library,
            commands::wiki_send_file,
            commands::wiki_send_link,
            commands::open_link,
        ])
        .setup(set_up)
        .build(context)
        .expect("error while starting the application")
        .run(|app, event| {
            // The last window was closed. Without a tray nobody could end the app.
            if let RunEvent::ExitRequested {
                code: None, api, ..
            } = event
                && tray::is_there(app)
            {
                api.prevent_exit();
            }
        });
}

fn set_up(app: &mut App) -> Result<(), Box<dyn std::error::Error>> {
    let handle = app.handle().clone();
    let name = app.config().identifier.clone();
    let settings = SettingsStore::new(app.path().app_config_dir()?);
    // Before a window or a command can save. The screen shows a file that cannot be read, and
    // whether the start at sign-in is on.
    let register = || drop(app.autolaunch().enable());
    let _ = settings.open((!DEVELOPMENT).then_some(&register));

    let (store, changed) = (TokenStore::new(&name), handle.clone());
    let receiver = Receiver::new(
        settings,
        move || Tokens::load(&store),
        move |ready| {
            // A fault in the notice must not cost the run.
            let _ = catch_unwind(AssertUnwindSafe(|| tell(&changed)));
            receive(ready, &Options::default())
        },
    );
    let receiver = Arc::new(receiver);
    app.manage(receiver.clone());
    app.manage(Arc::new(Reader::new(receiver.clone())));
    app.manage(News::default());
    app.manage(TokenStore::new(&name));

    let tray = tray::make(&handle);
    let args = &app.env().args_os;
    if tray.is_err() || !args.iter().any(|arg| arg == SIGN_IN) {
        window::open(&handle);
    }
    // The only caller, so that no two runs overlap.
    thread::spawn(move || receiver.work(|| tell(&handle)));
    Ok(())
}

fn tell(app: &tauri::AppHandle) {
    let state = screen(&app.state::<Arc<Receiver>>());
    tray::tell(app, &state);
    if app.state::<News>().are(state) {
        let _ = app.emit(CHANGED, ());
    }
}
