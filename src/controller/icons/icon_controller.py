import os
from typing import Union
from typing import Literal
from PySide6.QtGui import QIcon
from src.models.icons.icon_models import get_icon_path


SelectType = Literal["icon", "path"]


def get_icon(name: str, select: SelectType = "icon") -> Union[QIcon, str, None]:
    """
    Controller: mengelola cara ambil icon untuk UI.

    - select="icon" → return QIcon (default)
    - select="path" → return string path
    - kalau tidak ketemu:
        - select="icon" → QIcon() kosong
        - select="path" → None
    """
    path = get_icon_path(name)

    if path is None or not os.path.exists(path):
        print(f"Warning: Icon '{name}' not found (path: {path})")
        if select == "icon":
            return QIcon()
        return None

    if select == "icon":
        return QIcon(path)

    # select == "path"
    return path
