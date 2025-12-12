from PySide6.QtCore import QObject, Signal, Slot, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from PySide6.QtWidgets import QFileDialog

from src.models.cache_model import CacheModel

from src.view.components.confirmation_dialog_view import ConfirmationDialog

import logging

logger = logging.getLogger(__name__)


class ModeController(QObject):
    mode_changed = Signal(str)
    panorama_show_changed = Signal(str)
    switch_panorama_changed = Signal(str)
    show_label_changed = Signal(str)
    reset_all_label_trigger = Signal(bool)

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
        for btn, icon_key in self.ui.button_info:
            btn.clicked.connect(lambda checked, m=icon_key: self.on_change_mode(m))
        self.ui.btn_hide_show_panorama.clicked.connect(
            lambda checked=False: self.on_change_panorama_show(not self.value_panorama_show)
        )
        self.ui.btn_switch_panorama.clicked.connect(
            lambda checked=False: self.on_change_switch_panorama(not self.value_switch_panorama)
        )
        self.ui.btn_view_label.clicked.connect(
            lambda checked=False: self.on_change_show_label(not self.value_show_label)
        )
        self.ui.btn_reset_label.clicked.connect(self.on_reset_all_label)

    def on_change_show_label(self, value):
        self.set_show_view_label(value)
        self.show_label_changed.emit(value)

    def on_change_switch_panorama(self, value):
        self.set_switch_panorama(value)
        self.switch_panorama_changed.emit(value)

    def on_change_panorama_show(self, value):
        self.set_panorama_show(value)
        self.panorama_show_changed.emit(value)

    def on_change_mode(self, mode):
        self.current_mode = mode
        self.set_mode_from_value(mode)
        self.mode_changed.emit(mode)

    def on_reset_all_label(self):
        result = self.reset_all_labels()
        self.reset_all_label_trigger.emit(result)

    def set_switch_panorama(self, value):
        if value:
            self.value_switch_panorama = True
        else:
            self.value_switch_panorama = False

    def reset_all_labels(self):
        confirm = ConfirmationDialog.ask_yes_no(self.ui, "Are you sure you want to reset all label?", "Confirm Reset")
        return confirm

    def set_show_view_label(self, check):
        if check:
            self.ui.btn_view_label.setText("   View Label Show")
            self.ui.btn_view_label.setIcon(get_icon("visible"))
            self.ui.btn_view_label.setToolTip("Switch Hide View Label")
            self.ui.btn_view_label.setIconSize(QSize(16, 16))
            self.ui.btn_view_label.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_SUCCESS_STYLE
            )
            self.value_show_label = True
        else:
            self.ui.btn_view_label.setText("   View Label Hide")
            self.ui.btn_view_label.setIcon(get_icon("invisible"))
            self.ui.btn_view_label.setIconSize(QSize(16, 16))
            self.ui.btn_view_label.setToolTip("Switch Show View Label")
            self.ui.btn_view_label.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DANGER_STYLE
            )
            self.value_show_label = False

    def set_panorama_show(self, check):
        if check:
            self.ui.btn_hide_show_panorama.setText("   Panorama Show")
            self.ui.btn_hide_show_panorama.setIcon(get_icon("visible"))
            self.ui.btn_hide_show_panorama.setToolTip("Switch Hide Panorama")
            self.ui.btn_hide_show_panorama.setIconSize(QSize(16, 16))
            self.ui.btn_hide_show_panorama.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_SUCCESS_STYLE
            )
            self.value_panorama_show = True
        else:
            self.ui.btn_hide_show_panorama.setText("   Panorama Hide")
            self.ui.btn_hide_show_panorama.setIcon(get_icon("invisible"))
            self.ui.btn_hide_show_panorama.setIconSize(QSize(16, 16))
            self.ui.btn_hide_show_panorama.setToolTip("Switch Show Panorama")
            self.ui.btn_hide_show_panorama.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DANGER_STYLE
            )
            self.value_panorama_show = False

    def set_mode_from_value(self, value: str):
        """Terima value mode, aktifkan button yg sama, lainnya off."""
        value = str(value)
        found = False
        for btn, icon_key in self.ui.button_info:
            mode_name = icon_key
            is_active = (mode_name == value)
            btn.setChecked(is_active)
            if is_active:
                found = True

        if found:
            self.current_mode = value
