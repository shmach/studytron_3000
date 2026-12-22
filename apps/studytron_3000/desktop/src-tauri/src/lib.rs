mod server;

use serde::{Deserialize, Serialize};

#[tauri::command]
fn hello() -> String {
    println!("Hello!");
    "hello".to_string()
}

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
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .invoke_handler(tauri::generate_handler![
            hello,
            check_port,
            server::get_api_base_url
        ])
        .setup(|app| server::start(app))
        .build(tauri::generate_context!())
        .expect("error while building tauri application");

    app.run(|app_handle, event| {
        if let tauri::RunEvent::Exit = event {
            server::stop(app_handle);
        }
    })
}
