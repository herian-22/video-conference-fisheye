# src/models/settings_model.py
from PySide6.QtCore import QSettings

class PerspectiveTransformModel:
    """Model untuk persist state UI (MVC-friendly)."""
    def __init__(self):
        self._settings = QSettings()

    def get_value(self, key: str, default=None):
        return self._settings.value(key, default)

    def set_value(self, key: str, value):
        self._settings.setValue(key, value)
        self._settings.sync()
