// Learn more about Tauri commands at https://tauri.app/develop/calling-rust/
#[tauri::command]
fn hello() -> String {
    println!("Hello!");
    "hello".to_string()
}

use serde::{Deserialize, Serialize};

#[derive(Deserialize)]
struct PortRequest {
    port: u16,
}

#[derive(Serialize)]
struct PortStatus {
    port: u16,
    valid: bool,
}

#[tauri::command]
fn check_port(request: PortRequest) -> Result<PortStatus, String> {
    if request.port < 1024 {
        return Err("privileged port".to_string());
    }
    Ok(PortStatus {
        port: request.port,
        valid: true,
    })
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .invoke_handler(tauri::generate_handler![hello])
        .invoke_handler(tauri::generate_handler![check_port])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
