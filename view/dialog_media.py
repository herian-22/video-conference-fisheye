import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QGridLayout, QComboBox
)
from PySide6.QtGui import QFont, QCloseEvent
from PySide6.QtCore import Qt, QSize
from styles import StyleManager
from config import get_icon
import logging
logger = logging.getLogger(__name__)


class MediaSourceDialog(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle("Select Camera")
        self.setWindowIcon(get_icon("moil"))
        self.setFixedSize(300, 200)

        # Inisialisasi variabel
        self.selected_device_index = None
        self.selected_camera_name = None

        # Layout utama
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        # Judul dialog
        self._add_title()

        # Input field layout
        self._add_input_fields()

        # Tombol OK dan Cancel
        self._add_buttons()

    def _add_title(self):
        """Menambahkan judul dialog."""
        title_label = QLabel("Camera Configuration")
        title_label.setFont(QFont("Poppins", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

    def _add_input_fields(self):
        """Menambahkan field input untuk perangkat."""
        # Grid layout untuk input
        input_layout = QGridLayout()
        input_layout.setHorizontalSpacing(10)
        input_layout.setVerticalSpacing(15)

        # Label "Device"
        device_label = QLabel("Device:")
        device_label.setFont(QFont("Poppins", 10))
        device_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        # Dropdown untuk daftar perangkat
        self.device_input = QComboBox(self)
        self.populate_device_list()

        # Tombol Refresh
        refresh_button = QPushButton(self)
        refresh_button.setIcon(get_icon("refresh"))
        refresh_button.setIconSize(QSize(20,20))
        refresh_button.clicked.connect(self.on_refresh_clicked)

        # Susun dalam HBoxLayout
        device_layout = QHBoxLayout()
        device_layout.addWidget(device_label)
        device_layout.addWidget(self.device_input)
        device_layout.addWidget(refresh_button)
        device_layout.setSpacing(10)

        # Tambahkan ke input_layout
        input_layout.addLayout(device_layout, 0, 0, 1, 2)

        # Tambahkan input_layout ke main_layout
        self.main_layout.addLayout(input_layout)

    def _add_buttons(self):
        """Menambahkan tombol OK dan Cancel."""
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.setAlignment(Qt.AlignRight)

        # Tombol OK
        self.ok_button = QPushButton("OK")
        self.ok_button.setFixedWidth(80)
        self.ok_button.clicked.connect(self.on_ok_clicked)

        # Tombol Cancel
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(80)
        self.cancel_button.clicked.connect(self.reject)

        # Tambahkan tombol ke layout
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        # Tambahkan button_layout ke main_layout
        self.main_layout.addLayout(button_layout)

    def populate_device_list(self, refresh=False):
        if refresh:
            self.controller.model.detect_cameras(force_refresh=True)
        cameras = self.controller.get_available_cameras()
        self.device_input.clear()
        if cameras:
            for index, name in cameras:
                self.device_input.addItem(name, index)
        else:
            self.device_input.addItem("No Camera Found", -1)

    def on_refresh_clicked(self):
        """Handle tombol Refresh."""
        self.populate_device_list(refresh=True)

    def on_ok_clicked(self):
        """Handle tombol OK."""
        selected_index = self.device_input.currentData()  # Ambil data terkait
        if selected_index is not None and selected_index != -1:
            self.selected_device_index = selected_index
            self.selected_camera_name = self.device_input.currentText()
            # logger.info(f"Selected Device Index: {self.selected_device_index}")  # Debug log
            self.accept()
        else:
            logger.error("No valid device selected.")
            self.populate_device_list(refresh=False)

    def get_selected_values(self):
        """Mengambil nilai perangkat yang dipilih."""
        return {"device_index": self.selected_device_index}

    def get_selected_name(self):
        """Mengambil nilai perangkat yang dipilih."""
        return {"device_name": self.selected_camera_name}

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()
