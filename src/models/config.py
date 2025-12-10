import os
import sys
from pathlib import Path
from typing import Union


@staticmethod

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



def resource_path(relative_path):
    """Get absolute path ke resource, bisa jalan di dev dan PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath("./")
    return os.path.join(base_path, relative_path)