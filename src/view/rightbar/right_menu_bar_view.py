from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class RightMenuBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # Daftar tombol: (nama ikon, nama atribut)
        button_configs = [
            ("view_list", "btn_view"),
            ("configuration", "btn_anypoint"),
            ("panorama_config", "btn_panorama_config"),
            ("transformation", "btn_transformation"),
            ("original_config", "btn_original_config"),
        ]

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(10)

        # Buat tombol secara dinamis
        for icon_name, attr_name in button_configs:
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name))
            btn.setIconSize(QSize(20, 20))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.BUTTON_ICON_STYLE)
            layout.addWidget(btn)
            setattr(self, attr_name, btn)  # Simpan sebagai self.btn_xxx

        layout.addStretch()
        self.setFixedWidth(50)