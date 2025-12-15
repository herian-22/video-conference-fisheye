from PySide6.QtCore import QObject, Signal, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager

from src.view.components.confirmation_dialog_view import ConfirmationDialog

import logging

logger = logging.getLogger(__name__)


class CacheMenuController(QObject):
    reset_cache_trigger = Signal(bool)
    export_cache_trigger = Signal(bool)
    import_cache_trigger = Signal(bool)

    def __init__(self, view, /, parent=None):
        super().__init__(parent)
        self.ui = view
        self.current_mode = None
        self.value_panorama_show = None
        self.value_switch_panorama = None
        self.value_show_label = None
        self._connect_signals()

    # def trigger_to_run(self):
    # self.ui.setup_ui()

    def _connect_signals(self):
        self.ui.btn_reset.clicked.connect(self.on_reset_cache)
        self.ui.btn_export.clicked.connect(self.on_export_cache)
        self.ui.btn_import.clicked.connect(self.on_import_cache)

    def on_reset_cache(self):
        result = self.reset_cache()
        self.reset_cache_trigger.emit(result)

    def reset_cache(self):
        confirm = ConfirmationDialog.ask_yes_no(self.ui, "Are you sure you want to reset cache?", "Confirm Reset")
        return confirm

    def on_export_cache(self):
        self.export_cache_trigger.emit(True)

    def on_import_cache(self):
        self.import_cache_trigger.emit(True)


