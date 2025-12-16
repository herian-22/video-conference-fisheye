from PySide6.QtCore import QObject, Signal, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.confirmation_dialog_view import ConfirmationDialog
import logging

logger = logging.getLogger(__name__)


class ModeController(QObject):
    mode_changed = Signal(str)
    panorama_show_changed = Signal(str)
    switch_panorama_changed = Signal(str)
    show_label_changed = Signal(str)
    reset_all_label_trigger = Signal(bool)

    def __init__(self, view, parent=None):
        super().__init__(parent)
        self.ui = view
        self.current_mode = None
        self.value_panorama_show = True  # Default show panorama
        self.value_switch_panorama = False  # Default switch panorama off
        self.value_show_label = True  # Default show label
        self._connect_signals()
        
        # Inisialisasi UI state berdasarkan nilai default
        self._update_panorama_ui()
        self._update_label_ui()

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
        self.show_label_changed.emit(str(value))

    def on_change_switch_panorama(self, value):
        self.set_switch_panorama(value)
        self.switch_panorama_changed.emit(str(value))

    def on_change_panorama_show(self, value):
        self.set_panorama_show(value)
        self.panorama_show_changed.emit(str(value))

    def on_change_mode(self, mode):
        # Update UI untuk mode sebelumnya
        self._hide_all_config_groups()
        
        # Set mode baru
        self.current_mode = mode
        self.set_mode_from_value(mode)
        self.mode_changed.emit(mode)
        
        # Tampilkan group sesuai mode
        self._show_config_group_for_mode(mode)

    def on_reset_all_label(self):
        result = self.reset_all_labels()
        self.reset_all_label_trigger.emit(result)

    def set_switch_panorama(self, value):
        if value:
            self.value_switch_panorama = True
            self.ui.btn_switch_panorama.setText("   Switch Panorama (On)")
            self.ui.btn_switch_panorama.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE
                + StyleManager.BUTTON_VARIANT_SUCCESS_STYLE
            )
        else:
            self.value_switch_panorama = False
            self.ui.btn_switch_panorama.setText("   Switch Panorama (Off)")
            self.ui.btn_switch_panorama.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE
                + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )

    def reset_all_labels(self):
        confirm = ConfirmationDialog.ask_yes_no(
            self.ui, "Are you sure you want to reset all label?", "Confirm Reset"
        )
        return confirm

    def set_show_view_label(self, check):
        if check:
            self.value_show_label = True
            self.ui.btn_view_label.setText("   View Label Show")
            self.ui.btn_view_label.setIcon(get_icon("visible"))
            self.ui.btn_view_label.setToolTip("Switch Hide View Label")
            self.ui.btn_view_label.setIconSize(QSize(16, 16))
            self.ui.btn_view_label.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_SUCCESS_STYLE
            )
        else:
            self.value_show_label = False
            self.ui.btn_view_label.setText("   View Label Hide")
            self.ui.btn_view_label.setIcon(get_icon("invisible"))
            self.ui.btn_view_label.setIconSize(QSize(16, 16))
            self.ui.btn_view_label.setToolTip("Switch Show View Label")
            self.ui.btn_view_label.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DANGER_STYLE
            )

    def set_panorama_show(self, check):
        if check:
            self.value_panorama_show = True
            self.ui.btn_hide_show_panorama.setText("   Panorama Show")
            self.ui.btn_hide_show_panorama.setIcon(get_icon("visible"))
            self.ui.btn_hide_show_panorama.setToolTip("Switch Hide Panorama")
            self.ui.btn_hide_show_panorama.setIconSize(QSize(16, 16))
            self.ui.btn_hide_show_panorama.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_SUCCESS_STYLE
            )
        else:
            self.value_panorama_show = False
            self.ui.btn_hide_show_panorama.setText("   Panorama Hide")
            self.ui.btn_hide_show_panorama.setIcon(get_icon("invisible"))
            self.ui.btn_hide_show_panorama.setIconSize(QSize(16, 16))
            self.ui.btn_hide_show_panorama.setToolTip("Switch Show Panorama")
            self.ui.btn_hide_show_panorama.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DANGER_STYLE
            )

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

    def _hide_all_config_groups(self):
        """Sembunyikan semua configuration groups"""
        if hasattr(self.ui, 'title_label_panorama'):
            self.ui.title_label_panorama.hide()
        if hasattr(self.ui, 'panorama_group'):
            self.ui.panorama_group.hide()
        if hasattr(self.ui, 'title_label_main_view'):
            self.ui.title_label_main_view.hide()
        if hasattr(self.ui, 'main_view_group'):
            self.ui.main_view_group.hide()

    def _show_config_group_for_mode(self, mode: str):
        """Tampilkan configuration group sesuai dengan mode yang dipilih"""
        if mode == "discussion_mode":
            if hasattr(self.ui, 'title_label_panorama'):
                self.ui.title_label_panorama.show()
            if hasattr(self.ui, 'panorama_group'):
                self.ui.panorama_group.show()
        
        elif mode == "patrol_mode":
            if hasattr(self.ui, 'title_label_main_view'):
                self.ui.title_label_main_view.show()
            if hasattr(self.ui, 'main_view_group'):
                self.ui.main_view_group.show()

    def _update_panorama_ui(self):
        """Update UI panorama berdasarkan nilai default"""
        self.set_panorama_show(self.value_panorama_show)

    def _update_label_ui(self):
        """Update UI label berdasarkan nilai default"""
        self.set_show_view_label(self.value_show_label)
        self.set_switch_panorama(self.value_switch_panorama)