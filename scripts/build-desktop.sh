#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="$ROOT_DIR/apps/studytron_3000"

for tool in uv npm cargo; do
  if ! command -v "$tool" >/dev/null; then
    echo "'$tool' not found. Install it before building the desktop app." >&2
    exit 1
  fi
done

echo "[1/3] Building the local-server executable..."
cd "$APP_DIR/local-server"
uv run --locked pyinstaller --clean --noconfirm local-server.spec

echo "[2/3] Installing the Node dependencies..."
npm --prefix "$APP_DIR/client" ci
npm --prefix "$APP_DIR/desktop" ci

echo "[3/3] Building the client and the installer..."
cd "$APP_DIR/desktop"

# `tauri build` runs `beforeBuildCommand`, which builds the client first.
# Extra arguments go to the Tauri CLI, e.g. `--bundles nsis`.
npm run tauri build -- "$@"

echo "Done. Installers are under $APP_DIR/desktop/src-tauri/target"
