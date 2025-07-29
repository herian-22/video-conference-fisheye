#!/bin/bash

APP_NAME="FisheyeVideoConferenceSystem"
DESKTOP_FILE="$HOME/.local/share/applications/$APP_NAME.desktop"
APP_PATH="/FisheyeVideoConferenceSystem/FisheyeVideoConferenceSystem"
ICON_PATH="/FisheyeVideoConferenceSystem/_internal/assets/icons/moil.svg"

# Remove .desktop entry
if [ -f "$DESKTOP_FILE" ]; then
    rm "$DESKTOP_FILE"
    echo "Removed desktop entry: $DESKTOP_FILE"
else
    echo "Desktop entry not found: $DESKTOP_FILE"
fi

# Optional: remove binary
if [ -f "$APP_PATH" ]; then
    read -p "Do you want to delete the application binary as well? [y/N]: " CONFIRM
    if [[ "$CONFIRM" =~ ^[Yy]$ ]]; then
        rm "$APP_PATH"
        echo "Deleted app binary: $APP_PATH"
    fi
fi

# Optional: remove icon
if [ -f "$ICON_PATH" ]; then
    read -p "Do you want to delete the icon as well? [y/N]: " CONFIRM_ICON
    if [[ "$CONFIRM_ICON" =~ ^[Yy]$ ]]; then
        rm "$ICON_PATH"
        echo "Deleted icon: $ICON_PATH"
    fi
fi
