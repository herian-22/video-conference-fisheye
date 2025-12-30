from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QLineEdit
)
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


class CameraViewPanel(QWidget):
    """
    Panel untuk Camera Orientation.
    Expose:
        self.btn_start
        self.btn_pause
        self.btn_stop
        self.btn_presentation_mode
        self.btn_patrol_mode
        self.combo_box
        self.combo_device
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.camera_url_widgets = []
        self.media_widgets = []
        self.camera_widgets = []
        self.setObjectName("cameraView")
        self.setFixedWidth(235)
        # Layout utama: QVBoxLayout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(16, 20, 16, 20)
        self.main_layout.setSpacing(8)

    def setup_ui(self):
        # === Judul Section ===
        title = QLabel("Camera")
        title.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        self.main_layout.addWidget(title)
        self.main_layout.addSpacing(4)

        self.btn_pause = QPushButton("   Pause Camera")
        self.btn_stop = QPushButton("   Stop Camera")

        self.btn_pause.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_DEFAULT_STYLE 
        )
        self.btn_pause.setIcon(get_icon("pause"))
        self.btn_pause.setToolTip(TooltipManager.CAM_PAUSE)
        self.btn_pause.setIconSize(QSize(16, 16))
        self.main_layout.addWidget(self.btn_pause)
        self.btn_stop.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_DANGER_STYLE 
        )
        self.btn_stop.setIcon(get_icon("stop"))
        self.btn_stop.setToolTip(TooltipManager.CAM_STOP)
        self.btn_stop.setIconSize(QSize(16, 16))
        self.main_layout.addWidget(self.btn_stop)

        # === ComboBox Resolution ===
        label_resolution = QLabel("Resolution")
        label_resolution.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        self.main_layout.addWidget(label_resolution)
        self.main_layout.addSpacing(2)
        self.combo_box_resolution = QComboBox()
        self.combo_box_resolution.setToolTip(TooltipManager.CAM_RESOLUTION)
        self.combo_box_resolution.addItems(["Low", "Medium", "High"])
        self.combo_box_resolution.setStyleSheet(StyleManager.generate_combo_purple_style())
        self.main_layout.addWidget(self.combo_box_resolution)
        # label_tracking = QLabel("AI Tracking")
        # label_tracking.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        # self.btn_tracking = QPushButton("   AI Tracking")
        # self.btn_tracking.setIcon(get_icon("reset"))
        # self.btn_tracking.setIconSize(QSize(16, 16))
        # self.btn_tracking.setStyleSheet(
        #     StyleManager.CAMERA_OPTION_BUTTON_STYLE +
        #     StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        # )
        # self.btn_tracking.setToolTip(TooltipManager.CAM_AI_TRACKING)
        # self.main_layout.addWidget(label_tracking)
        # self.main_layout.addSpacing(2)
        # self.main_layout.addWidget(self.btn_tracking)
        self.main_layout.addSpacing(8)

        self.main_layout.addStretch()
