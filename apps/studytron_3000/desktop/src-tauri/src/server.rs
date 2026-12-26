use std::{
    io::{Read, Write},
    net::{TcpListener, TcpStream},
    path::{Path, PathBuf},
    process::{Child, Command, Stdio},
    sync::Mutex,
    thread::sleep,
    time::{Duration, Instant},
};

use tauri::{path::BaseDirectory, App, AppHandle, Manager, State};

const IP_ADDRESS: &str = "127.0.0.1";
const CORS_ORIGINS: &str = "http://tauri.localhost,tauri://localhost";
const SERVER_EXE_ENV: &str = "STUDYTRON_SERVER_EXE";
const HEALTH_TIMEOUT: Duration = Duration::from_secs(20);

pub struct ServerState {
    port: u16,
    child: Mutex<Option<Child>>,
}

fn free_port() -> std::io::Result<u16> {
    // Port 0 let the OS pick any free port
    let listener = TcpListener::bind((IP_ADDRESS, 0))?;
    Ok(listener.local_addr()?.port()) // The listener drops the port so the server can use it
}

fn server_exe(app: &App) -> tauri::Result<PathBuf> {
    if let Ok(path) = std::env::var(SERVER_EXE_ENV) {
        return Ok(PathBuf::from(path));
    }

    let relative = if cfg!(windows) {
        "local-server/local-server.exe"
    } else {
        "local-server/local-server"
    };
    app.path().resolve(relative, BaseDirectory::Resource)
}

fn spawn_server(exe: &Path, port: u16) -> std::io::Result<Child> {
    let mut command = Command::new(exe);
    command
        .args(["--port", &port.to_string(), "--exit-when-stdin-closes"])
        .env("STUDYTRON_CORS_ORIGINS", CORS_ORIGINS)
        .stdin(Stdio::piped());

    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        command.creation_flags(0x0800_0000); // CREATE_NO_WINDOW: no black console window.
    }

    command.spawn()
}

fn is_healthy(port: u16) -> bool {
    let Ok(mut stream) = TcpStream::connect((IP_ADDRESS, port)) else {
        return false;
    };
    let _ = stream.set_read_timeout(Some(Duration::from_secs(1)));
    let request = "GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n";
    if stream.write_all(request.as_bytes()).is_err() {
        return false;
    }
    let mut response = String::new();
    let _ = stream.read_to_string(&mut response);
    response.starts_with("HTTP/1.1 200")
}

fn wait_until_healthy(port: u16, timeout: Duration) -> bool {
    let deadline = Instant::now() + timeout;
    while Instant::now() < deadline {
        if is_healthy(port) {
            return true;
        }
        sleep(Duration::from_millis(100));
    }
    false
}

pub fn start(app: &mut App) -> Result<(), Box<dyn std::error::Error>> {
    let port = free_port()?;
    let exe = server_exe(app)?;
    let child = spawn_server(&exe, port)
        .map_err(|error| format!("Could not start {}: {error}", exe.display()))?;
    app.manage(ServerState {
        port,
        child: Mutex::new(Some(child)),
    });

    if !wait_until_healthy(port, HEALTH_TIMEOUT) {
        stop(app.handle());
        return Err(format!("the local server did not answer /health on port {port}").into());
    }

    if let Some(window) = app.get_webview_window("main") {
        window.show()?;
    }
    Ok(())
}

pub fn stop(app: &AppHandle) {
    let Some(state) = app.try_state::<ServerState>() else {
        return;
    };

    if let Some(mut child) = state.child.lock().unwrap().take() {
        let _ = child.kill();
        let _ = child.wait();
    }
}

#[tauri::command]
pub fn get_api_base_url(state: State<'_, ServerState>) -> String {
    // The scheme is required: without `http://` the webview treats the value as a relative
    // path and requests hit the frontend's own server (which answers with index.html).
    format!("http://{IP_ADDRESS}:{}", state.port)
}
