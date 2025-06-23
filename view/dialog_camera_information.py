import os
import datetime

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFormLayout, QFrame
from PySide6.QtCore import Qt
from config import get_icon


class CameraInformationDialog(QDialog):
    def __init__(self, camera_name, start_time, worker, parent=None):
        super().__init__(parent)
        self.camera_name = camera_name
        self.worker = worker
        self.moildev = worker.moildev
        self.start_time = start_time

        self.setWindowTitle("Camera Information")
        self.setWindowIcon(get_icon("identify"))
        self.setStyleSheet("background-color: #222831; color: white;")
        self.setMinimumSize(500, 400)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        title_label = QLabel("Connected Camera Information")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Use a QFrame for the background and border of the info section
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #2A3240;
                border-radius: 8px;
            }
        """)

        # QFormLayout for perfectly aligned label-value pairs
        form_layout = QFormLayout(info_frame)
        form_layout.setContentsMargins(15, 15, 15, 15)
        form_layout.setSpacing(10)
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form_layout.setLabelAlignment(Qt.AlignLeft)

        # Get camera information
        open_time_str = self.start_time.strftime("%Y-%m-%d %H:%M:%S")
        current_user = os.getlogin()

        try:
            with open("version.txt", "r") as f:
                version = f.read().strip()
                # Jika version kosong, ganti dengan "Unknown"
                version = version if version else "Unknown"
        except FileNotFoundError:
            # Jika file version.txt tidak ditemukan, set version menjadi "Unknown"
            version = "Unknown"

        info_data = [
            ("Camera Model", self.camera_name),
            ("Camera Parameters", self.moildev.camera_name),
            ("Camera FoV", f"{self.moildev.camera_fov}°"),
            ("Resolution", f"{self.moildev.image_width} x {self.moildev.image_height}"),
            ("Open Time", open_time_str),
            ("User", current_user),
            ("Version", version)
        ]

        # Add data to the form layout
        for label_text, value_text in info_data:
            label = QLabel(f"{label_text}:")
            label.setStyleSheet("font-size: 13px; font-weight: bold; color: #DDDDDD;")

            value = QLabel(str(value_text))
            value.setStyleSheet("font-size: 13px; color: white;")
            value.setWordWrap(True)  # Allows text to wrap if it's too long

            form_layout.addRow(label, value)

        main_layout.addWidget(info_frame)
        main_layout.addStretch()  # Add stretch to push button to the bottom

        # Close Button
        button_layout = QHBoxLayout()
        close_button = QPushButton("Close")
        close_button.setCursor(Qt.PointingHandCursor)
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #FF1744; 
                color: white; 
                font-size: 14px;
                font-weight: bold;
                padding: 8px 16px; 
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #D50000;
            }
        """)
        close_button.clicked.connect(self.accept)

        button_layout.addStretch()
        button_layout.addWidget(close_button)
        main_layout.addLayout(button_layout)

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()


