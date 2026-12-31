/// The commands that the window may be allowed to call. `capabilities/default.json` allows them.
const COMMANDS: &[&str] = &[
    "read_state",
    "save_settings",
    "set_autostart",
    "save_token",
    "delete_token",
    "pick_path",
    "import_settings",
    "receive_now",
    "wiki_projects",
    "wiki_search",
    "wiki_answer_models",
    "wiki_answer",
    "wiki_evidence",
    "wiki_document",
    "wiki_beside",
    "wiki_open_source",
    "wiki_library_projects",
    "wiki_library",
    "wiki_send_file",
    "wiki_send_link",
    "open_link",
];

fn main() {
    // tauri::generate_context! needs this folder; a clean checkout has no built frontend.
    std::fs::create_dir_all("../frontend/dist").expect("create ../frontend/dist");
    println!("cargo:rerun-if-changed=../frontend/dist");
    let commands = tauri_build::AppManifest::new().commands(COMMANDS);
    tauri_build::try_build(tauri_build::Attributes::new().app_manifest(commands))
        .expect("prepare the application");
}
