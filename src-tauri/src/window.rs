//! The one window. It is made when a person asks for it and goes away when it is closed.

use std::thread;
use tauri::webview::NewWindowResponse;
use tauri::{AppHandle, Manager, Url, WebviewUrl, WebviewWindowBuilder};

pub const MAIN: &str = "main";

/// Shows the window. Windows can hang when a window is made inside a handler of its events, so
/// another thread asks for it.
pub fn open(app: &AppHandle) {
    let app = app.clone();
    thread::spawn(move || {
        if let Some(window) = app.get_webview_window(MAIN) {
            let _ = window.unminimize();
            let _ = window.show();
            let _ = window.set_focus();
            return;
        }
        let title = if crate::DEVELOPMENT {
            "hy-home.receiver (개발용)"
        } else {
            "hy-home.receiver"
        };
        // A second request at the same time finds the name taken, and the window is there.
        let _ = WebviewWindowBuilder::new(&app, MAIN, WebviewUrl::default())
            .title(title)
            .inner_size(1080.0, 760.0)
            // Windows would keep what a person types into a field.
            .general_autofill_enabled(false)
            .on_navigation(is_own)
            .on_new_window(|_, _| NewWindowResponse::Deny)
            .build();
    });
}

/// Whether the address is a page of this app. On Windows they all have this one origin.
pub fn is_own(address: &Url) -> bool {
    address.origin().ascii_serialization() == "http://tauri.localhost"
        && address.username().is_empty()
        && address.password().is_none()
}
