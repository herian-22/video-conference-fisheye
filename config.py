import os
from PySide6.QtGui import QIcon

# Direktori utama ikon
ICON_DIR = os.path.abspath("assets/icons/")

# Dictionary untuk menyimpan semua ikon
ICONS = {
    # sidebar logo
    "logo": os.path.join(ICON_DIR, "logo.png"),
    "open": os.path.join(ICON_DIR, "plus.svg"),
    "camera": os.path.join(ICON_DIR, "camera.png"),
    "settings": os.path.join(ICON_DIR, "settings.png"),
    
    # bottom bar logo
    "discussion1": os.path.join(ICON_DIR, "discussion1.svg"),
    "discussion2": os.path.join(ICON_DIR, "discussion2.svg"),
    "global": os.path.join(ICON_DIR, "global.svg"),
    "patrol": os.path.join(ICON_DIR, "patrol.svg"),
    "presentation": os.path.join(ICON_DIR, "presentation.svg"),
    
}

def get_icon(name):
    """
    Mengembalikan QIcon berdasarkan nama ikon yang diminta.
    Jika nama tidak ditemukan, mengembalikan QIcon kosong.
    """
    path = ICONS.get(name)
    if path and os.path.exists(path):
        return QIcon(path)
    else:
        print(f"Warning: Icon '{name}' not found at path '{path}'")
        return QIcon()  # Return empty QIcon if not found
