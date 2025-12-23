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

        # label_media = QLabel("Media Source")
        # label_media.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        # self.main_layout.addWidget(label_media)
        # self.main_layout.addSpacing(2)
        #
        # # === ComboBox utama (Media Source) ===
        # self.media_source_combo = QComboBox()
        # self.media_source_combo.addItem("Open Camera", "camera")
        # self.media_source_combo.addItem("Load Media", "media")
        # self.media_source_combo.addItem("RTSP Stream", "camUrl")
        # self.media_source_combo.currentTextChanged.connect(self.on_combo_changed)
        # self.media_source_combo.setStyleSheet(
        #     StyleManager.COMBO_BOX_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        # )
        # self.main_layout.addWidget(self.media_source_combo)
        # self.main_layout.addSpacing(8)
        #
        # # === QHBoxLayout untuk Device + Refresh ===
        # self.device_layout = QHBoxLayout()
        # self.device_layout.setSpacing(10)
        # self.device_layout.setContentsMargins(
        #     0, 0, 0, 0)  # Tidak perlu margin tambahan
        #
        # # Create forms for each mode
        # self._create_camera_form()
        # self._create_media_form()
        # self._create_camera_url_form()
        #
        # # Tambahkan QHBoxLayout ke dalam QVBoxLayout utama
        # self.main_layout.addLayout(self.device_layout)
        # self.main_layout.addSpacing(12)
        #
        # # === ComboBox Parameter ===
        # label_parameter = QLabel("Parameter")
        # label_parameter.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        # self.main_layout.addWidget(label_parameter)
        # self.main_layout.addSpacing(2)
        # self.camera_param_combo = QComboBox()
        # self.camera_param_combo.addItems(["LRCP_ABCS_2", "LRCP_ABCS_3"])
        # self.camera_param_combo.currentTextChanged.connect(
        #     self.on_combo_changed)
        # self.camera_param_combo.setStyleSheet(
        #     StyleManager.COMBO_BOX_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        # )
        # self.main_layout.addWidget(self.camera_param_combo)
        # self.main_layout.addSpacing(8)
        #
        # # Initially show camera form
        # self.show_camera_form()

        # === Tombol Mode ===
        # self.btn_start = QPushButton("Start Camera")
        self.btn_pause = QPushButton("   Pause Camera")
        self.btn_stop = QPushButton("   Stop Camera")

        # self.btn_start.setStyleSheet(
        #     StyleManager.CAMERA_OPTION_BUTTON_STYLE +
        #     StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
        #     StyleManager.BUTTON_CENTER_TEXT_STYLE
        # )
        # self.main_layout.addWidget(self.btn_start)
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
        self.combo_box_resolution.currentTextChanged.connect(
            self.on_combo_changed)
        self.combo_box_resolution.setStyleSheet(StyleManager.generate_combo_purple_style())
        self.main_layout.addWidget(self.combo_box_resolution)
        label_tracking = QLabel("AI Tracking")
        label_tracking.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        self.btn_tracking = QPushButton("   AI Tracking")
        self.btn_tracking.setIcon(get_icon("reset"))
        self.btn_tracking.setIconSize(QSize(16, 16))
        self.btn_tracking.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        self.btn_tracking.setToolTip(TooltipManager.CAM_AI_TRACKING)
        self.main_layout.addWidget(label_tracking)
        self.main_layout.addSpacing(2)
        self.main_layout.addWidget(self.btn_tracking)
        self.main_layout.addSpacing(8)

        self.main_layout.addStretch()

        # Tidak perlu panggil setLayout() lagi karena sudah dipass ke QVBoxLayout(self)

    def on_combo_changed(self, text):
        data = self.media_source_combo.currentData()
        if data == "camera":
            self.show_camera_form()
        elif data == "media":
            self.show_media_form()
        elif data == "camUrl":
            self.show_camera_url_form()

    def on_refresh_clicked(self):
        print("Refresh device list")
        # Tambahkan logika refresh perangkat di sini jika diperlukan

    def show_camera_form(self):
        for widget in self.camera_widgets:
            widget.setVisible(True)
        for widget in self.media_widgets:
            widget.setVisible(False)
        for widget in self.camera_url_widgets:
            widget.setVisible(False)

    def show_media_form(self):
        for widget in self.media_widgets:
            widget.setVisible(True)
        for widget in self.camera_widgets:
            widget.setVisible(False)
        for widget in self.camera_url_widgets:
            widget.setVisible(False)

    def show_camera_url_form(self):
        for widget in self.camera_url_widgets:
            widget.setVisible(True)
        for widget in self.camera_widgets:
            widget.setVisible(False)
        for widget in self.media_widgets:
            widget.setVisible(False)

    def _create_camera_form(self):
        self.label_device = QLabel("Device :")
        self.label_device.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        self.main_layout.addWidget(self.label_device)

        self.device_combo = QComboBox()
        self.device_combo.setFixedWidth(150)
        self.device_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        self.device_layout.addWidget(self.device_combo)


        self.device_refresh_btn = QPushButton()
        self.device_refresh_btn.setFixedWidth(40)
        self.device_refresh_btn.setIcon(get_icon("refresh"))
        self.device_refresh_btn.setStyleSheet(StyleManager.DEVICE_REFRESH_BUTTON_STYLE)
        self.device_refresh_btn.clicked.connect(self.on_refresh_clicked)
        self.device_layout.addWidget(self.device_refresh_btn)
        self.camera_widgets.extend([self.label_device, self.device_combo, self.device_refresh_btn])

    def _create_media_form(self):
        self.media_label = QLabel("Media :")
        self.media_label.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        self.main_layout.addWidget(self.media_label)

        self.media_path_input = QLineEdit()
        self.media_path_input.setStyleSheet(StyleManager.LINE_EDIT_STYLE)
        self.media_path_input.setPlaceholderText("Select or enter file path...")
        self.media_path_input.setMinimumHeight(30)
        self.device_layout.addWidget(self.media_path_input)

        self.open_file_btn = QPushButton("Browse...")
        self.open_file_btn.setFixedSize(80, 30)
        self.open_file_btn.setStyleSheet(StyleManager.DEVICE_REFRESH_BUTTON_STYLE)
        # self.open_file_btn.clicked.connect(self.on_refresh_clicked)
        self.device_layout.addWidget(self.open_file_btn)

        self.media_widgets.extend([self.media_label, self.media_path_input, self.open_file_btn])

    def _create_camera_url_form(self):
        self.camera_url_label = QLabel("Camera URL :")
        self.camera_url_label.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        self.main_layout.addWidget(self.camera_url_label)

        self.camera_url_input = QLineEdit()
        self.camera_url_input.setStyleSheet(StyleManager.LINE_EDIT_STYLE)
        self.camera_url_input.setPlaceholderText("rtsp://user:pass@ip:port/stream")
        self.camera_url_input.setMinimumHeight(30)
        self.device_layout.addWidget(self.camera_url_input)

        self.camera_url_widgets.extend([self.camera_url_label, self.camera_url_input])
