from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QGroupBox, QFrame
)
from PySide6.QtCore import Qt
from src.view.components.style_view import StyleManager


class AboutPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("aboutPanel")

        # Jadikan sebagai popup
        self.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Layout utama
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)
        main_layout.addStretch()

        # === Judul "About" ===
        title_label = QLabel("About")
        title_label.setStyleSheet(
            "font-weight: bold; color: white; font-size: 13px;")
        main_layout.addWidget(title_label)

        # === Baris tombol ===
        button_row = QHBoxLayout()
        button_row.setSpacing(2)

        self.btn_download = QPushButton("Download latest Version")
        self.btn_download.setStyleSheet(StyleManager.BUTTON_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE )
        self.btn_download.setMinimumWidth(160)
        button_row.addWidget(self.btn_download)

        self.btn_archive = QPushButton("Order Archive")
        self.btn_archive.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + StyleManager.BUTTON_BASE_NORMAL_STYLE)
        self.btn_archive.setMinimumWidth(160)
        button_row.addWidget(self.btn_archive)

        main_layout.addLayout(button_row)

        # === Group Box untuk detail informasi ===
        group_box = QGroupBox()  # Judul bisa dikosongkan
        group_box.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        group_box.setMinimumWidth(300)

        group_layout = QVBoxLayout(group_box)
        group_layout.setSpacing(4)
        group_layout.setContentsMargins(16, 16, 16, 16)

        info_items = [
            ("Camera Model", "USB2.0 Camera RGB (Index: 0)"),
            ("Camera Parameters", "wsx_7730_3"),
            ("Camera Fov", "220"),
            ("Resolution", "2592 X 1944"),
            ("Open Time", "2026-11-17 09:24:28"),
            ("User", "User"),
            ("Version", "v1.0.0 (Last Updated: 01/01/2026)")
        ]

        for label_text, value_text in info_items:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(4)

            label = QLabel(f"{label_text}:")
            label.setStyleSheet(
                "color: #aaa; font-size: 12px; font-weight: bold;")
            row_layout.addWidget(label)

            value = QLabel(value_text)
            value.setStyleSheet("color: white; font-size: 12px;")
            row_layout.addWidget(value)

            row_layout.addStretch()
            group_layout.addLayout(row_layout)

        main_layout.addWidget(group_box)
        self.setMinimumWidth(340)


