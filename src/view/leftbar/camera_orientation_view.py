from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


class CameraOrientationPanel(QWidget):
    """
    Panel untuk Camera Orientation.
    Expose:
        self.btn_cam_upside
        self.btn_cam_front
        self.btn_cam_down
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("cameraPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 20)
        layout.setSpacing(8)

        # Title
        title = QLabel("Camera Orientation")
        title.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)

        # Buttons (Ikon + Label)
        self.btn_cam_upside = QPushButton("   Upside")
        self.btn_cam_upside.setToolTip(TooltipManager.ORIENT_UP)
        self.btn_cam_front = QPushButton("   Front")
        self.btn_cam_front.setToolTip(TooltipManager.ORIENT_FRONT)
        self.btn_cam_down = QPushButton("   Downside")
        self.btn_cam_down.setToolTip(TooltipManager.ORIENT_DOWN)

        # Set icons + styles
        self.button_info = [
            (self.btn_cam_upside, "UP"),
            (self.btn_cam_front, "FRONT"),
            (self.btn_cam_down, "DOWN"),
        ]

        for btn, icon_key in self.button_info:
            btn.setIcon(get_icon(icon_key))
            btn.setIconSize(QSize(16, 16))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.CAMERA_OPTION_BUTTON_STYLE)

        # Default: active = upside
        self.btn_cam_upside.setChecked(True)

        # Layout order
        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(self.btn_cam_upside)
        layout.addWidget(self.btn_cam_front)
        layout.addWidget(self.btn_cam_down)
        layout.addStretch()

        # width sesuai desain lama
        self.setFixedWidth(235)