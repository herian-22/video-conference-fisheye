import os
import sys
from pathlib import Path
from typing import Union

from PySide6.QtGui import QIcon

@staticmethod
def check_root(self):
    """Memeriksa apakah aplikasi dijalankan dengan akses root"""
    if os.geteuid() != 0:
        # Membuka dialog untuk memasukkan password root
        self.controller.model.load_camera_parameters_cache_from_json()
        password_linux = self.controller.model.password_linux
        dialog = RootPasswordDialog(self)
        if password_linux is not None:
            cek_password = dialog.validate_password(password_linux)
            if cek_password:

                dialog.setup_v4l2loopback(password_linux)
            else:
                dialog.exec()
        else:
            dialog.exec()

        if dialog.password_validated:
            return True
        else:
            self.show_root_access_error()
            return False
    else:
        logger.info("Scripts running under root.")
        return True

def resource_path(rel: Union[str, Path]) -> str:
    """
    Resolve path absolut untuk resource di PyInstaller & dev.
    Mencoba beberapa kandidat lokasi lalu memilih yang benar-benar ada.
    """
    rel = Path(rel)

    # 1) PyInstaller (onefile/onedir)
    if hasattr(sys, "_MEIPASS"):
        p = Path(sys._MEIPASS) / rel
        if p.exists():
            return str(p.resolve())

    # 2) Mode development: coba di sekitar file ini
    here = Path(__file__).resolve().parent

    candidates = [
        here,                    # .../src (jika file di dalam src)
        here.parent,             # .../ (root proyek, jika file di src)
        here.parent.parent,      # …/ (jika struktur lebih dalam)
        here / "src",            # .../src (jika file di root)
        here.parent / "src",     # .../src (jika file di subfolder)
    ]

    for base in candidates:
        p = (base / rel).resolve()
        if p.exists():
            return str(p)

    # Fallback terakhir: kembalikan gabungan pertama (meski belum ada)
    # supaya caller bisa melihat path yang dicoba saat debug.
    return str((candidates[0] / rel).resolve())

ICON_DIR = resource_path("assets/icons")

