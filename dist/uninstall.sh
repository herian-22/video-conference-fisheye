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