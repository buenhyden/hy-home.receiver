//! The icon in the tray, from which the app is opened and ended.

use crate::domain::receiver::Receiver;
use crate::domain::screen::Screen;
use crate::window;
use std::sync::Arc;
use std::thread;
use tauri::menu::{Menu, MenuItem};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager};

const ID: &str = "main";

pub fn make(app: &AppHandle) -> tauri::Result<()> {
    let item = |id, text| MenuItem::with_id(app, id, text, true, None::<&str>);
    let (open, receive) = (item("open", "열기")?, item("receive", "지금 받기")?);
    let menu = Menu::with_items(app, &[&open, &receive, &item("quit", "종료")?])?;
    let mut tray = TrayIconBuilder::with_id(ID)
        .menu(&menu)
        .show_menu_on_left_click(false)
        .on_menu_event(|app, event| match event.id().as_ref() {
            "open" => window::open(app),
            "receive" => receive_now(app),
            // Also in the middle of a run. The next one goes on from there.
            "quit" => app.exit(0),
            _ => {}
        })
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                window::open(tray.app_handle());
            }
        });
    if let Some(icon) = app.default_window_icon() {
        tray = tray.icon(icon.clone());
    }
    tray.build(app).map(drop)
}

pub fn is_there(app: &AppHandle) -> bool {
    app.tray_by_id(ID).is_some()
}

/// The tooltip tells the state and nothing else.
pub fn tell(app: &AppHandle, state: &Screen) {
    let text = if state.running {
        "받는 중"
    } else if state.next_seconds.is_none() {
        "받지 않음"
    } else if state
        .last
        .as_ref()
        .is_some_and(|last| last.failed.is_some())
    {
        "마지막 수신 실패"
    } else {
        "대기 중"
    };
    if let Some(tray) = app.tray_by_id(ID) {
        let _ = tray.set_tooltip(Some(format!("hy-home.receiver: {text}")));
    }
}

/// The window tells why there is no run. The look at the folders can take a while.
fn receive_now(app: &AppHandle) {
    let app = app.clone();
    thread::spawn(move || {
        let receiver = app.state::<Arc<Receiver>>();
        if receiver.receive_now().is_err() {
            window::open(&app);
        }
    });
}