ICONS = {
    # sidebar icon
    "logo": os.path.join(ICON_DIR, "moil_logo.png"),
    "open": os.path.join(ICON_DIR, "plus.svg"),
    "camera": os.path.join(ICON_DIR, "camera.png"),
    "settings": os.path.join(ICON_DIR, "settings.png"),
    "moil": os.path.join(ICON_DIR, "moil.svg"),
    "panorama": os.path.join(ICON_DIR, "panorama.svg"),
    "resolution": os.path.join(ICON_DIR, "resolution.svg"),
    "fisheyecam": os.path.join(ICON_DIR, "fisheyecam.svg"),
    "identify": os.path.join(ICON_DIR, "identify.svg"),
    "information.svg": os.path.join(ICON_DIR, "information.svg"),
    "info": os.path.join(ICON_DIR, "info.svg"),
    "image": os.path.join(ICON_DIR, "image.svg"),
    "hide_image": os.path.join(ICON_DIR, "hide_image.svg"),
    "identify_view": os.path.join(ICON_DIR, "identify_view.svg"),
    "settings_panorama": os.path.join(ICON_DIR, "settings_panorama.svg"),
    "reset_all": os.path.join(ICON_DIR, "reset_all.svg"),
    "export": os.path.join(ICON_DIR, "export.svg"),
    "import": os.path.join(ICON_DIR, "import.svg"),
    "recorded": os.path.join(ICON_DIR, "recorded.svg"),
    "expand": os.path.join(ICON_DIR, "expand.svg"),
    "swap": os.path.join(ICON_DIR, "swap.svg"),

    # bottom bar icon
    "discussion1": os.path.join(ICON_DIR, "discussion1.svg"),
    "discussion2": os.path.join(ICON_DIR, "discussion2.svg"),
    "global": os.path.join(ICON_DIR, "global.svg"),
    "patrol": os.path.join(ICON_DIR, "patrol.svg"),
    "presentation": os.path.join(ICON_DIR, "presentation.svg"),
    "visible": os.path.join(ICON_DIR, "visible.svg"),
    "invisible": os.path.join(ICON_DIR, "invisible.svg"),
    "original": os.path.join(ICON_DIR, "original.svg"),
    "start": os.path.join(ICON_DIR, "play.svg"),
    "stop": os.path.join(ICON_DIR, "stop.svg"),
    "pause": os.path.join(ICON_DIR, "pause.svg"),
    "refresh": os.path.join(ICON_DIR, "refresh.svg"),
    "configuration": os.path.join(ICON_DIR, "configuration.svg"),
    "transformation": os.path.join(ICON_DIR, "transformation.svg"),
    "ai": os.path.join(ICON_DIR, "ai.svg"),
    "record": os.path.join(ICON_DIR, "record.svg"),
    "original_window": os.path.join(ICON_DIR, "original_window.svg"),
    "pause_png": os.path.join(ICON_DIR, "pause.png"),

    # playback icon
    "reverse": os.path.join(ICON_DIR, "rewind.svg"),
    "forward": os.path.join(ICON_DIR, "forward.svg"),
    "reset_video": os.path.join(ICON_DIR, "reset_video.svg"),
    "fullscreen": os.path.join(ICON_DIR, "maximize.svg"),

    # navigation icon
    "up": os.path.join(ICON_DIR, "arrow_up.svg"),
    "down": os.path.join(ICON_DIR, "arrow_down.svg"),
    "right": os.path.join(ICON_DIR, "arrow_right.svg"),
    "left": os.path.join(ICON_DIR, "arrow_left.svg"),
    "center": os.path.join(ICON_DIR, "center.svg"),
    "center_dark": os.path.join(ICON_DIR, "center_dark.svg"),

    # dark icon
    "up_dark": os.path.join(ICON_DIR, "arrow_drop_up.svg"),
    "down_dark": os.path.join(ICON_DIR, "arrow_drop_down.svg"),
    "right_dark": os.path.join(ICON_DIR, "arrow_right_dark.svg"),
    "left_dark": os.path.join(ICON_DIR, "arrow_left_dark.svg"),
    "configuration_dark": os.path.join(ICON_DIR, "configuration_dark.svg"),
    "play_dark": os.path.join(ICON_DIR, "play_dark.svg"),
    "pause_dark": os.path.join(ICON_DIR, "pause_dark.svg"),

    
    # lock icons
    "lock_open": os.path.join(ICON_DIR,"lock_open.svg"), 
    "lock_close": os.path.join(ICON_DIR,"lock_close.svg"),
    "lock_open_dark": os.path.join(ICON_DIR,"lock_open_dark.svg"), 
    "lock_close_dark": os.path.join(ICON_DIR,"lock_close_dark.svg"),

    # flip icon
    "flip_v": os.path.join(ICON_DIR, "flip_vertical.svg"),
    "flip_h": os.path.join(ICON_DIR, "flip_horizontal.svg"),

    # icon
    "download": os.path.join(ICON_DIR, "download.svg"),
    "transform": os.path.join(ICON_DIR, "transform.svg"),
    "label": os.path.join(ICON_DIR, "label.svg"),

    # dialog icon
    "delete": os.path.join(ICON_DIR, "delete.svg"),
    "pin": os.path.join(ICON_DIR, "pin.svg"),

    #rotate
    "rotate_left": os.path.join(ICON_DIR, "rotate_left.svg"),
    "rotate_right": os.path.join(ICON_DIR, "rotate_right.svg"),
    "rotate_anypoint": os.path.join(ICON_DIR, "rotate_anypoint.svg"),
    "rotate_ori": os.path.join(ICON_DIR, "rotate_ori.svg"),

    # Zoom
    "zoom_in": os.path.join(ICON_DIR, "zoom_in.svg"),
    "zoom_out": os.path.join(ICON_DIR, "zoom_out.svg"),
}

def get_icon(name, select="icon"):
    """
    Returns a QIcon based on the requested icon name.
    If the name is not found, returns an empty QIcon.
    """
    path = ICONS.get(name)
    if path and os.path.exists(path):
        if select == "icon":
            return QIcon(path)
        else:
            return path
    else:
        print(f"Warning: Icon '{name}' not found at path '{path}'")
        return QIcon()  # Return empty QIcon if not found

def resource_path(relative_path):
    """Get absolute path ke resource, bisa jalan di dev dan PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath("./")
    return os.path.join(base_path, relative_path)