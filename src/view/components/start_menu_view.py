import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QGridLayout, QLineEdit, QFileDialog, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import QSize, Signal
from src.models.icons.icon_models import get_icon_path, get_icon
from src.view.components.history_item_layout_view import HistoryItemLayoutView
from src.view.components.style_view import StyleManager
import logging

logger = logging.getLogger(__name__)


class StartMenuView(QWidget):
    """Widget untuk start menu dengan form camera settings."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_source = None
        self.setObjectName("StartMenuView")
        # Widget storage for toggle visibility
        self.camera_widgets = []
        self.media_widgets = []
        self.camera_url_widgets = []
        self.main_layout = QVBoxLayout(self)

    def setup_ui(self):
        """Setup user interface."""
        # Camera settings section
        camera_layout = QVBoxLayout()
        camera_layout.setSpacing(10)

        # Camera label
        camera_label = QLabel("Camera")
        camera_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)
        camera_label.setContentsMargins(0, 0, 0, 5)

        media_source = QGroupBox()
        media_source.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        self.media_source_layout = QGridLayout(media_source)
        self.media_source_layout.setHorizontalSpacing(15)
        self.media_source_layout.setVerticalSpacing(15)  # ✅ Increased vertical spacing between rows
        self.media_source_layout.setContentsMargins(12, 15, 12, 15)
        self.media_source_layout.setColumnStretch(0, 1)
        self.media_source_layout.setColumnStretch(1, 2)
        self.media_source_layout.setColumnMinimumWidth(1, 250)

        # Labels and main combo
        media_source_label = QLabel("Media Source:")
        camera_param_label = QLabel("Camera Parameter:")

        self.media_source_combo = QComboBox()
        self.media_source_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        self.media_source_combo.addItem("Open Camera", "camera")
        self.media_source_combo.addItem("Load Media", "media")
        self.media_source_combo.addItem("RTSP Stream", "camUrl")
        self.media_source_combo.currentTextChanged.connect(self._on_media_source_changed)

        # Create forms for each mode
        self._create_camera_form()
        self._create_media_form()
        self._create_camera_url_form()

        self.camera_param_combo = QComboBox()
        self.camera_param_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        self.camera_param_combo.addItems(["Default", "High Quality", "Low Latency"])

        # Add main widgets to grid
        self.media_source_layout.addWidget(media_source_label, 0, 0)
        self.media_source_layout.addWidget(self.media_source_combo, 0, 1)

        # Widget input (device/media/url) di baris 1
        # Camera parameter di baris 2
        self.media_source_layout.addWidget(camera_param_label, 2, 0)
        self.media_source_layout.addWidget(self.camera_param_combo, 2, 1)

        # Initially show camera form
        self.show_camera_form()

        self.start_camera_btn = QPushButton("Start Camera")
        self.start_camera_btn.setStyleSheet(StyleManager.START_CAMERA_BUTTON_STYLE)
        self.start_camera_btn.setFixedHeight(40)

        camera_layout.addWidget(camera_label)
        camera_layout.addSpacing(5)
        camera_layout.addWidget(media_source)
        camera_layout.addSpacing(15)
        camera_layout.addWidget(self.start_camera_btn)

        # History section
        history_layout = QVBoxLayout()
        history_layout.setSpacing(5)

        history_label = QLabel("History")
        history_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)
        history_label.setContentsMargins(0, 10, 0, 5)

        history_box = QGroupBox()
        history_box.setStyleSheet(StyleManager.HISTORY_BOX_STYLE)

        history_box_layout = QVBoxLayout(history_box)
        history_box_layout.setContentsMargins(8, 8, 8, 8)
        history_box_layout.setSpacing(6)

        items = [
            ("Conference Room 1", "Camera: LRCP_ABCD_1"),
            ("Conference Room 2", "Camera: LRCP_ABCD_2"),
            ("Conference Room 3", "Camera: LRCP_ABCD_3"),
            ("Conference Room 4", "Camera: LRCP_ABCD_4"),
        ]

        for title, subtitle in items:
            history_list = HistoryItemLayoutView(title, subtitle)
            history_list.clicked.connect(lambda t=title: print("Clicked history:", t))
            history_box_layout.addWidget(history_list)

        history_box_layout.addStretch()

        history_layout.addWidget(history_label)
        history_layout.addWidget(history_box)

        self.main_layout.setSpacing(15)
        self.main_layout.addLayout(camera_layout)
        self.main_layout.addSpacing(25)
        self.main_layout.addLayout(history_layout)
        self.main_layout.addStretch()

    def _on_media_source_changed(self, text):
        index = self.media_source_combo.currentIndex()
        data = self.media_source_combo.currentData()
        if data == "camera":
            self.show_camera_form()
        elif data == "media":
            self.show_media_form()
        elif data == "camUrl":
            self.show_camera_url_form()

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
        """Form untuk mode 'Open Camera'."""
        self.device_label = QLabel("Device:")
        self.device_label.setContentsMargins(0, 10, 0, 0)
        device_layout = QHBoxLayout()
        device_layout.setSpacing(8)
        device_layout.setContentsMargins(0, 10, 0, 0)

        self.device_combo = QComboBox()
        self.device_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        self.device_combo.addItems(["No Camera"])
        self.device_combo.setMinimumHeight(30)
        self.device_combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.device_refresh_btn = QPushButton()
        self.device_refresh_btn.setIcon(get_icon("refresh"))
        self.device_refresh_btn.setIconSize(QSize(18, 18))
        self.device_refresh_btn.setFixedSize(50, 30)
        self.device_refresh_btn.setStyleSheet(StyleManager.DEVICE_REFRESH_BUTTON_STYLE)
        self.device_refresh_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        device_layout.addWidget(self.device_combo)
        device_layout.addWidget(self.device_refresh_btn)
        device_layout.setStretch(0, 2) 
        device_layout.setStretch(1, 1)  

        self.camera_widgets.extend([self.device_label, self.device_combo, self.device_refresh_btn])
        self.media_source_layout.addWidget(self.device_label, 1, 0)
        self.media_source_layout.addLayout(device_layout, 1, 1)

    def _create_media_form(self):
        """Form untuk mode 'Load Media'."""
        self.media_label = QLabel("Media:")
        self.media_label.setContentsMargins(0, 10, 0, 0)
        media_layout = QHBoxLayout()
        media_layout.setSpacing(8)
        media_layout.setContentsMargins(0, 10, 0, 0)

        self.media_path_input = QLineEdit()
        self.media_path_input.setStyleSheet(StyleManager.LINE_EDIT_STYLE)
        self.media_path_input.setPlaceholderText("Select or enter file path...")
        self.media_path_input.setMinimumHeight(30)
        self.media_path_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.open_file_btn = QPushButton("Browse..")
        self.open_file_btn.setFixedSize(80, 30)
        self.open_file_btn.setStyleSheet(StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)
        self.open_file_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        media_layout.addWidget(self.media_path_input)
        media_layout.addWidget(self.open_file_btn)
        media_layout.setStretch(0, 2)  
        media_layout.setStretch(1, 1)  

        self.media_widgets.extend([self.media_label, self.media_path_input, self.open_file_btn])
        self.media_source_layout.addWidget(self.media_label, 1, 0)
        self.media_source_layout.addLayout(media_layout, 1, 1)

    def _create_camera_url_form(self):
        """Form untuk mode 'RTSP Stream'."""
        self.camera_url_label = QLabel("URL:")
        url_layout = QHBoxLayout()
        url_layout.setContentsMargins(0, 0, 0, 0)

        self.camera_url_input = QLineEdit()
        self.camera_url_input.setStyleSheet(StyleManager.LINE_EDIT_STYLE)
        self.camera_url_input.setPlaceholderText("rtsp://user:pass@ip:port/stream")
        self.camera_url_input.setMinimumHeight(30)
        self.camera_url_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        url_layout.addWidget(self.camera_url_input)
        url_layout.setStretch(0, 2)  

        self.camera_url_widgets.extend([self.camera_url_label, self.camera_url_input])
        self.media_source_layout.addWidget(self.camera_url_label, 1, 0)
        self.media_source_layout.addLayout(url_layout, 1, 1)