from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class LeftMenuBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(10)

        # Buat tombol dengan loop (opsional, untuk kode lebih rapi)
        buttons = [
            ("camera", "btn_camera"),
            ("modes", "btn_modes"),
            ("camera_orientation", "btn_camera_orientation"),
            ("recorded", "btn_recorded"),
            ("cache", "btn_cache"),
            ("documentation", "btn_documentation"),
            ("info", "btn_about"),
        ]

        for icon_name, attr_name in buttons[:-2]:  # Tombol atas
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name))
            btn.setIconSize(QSize(20, 20))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.BUTTON_ICON_STYLE)
            layout.addWidget(btn)
            setattr(self, attr_name, btn)

        layout.addStretch()

        for icon_name, attr_name in buttons[-2:]:  # Tombol bawah
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name))
            btn.setIconSize(QSize(20, 20))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.BUTTON_ICON_STYLE)
            layout.addWidget(btn)
            setattr(self, attr_name, btn)

        self.setFixedWidth(50)
       