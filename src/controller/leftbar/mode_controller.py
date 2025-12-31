from PySide6.QtCore import QObject, Signal, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.confirmation_dialog_view import ConfirmationDialog
from src.view.components.tooltip_manager import TooltipManager
import logging

logger = logging.getLogger(__name__)


class ModeController(QObject):
    mode_changed = Signal(str)
    panorama_show_changed = Signal(str)
    switch_panorama_changed = Signal(str)
    show_label_changed = Signal(str)
    reset_all_label_trigger = Signal(bool)
    vertical_threshold_change = Signal(float)
    horizontal_threshold_change = Signal(float)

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
        self.ui.vertical_threshold_value.valueChanged.connect(self.on_change_vertical_thrashold)
        self.ui.horizontal_threshold_value.valueChanged.connect(self.on_change_horizontal_thrashold)

    def on_change_show_label(self, value):
        self.set_show_view_label(value)
        self.show_label_changed.emit(str(value))

    def on_change_switch_panorama(self, value):
        self.switch_panorama_changed.emit(str(value))

    def on_change_panorama_show(self, value):
        self.set_panorama_show(value)
        self.panorama_show_changed.emit(str(value))

    def on_change_mode(self, mode):
        # Set mode baru
        self.current_mode = mode
        self.set_mode_from_value(mode)
        self.mode_changed.emit(mode)
        

    def on_reset_all_label(self):
        result = self.reset_all_labels()
        self.reset_all_label_trigger.emit(result)

    def on_change_vertical_thrashold(self, value):
        self.set_default_value_vertical_threshold(value)
        self.vertical_threshold_change.emit(value)
    
    def on_change_horizontal_thrashold(self, value):
        self.set_default_value_horizontal_threshold(value)
        self.horizontal_threshold_change.emit(value)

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
            self.ui.btn_view_label.setToolTip(TooltipManager.LABEL_SHOW)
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
            self.ui.btn_view_label.setToolTip(TooltipManager.LABEL_SHOW)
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
            self.ui.btn_switch_panorama.show()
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
            self.ui.btn_switch_panorama.hide()
        self._show_config_group_for_mode(self.current_mode)

    def set_mode_from_value(self, value: str):
        """Terima value mode, aktifkan button yg sama, lainnya off."""
        value = str(value)
        found = False
        if value == "discussion_mode":
            self.ui.title_panorama.show()
            self.ui.btn_hide_show_panorama.show()
            self.ui.btn_switch_panorama.show()
        else:
            self.ui.btn_hide_show_panorama.hide()
            self.ui.btn_switch_panorama.hide()
            self.ui.title_panorama.hide()

        if value == "original_mode":
            self.ui.title_label_configuration.hide()
            self.ui.btn_view_label.hide()
            self.ui.btn_reset_label.hide()
        else:
            self.ui.title_label_configuration.show()
            self.ui.btn_view_label.show()
            self.ui.btn_reset_label.show()

            
        for btn, icon_key in self.ui.button_info:
            mode_name = icon_key
            is_active = (mode_name == value)
            btn.setChecked(is_active)
            if is_active:
                found = True

        if found:
            self.current_mode = value
            
        self._show_config_group_for_mode(value)

    def _hide_all_config_groups(self):
        """Sembunyikan semua configuration groups"""
        if hasattr(self.ui, 'title_vertical_threshold'):
            self.ui.title_vertical_threshold.hide()
        if hasattr(self.ui, 'vertical_threshold_group'):
            self.ui.vertical_threshold_group.hide()
        if hasattr(self.ui, 'title_horizontal_threshold'):
            self.ui.title_horizontal_threshold.hide()
        if hasattr(self.ui, 'horizontal_threshold_group'):
            self.ui.horizontal_threshold_group.hide()

    def _show_config_group_for_mode(self, mode: str):
        """Tampilkan configuration group sesuai dengan mode yang dipilih"""
        self._hide_all_config_groups()
        if mode == "discussion_mode" and self.value_panorama_show:
            if hasattr(self.ui, 'title_vertical_threshold'):
                self.ui.title_vertical_threshold.show()
            if hasattr(self.ui, 'vertical_threshold_group'):
                self.ui.vertical_threshold_group.show()
        
        elif mode == "patrol_mode":
            if hasattr(self.ui, 'title_horizontal_threshold'):
                self.ui.title_horizontal_threshold.show()
            if hasattr(self.ui, 'horizontal_threshold_group'):
                self.ui.horizontal_threshold_group.show()

    def _update_panorama_ui(self):
        """Update UI panorama berdasarkan nilai default"""
        self.set_panorama_show(self.value_panorama_show)

    def _update_label_ui(self):
        """Update UI label berdasarkan nilai default"""
        self.set_show_view_label(self.value_show_label)

    def set_default_value_vertical_threshold(self, value):
        self.ui.vertical_threshold_value.setValue(value)
    
    def set_default_value_horizontal_threshold(self, value):
        self.ui.horizontal_threshold_value.setValue(value)