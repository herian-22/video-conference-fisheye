from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QFileDialog

from src.models.components.camera_model import CameraModel

from src.view.components.confirmation_dialog_view import ConfirmationDialog

import logging

logger = logging.getLogger(__name__)


class ModeController(QObject):
    mode_changed = Signal(str)

    def __init__(self, view, /, parent=None):
        super().__init__(parent)
        self.ui = view
        self.current_mode = None
        self._connect_signals()

    # def trigger_to_run(self):
        # self.ui.setup_ui()

    def _connect_signals(self):
        for btn, icon_key in self.ui.button_info:
            btn.clicked.connect(lambda checked, m=icon_key: self.on_change_mode(m))

    def on_change_mode(self, mode):
        self.current_mode = mode
        self.set_mode_from_value(mode)
        self.mode_changed.emit(mode)

    def set_mode_from_value(self, value: str):
        """Terima value mode, aktifkan button yg sama, lainnya off."""
        value = str(value)
        print(f"Mode '{value}' set")
        found = False
        for btn, icon_key in self.ui.button_info:
            mode_name = icon_key
            is_active = (mode_name == value)
            btn.setChecked(is_active)
            if is_active:
                found = True

        if found:
            self.current_mode = value
        else:
            # opsional: fallback kalau value tidak cocok dengan mode manapun
            print(f"Mode '{value}' tidak dikenal")


