from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager



class LeftMenuBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(10)

        # Buat tombol dengan loop (opsional, untuk kode lebih rapi)
        buttons = [
            ("camera", "btn_camera", TooltipManager.CAM_SETTINGS),
            ("modes", "btn_modes", TooltipManager.MODES_MENU),
            ("camera_orientation", "btn_camera_orientation", TooltipManager.CAM_ORIENTATION),
            ("recorded", "btn_recorded", TooltipManager.REC_MENU),
            ("cache", "btn_cache", TooltipManager.CACHE_MENU),
            ("documentation", "btn_documentation", TooltipManager.DOCUMENT),
            ("info", "btn_about", TooltipManager.ABOUT),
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
       