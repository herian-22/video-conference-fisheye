# view/leftbar/camera_orientation_view.py

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton

from src.view.components.style_view import CAMERA_PANEL_TITLE_STYLE, CAMERA_OPTION_BUTTON_STYLE


class CameraOrientationPanel(QWidget):
    """
    Panel yang berisi menu Camera Orientation.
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
        layout.setSpacing(6)

        title = QLabel("Camera Orientation")
        title.setStyleSheet(CAMERA_PANEL_TITLE_STYLE)

        # Tombol opsi (checkable agar hanya 1 aktif)
        self.btn_cam_upside = QPushButton("  ⤊  Camera Upside")
        self.btn_cam_front = QPushButton("  ●  Camera Front")
        self.btn_cam_down = QPushButton("  ⤋  Camera Downside")

        for b in (self.btn_cam_upside, self.btn_cam_front, self.btn_cam_down):
            b.setCheckable(True)
            b.setStyleSheet(CAMERA_OPTION_BUTTON_STYLE)

        # default: Camera Upside aktif
        self.btn_cam_upside.setChecked(True)

        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(self.btn_cam_upside)
        layout.addWidget(self.btn_cam_front)
        layout.addWidget(self.btn_cam_down)
        layout.addStretch()

        # Lebar panel kurang lebih seperti di screenshot
        self.setFixedWidth(235)