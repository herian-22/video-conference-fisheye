#!/bin/bash

set -e  # Exit if any command fails

APP_NAME="FisheyeVideoConferenceSystem"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$SCRIPT_DIR"
APP_PATH="$BASE_DIR/$APP_NAME"
ICON_PATH="$BASE_DIR/_internal/assets/icons/moil.svg"
DESKTOP_FILE="$HOME/.local/share/applications/$APP_NAME.desktop"

echo "[*] Checking for existing desktop entry..."

if [ -f "$DESKTOP_FILE" ]; then
    echo "[*] Removing old desktop entry..."
    rm -f "$DESKTOP_FILE"
fi

echo "[*] Creating new desktop entry..."

cat <<EOF > "$DESKTOP_FILE"
[Desktop Entry]
Name=$APP_NAME
Exec=$APP_PATH
Icon=$ICON_PATH
Type=Application
Terminal=false
Categories=Utility;Video;Network;
EOF

chmod +x "$DESKTOP_FILE"

echo "✅ Desktop entry created at $DESKTOP_FILE"
