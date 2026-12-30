fn main() {
    // tauri::generate_context! needs this folder; a clean checkout has no built frontend.
    std::fs::create_dir_all("../frontend/dist").expect("create ../frontend/dist");
    println!("cargo:rerun-if-changed=../frontend/dist");
    tauri_build::build()
}
