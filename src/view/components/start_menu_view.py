from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QGridLayout
)
from PySide6.QtCore import QSize
from src.models.config import get_icon
from src.view.components.history_item_layout_view import HistoryItemLayoutView
from src.view.components.style_view import StyleManager


class StartMenuView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        main_layout = QVBoxLayout(self)

        camera_layout = QVBoxLayout()
        camera_layout.setSpacing(5)
        camera_label = QLabel("Camera")
        camera_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)

        media_source = QGroupBox()
        media_source.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        media_source_layout = QGridLayout(media_source)
        media_source_layout.setHorizontalSpacing(15)
        media_source_layout.setVerticalSpacing(10)
        media_source_layout.setColumnStretch(0, 1)
        media_source_layout.setColumnStretch(1, 2)

        media_source_label = QLabel("Media Source :")
        device_label = QLabel("Device :")
        camera_param_label = QLabel("Camera Parameter :")

        media_source_combo = QComboBox()
        media_source_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        media_source_combo.addItems(["Camera", "Video File", "RTSP Stream"])

        device_layout = QHBoxLayout()
        device_combo = QComboBox()
        device_combo.addItems(["Device 1", "Device 2", "Device 3"])
        device_refresh_btn = QPushButton()
        device_refresh_btn.setIcon(get_icon("refresh"))
        device_refresh_btn.setIconSize(QSize(18, 18))
        device_refresh_btn.setFixedSize(50, 28)
        device_refresh_btn.setStyleSheet(
            StyleManager.DEVICE_REFRESH_BUTTON_STYLE)
        device_layout.addWidget(device_combo)
        device_layout.addWidget(device_refresh_btn)

        camera_param_combo = QComboBox()
        camera_param_combo.addItems(["Default", "High Quality", "Low Latency"])

        # Tambahkan ke grid
        media_source_layout.addWidget(media_source_label, 0, 0)
        media_source_layout.addWidget(media_source_combo, 0, 1)
        media_source_layout.addWidget(device_label, 1, 0)
        media_source_layout.addLayout(device_layout, 1, 1)
        media_source_layout.addWidget(camera_param_label, 2, 0)
        media_source_layout.addWidget(camera_param_combo, 2, 1)

        # Atur alignment untuk kolom input
        media_source_layout.setColumnMinimumWidth(1, 200)

        start_camera_btn = QPushButton("Start Camera")
        start_camera_btn.setStyleSheet(StyleManager.START_CAMERA_BUTTON_STYLE)

        camera_layout.addWidget(camera_label)
        camera_layout.addWidget(media_source)
        camera_layout.addWidget(start_camera_btn)

        history_layout = QVBoxLayout()
        history_layout.setSpacing(5)

        history_label = QLabel("History")
        history_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)

        history_box = QGroupBox()
        history_box.setStyleSheet(StyleManager.HISTORY_BOX_STYLE)

        history_box_layout = QVBoxLayout(history_box)
        history_box_layout.setContentsMargins(8, 8, 8, 8)
        history_box_layout.setSpacing(6)

        # ===== CONTOH DATA HISTORY =====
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

        # kalau mau ada spacer di bawah supaya rapi
        history_box_layout.addStretch()

        history_layout.addWidget(history_label)
        history_layout.addWidget(history_box)

        main_layout.addLayout(camera_layout)
        main_layout.addSpacing(20)
        main_layout.addLayout(history_layout)
        main_layout.addStretch()
