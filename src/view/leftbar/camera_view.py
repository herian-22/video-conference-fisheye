from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox
)
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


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
        self.setObjectName("cameraView")
        self.setFixedWidth(235)

        # Layout utama: QVBoxLayout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(8)

        # === Judul Section ===
        title = QLabel("Camera")
        title.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title)
        main_layout.addSpacing(4)

        label_media = QLabel("Media Source")
        label_media.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        main_layout.addWidget(label_media)
        main_layout.addSpacing(2)

        # === ComboBox utama (Media Source) ===
        self.combo_box = QComboBox()
        self.combo_box.addItems(["Open Camera", "Load Media", "RTSP Stream"])
        self.combo_box.currentTextChanged.connect(self.on_combo_changed)
        self.combo_box.setStyleSheet(
            StyleManager.COMBO_BOX_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        main_layout.addWidget(self.combo_box)
        main_layout.addSpacing(8)

        # === QHBoxLayout untuk Device + Refresh ===
        device_layout = QHBoxLayout()
        device_layout.setSpacing(10)
        device_layout.setContentsMargins(
            0, 0, 0, 0)  # Tidak perlu margin tambahan

        label_device = QLabel("Device :")
        label_device.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        main_layout.addWidget(label_device)

        self.combo_device = QComboBox()
        self.combo_device.addItems(["LRCP USB CAM"])
        self.combo_device.setFixedWidth(150)
        self.combo_device.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        device_layout.addWidget(self.combo_device)

        # parameter

        btn_refresh = QPushButton()
        btn_refresh.setFixedWidth(40)
        btn_refresh.setIcon(get_icon("refresh"))
        btn_refresh.setStyleSheet(StyleManager.DEVICE_REFRESH_BUTTON_STYLE)
        btn_refresh.clicked.connect(self.on_refresh_clicked)
        device_layout.addWidget(btn_refresh)

        # Tambahkan QHBoxLayout ke dalam QVBoxLayout utama
        main_layout.addLayout(device_layout)
        main_layout.addSpacing(12)

        # === ComboBox Parameter ===
        label_parameter = QLabel("Parameter")
        label_parameter.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        main_layout.addWidget(label_parameter)
        main_layout.addSpacing(2)
        self.combo_box_parameter = QComboBox()
        self.combo_box_parameter.addItems(["LRCP_ABCS_2", "LRCP_ABCS_3"])
        self.combo_box_parameter.currentTextChanged.connect(
            self.on_combo_changed)
        self.combo_box_parameter.setStyleSheet(
            StyleManager.COMBO_BOX_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        main_layout.addWidget(self.combo_box_parameter)
        main_layout.addSpacing(8)

        # === Tombol Mode ===
        self.btn_start = QPushButton("Start Camera")
        self.btn_pause = QPushButton("Pause Camera")
        self.btn_stop = QPushButton("Stop Camera")

        self.btn_start.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            StyleManager.BUTTON_CENTER_TEXT_STYLE
        )
        main_layout.addWidget(self.btn_start)
        self.btn_pause.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_DEFAULT_STYLE +
            StyleManager.BUTTON_CENTER_TEXT_STYLE
        )
        main_layout.addWidget(self.btn_pause)
        self.btn_stop.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_DANGER_STYLE +
            StyleManager.BUTTON_CENTER_TEXT_STYLE
        )
        main_layout.addWidget(self.btn_stop)

        # === ComboBox Resolution ===
        label_resolution = QLabel("Resolution")
        label_resolution.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        main_layout.addWidget(label_resolution)
        main_layout.addSpacing(2)
        self.combo_box_resolution = QComboBox()
        self.combo_box_resolution.addItems(["Low", "Medium", "High"])
        self.combo_box_resolution.currentTextChanged.connect(
            self.on_combo_changed)
        self.combo_box_resolution.setStyleSheet(
            StyleManager.COMBO_BOX_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        main_layout.addWidget(self.combo_box_resolution)
        label_tracking = QLabel("AI Tracking")
        label_tracking.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        self.btn_tracking = QPushButton("AI Tracking")
        self.btn_tracking.setIcon(get_icon("reset"))
        self.btn_tracking.setIconSize(QSize(16, 16))
        self.btn_tracking.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        main_layout.addWidget(label_tracking)
        main_layout.addSpacing(2)
        main_layout.addWidget(self.btn_tracking)
        main_layout.addSpacing(8)

        main_layout.addStretch()

        # Tidak perlu panggil setLayout() lagi karena sudah dipass ke QVBoxLayout(self)

    def on_combo_changed(self, text):
        print(f"Pilihan Media Source: {text}")

    def on_refresh_clicked(self):
        print("Refresh device list")
        # Tambahkan logika refresh perangkat di sini jika diperlukan