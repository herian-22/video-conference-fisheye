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
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(6)

        # === Judul "About" ===
        title_label = QLabel("About")
        title_label.setStyleSheet(
            "font-weight: bold; color: white; font-size: 13px;")
        main_layout.addWidget(title_label)

        # === Baris tombol ===
        button_row = QHBoxLayout()
        button_row.setSpacing(2)

        btn_download = QPushButton("Download latest Version")
        btn_download.setStyleSheet(
            "background-color: #007bff; color: white; border-radius: 4px; padding: 4px 8px; font-size: 12px;"
        )
        button_row.addWidget(btn_download)

        btn_archive = QPushButton("Order Archive")
        btn_archive.setStyleSheet(
            "background-color: #555; color: white; border-radius: 4px; padding: 4px 8px; font-size: 12px;"
        )
        button_row.addWidget(btn_archive)

        main_layout.addLayout(button_row)

        # === Group Box untuk detail informasi ===
        group_box = QGroupBox()  # Judul bisa dikosongkan
        group_box.setStyleSheet("""
            QGroupBox {
                border: 1px solid #333;
                border-radius: 4px;
                margin-top: 8px;
                padding: 6px;
                background-color: #222;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 4px;
                color: #aaa;
                font-size: 11px;
            }
        """)

        group_layout = QVBoxLayout(group_box)
        group_layout.setSpacing(4)
        group_layout.setContentsMargins(6, 6, 6, 6)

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

        # === Tombol Close (X) ===
        close_btn = QPushButton("×")
        close_btn.setFixedSize(20, 20)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff5555;
                color: white;
                border-radius: 10px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #ff3333;
            }
        """)
        close_btn.clicked.connect(self.hide)
        self.close_button = close_btn
        self.close_button.setParent(self)
        self.close_button.move(self.width() - 24, 4)

        self.setFixedWidth(235)
        self.setMaximumHeight(320)

        self.resizeEvent = self._on_resize

    def _on_resize(self, event):
        self.close_button.move(self.width() - 24, 4)
        super().resizeEvent(event)

    def show_at(self, pos):
        self.move(pos)
        self.show()
