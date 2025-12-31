from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


class RightMenuBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # Daftar tombol: (nama ikon, nama atribut)
        button_configs = [
            ("view_list", "btn_view", TooltipManager.VIEW_LIST),
            ("anypoint_setting", "btn_anypoint", TooltipManager.ANYPOINT_MODE),
            ("panorama_config", "btn_panorama_config", TooltipManager.PANO_SET),
            ("transformation", "btn_transformation", TooltipManager.PT_ACTION),
            ("original_fe", "btn_original_config", TooltipManager.ORIGINAL_MENU),
        ]

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(10)

        # Buat tombol secara dinamis
        for icon_name, attr_name, tooltip in button_configs:
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.BUTTON_ICON_STYLE)
            btn.setMinimumSize(QSize(40, 40))
            btn.setIconSize(QSize(24, 24))
            btn.setToolTip(tooltip)
            layout.addWidget(btn)
            setattr(self, attr_name, btn)  # Simpan sebagai self.btn_xxx

        layout.addStretch()
        self.setFixedWidth(50)