import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QGridLayout, QLineEdit, QFileDialog
)
from PySide6.QtCore import QSize, Signal
from src.models.config import get_icon
from src.view.components.history_item_layout_view import HistoryItemLayoutView
from src.view.components.style_view import StyleManager
import logging

logger = logging.getLogger(__name__)


class StartMenuView(QWidget):
    """Widget untuk start menu dengan form camera settings."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_source = None

        # Widget storage for toggle visibility
        self.camera_widgets = []
        self.media_widgets = []
        self.camera_url_widgets = []
        self.main_layout = QVBoxLayout(self)

    def setup_ui(self):
        """Setup user interface."""
        # Camera settings section
        camera_layout = QVBoxLayout()
        camera_layout.setSpacing(5)

        # Camera label
        camera_label = QLabel("Camera")
        camera_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)

        media_source = QGroupBox()
        media_source.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        self.media_source_layout = QGridLayout(media_source)
        self.media_source_layout.setHorizontalSpacing(15)
        self.media_source_layout.setVerticalSpacing(10)
        self.media_source_layout.setColumnStretch(0, 1)
        self.media_source_layout.setColumnStretch(1, 2)

        # Labels
        media_source_label = QLabel("Media Source:")
        camera_param_label = QLabel("Camera Parameter:")

        self.media_source_combo = QComboBox()
        self.media_source_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        self.media_source_combo.addItem("Open Camera", "camera")
        self.media_source_combo.addItem("Load Media", "media")
        self.media_source_combo.addItem("RTSP Stream", "camUrl")

        # Create forms for each mode
        self._create_camera_form()
        self._create_media_form()
        self._create_camera_url_form()

        self.camera_param_combo = QComboBox()
        self.camera_param_combo.addItems(["Default", "High Quality", "Low Latency"])

        # Add widgets to grid layout
        self.media_source_layout.addWidget(media_source_label, 0, 0)
        self.media_source_layout.addWidget(self.media_source_combo, 0, 1)
        self.media_source_layout.addWidget(camera_param_label, 2, 0)
        self.media_source_layout.addWidget(self.camera_param_combo, 2, 1)

        # Set minimum width for input column
        self.media_source_layout.setColumnMinimumWidth(1, 200)

        self.start_camera_btn = QPushButton("Start Camera")
        self.start_camera_btn.setStyleSheet(StyleManager.START_CAMERA_BUTTON_STYLE)
        # Add to camera layout
        camera_layout.addWidget(camera_label)
        camera_layout.addWidget(media_source)
        camera_layout.addWidget(self.start_camera_btn)

        # History section
        history_layout = QVBoxLayout()
        history_layout.setSpacing(5)

        history_label = QLabel("History")
        history_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)

        history_box = QGroupBox()
        history_box.setStyleSheet(StyleManager.HISTORY_BOX_STYLE)

        history_box_layout = QVBoxLayout(history_box)
        history_box_layout.setContentsMargins(8, 8, 8, 8)
        history_box_layout.setSpacing(6)

        # Example history items
        items = [
            ("Conference Room 1", "Camera: LRCP_ABCD_1"),
            ("Conference Room 2", "Camera: LRCP_ABCD_2"),
            ("Conference Room 3", "Camera: LRCP_ABCD_3"),
            ("Conference Room 4", "Camera: LRCP_ABCD_4"),
        ]

        for title, subtitle in items:
            history_list = HistoryItemLayoutView(title, subtitle)
            history_list.clicked.connect(
                lambda t=title: print("Clicked history:", t))
            history_box_layout.addWidget(history_list)

        # Add stretch at the bottom
        history_box_layout.addStretch()

        history_layout.addWidget(history_label)
        history_layout.addWidget(history_box)

        # Add sections to main layout
        self.main_layout.addLayout(camera_layout)
        self.main_layout.addSpacing(20)
        self.main_layout.addLayout(history_layout)
        self.main_layout.addStretch()

    def get_selected_values(self):
        selected_source = self.media_source_combo.currentData()
        if selected_source == "camera":
            return {
                "parameter": self.camera_param_combo.currentText(),
                "source": "camera",
                "device": self.device_combo.currentData()
            }
        elif selected_source == "media":
            return {
                "parameter": self.camera_param_combo.currentText(),
                "source": "media",
                "device": self.media_path_input.text(),
            }
        elif selected_source == "camUrl":
            return {
                "parameter": self.camera_param_combo.currentText(),
                "source": "camUrl",
                "device": self.camera_url_input.text(),
            }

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
        device_layout = QHBoxLayout()
        self.device_combo = QComboBox()
        self.device_combo.addItems(["Device 1", "Device 2", "Device 3"])

        self.device_refresh_btn = QPushButton()
        self.device_refresh_btn.setIcon(get_icon("refresh"))
        self.device_refresh_btn.setIconSize(QSize(18, 18))
        self.device_refresh_btn.setFixedSize(50, 28)
        self.device_refresh_btn.setStyleSheet(
            StyleManager.DEVICE_REFRESH_BUTTON_STYLE
        )
        device_layout.addWidget(self.device_combo)
        device_layout.addWidget(self.device_refresh_btn)
        self.camera_widgets.extend([self.device_label, self.device_combo, self.device_refresh_btn])
        self.media_source_layout.addWidget(self.device_label, 1, 0)
        self.media_source_layout.addLayout(device_layout, 1, 1)

    def _create_media_form(self):
        """Form untuk mode 'Load Media'."""
        self.media_label = QLabel("Media:")
        media_layout = QHBoxLayout()
        self.media_path_input = QLineEdit()
        self.media_path_input.setPlaceholderText("Select or enter file path...")

        self.open_file_btn = QPushButton("Browse...")
        self.open_file_btn.setFixedSize(80, 28)
        self.open_file_btn.setStyleSheet(
            StyleManager.DEVICE_REFRESH_BUTTON_STYLE
        )
        media_layout.addWidget(self.media_path_input)
        media_layout.addWidget(self.open_file_btn)
        self.media_widgets.extend([self.media_label, self.media_path_input, self.open_file_btn])
        self.media_source_layout.addWidget(self.media_label, 1, 0)
        self.media_source_layout.addLayout(media_layout, 1, 1)

    def _create_camera_url_form(self):
        """Form untuk mode 'RTSP Stream'."""
        self.camera_url_label = QLabel("URL:")
        url_layout = QHBoxLayout()
        self.camera_url_input = QLineEdit()
        self.camera_url_input.setPlaceholderText("rtsp://user:pass@ip:port/stream")
        url_layout.addWidget(self.camera_url_input)
        self.camera_url_widgets.extend([self.camera_url_label, self.camera_url_input])
        self.media_source_layout.addWidget(self.camera_url_label, 1, 0)
        self.media_source_layout.addLayout(url_layout, 1, 1)

