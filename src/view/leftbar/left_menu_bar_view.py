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
            ("camera", "btn_camera", "Camera Settings"),
            ("modes", "btn_modes", "Modes"),
            ("camera_orientation", "btn_camera_orientation", "Camera Orientation"),
            ("recorded", "btn_recorded", "Recorded Videos"),
            ("cache", "btn_cache", "Cache"),
            ("documentation", "btn_documentation", "Documentation"),
            ("info", "btn_about", "About"),
        ]

        for icon_name, attr_name, tooltip in buttons[:-2]:  # Tombol atas
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.BUTTON_ICON_STYLE + StyleManager.TOOLTIP_STYLE)
            btn.setMinimumSize(QSize(40, 40))
            btn.setIconSize(QSize(24, 24))
            btn.setToolTip(tooltip) 
            layout.addWidget(btn)
            setattr(self, attr_name, btn)

        layout.addStretch()

        for icon_name, attr_name, tooltip in buttons[-2:]:  # Tombol bawah
            btn = QPushButton()
            btn.setIcon(get_icon(icon_name))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.BUTTON_ICON_STYLE + StyleManager.TOOLTIP_STYLE)
            btn.setMinimumSize(QSize(40, 40))
            btn.setIconSize(QSize(24, 24))
            btn.setToolTip(tooltip) 
            layout.addWidget(btn)
            setattr(self, attr_name, btn)

        self.setFixedWidth(50)
       