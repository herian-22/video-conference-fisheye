import os
from PySide6.QtGui import QIcon

ICON_DIR = os.path.abspath("assets/icons/")

ICONS = {
    # sidebar icon
    "logo": os.path.join(ICON_DIR, "logo.png"),
    "open": os.path.join(ICON_DIR, "plus.svg"),
    "camera": os.path.join(ICON_DIR, "camera.png"),
    "settings": os.path.join(ICON_DIR, "settings.png"),
    
    # bottom bar icon
    "discussion1": os.path.join(ICON_DIR, "discussion1.svg"),
    "discussion2": os.path.join(ICON_DIR, "discussion2.svg"),
    "global": os.path.join(ICON_DIR, "global.svg"),
    "patrol": os.path.join(ICON_DIR, "patrol.svg"),
    "presentation": os.path.join(ICON_DIR, "presentation.svg"),
    "visible": os.path.join(ICON_DIR, "visible.png"),
    "invisible": os.path.join(ICON_DIR, "invisible.png"),
    "original": os.path.join(ICON_DIR, "original.png"),
    
}

def get_icon(name):
    """
    Returns a QIcon based on the requested icon name.
    If the name is not found, returns an empty QIcon.
    """
    path = ICONS.get(name)
    if path and os.path.exists(path):
        return QIcon(path)
    else:
        print(f"Warning: Icon '{name}' not found at path '{path}'")
        return QIcon()  # Return empty QIcon if not found
