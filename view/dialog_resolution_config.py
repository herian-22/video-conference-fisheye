from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel,
                               QRadioButton, QButtonGroup,
                               QDialogButtonBox, QHBoxLayout, QPushButton, QSizePolicy)
from PySide6.QtCore import Qt
from models.resolution_model import ResolutionModel
from styles import CLOSE_BUTTON_STYLE, OK_BUTTON_STYLE, CANCEL_BUTTON_STYLE
import logging

logger = logging.getLogger(__name__)


class ResolutionConfigDialog(QDialog):
    def __init__(self, parent=None, worker=None):
        super().__init__(parent)
        self.setWindowTitle("Resolution Configuration")
        self.selected_resolution = None
        self.worker = worker
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)  # Layout for the main content

        # Title label
        title_label = QLabel("Select Resolution")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)

        self.resolutions = [
            ("640 x 480 (Very Low)", "640x480"),  # Starting resolution
            ("960 x 720 (Low)", "960x720"),  # 1.5x of 640x480
            ("1280 x 960 (Medium)", "1280x960"),  # 2x of 640x480
            ("1600 x 1200 (High)", "1600x1200"),  # 2.5x of 640x480
            ("1920 x 1440 (Very High)", "1920x1440"),  # 3x of 640x480
            ("2240 x 1680 (Ultra High)", "2240x1680"),  # 3.5x of 640x480
            ("2560 x 1920 (Extreme)", "2560x1920"),  # 4x of 640x480
            ("2880 x 2160 (Super Extreme)", "2880x2160"),  # 4.5x of 640x480
            ("3200 x 2400 (Max)", "3200x2400"),  # 5x of 640x480
            ("3520 x 2640 (Ultra Max)", "3520x2640")  # 5.5x of 640x480
        ]

        self.button_group = QButtonGroup()

        # Add the radio buttons for the resolutions
        for i, (text, res) in enumerate(self.resolutions):
            radio = QRadioButton(text)
            self.button_group.addButton(radio, i)
            layout.addWidget(radio)

        # Try to load cached resolution and auto-select it
        self.load_cached_resolution()

        # Create the button box for Ok and Cancel
        button_box_layout = QHBoxLayout()
        # Add margin space to the layout
        button_box_layout.setContentsMargins(0, 10, 0, 10)  # Adds space above and below buttons

        # Create OK button
        ok_button = QPushButton("OK")
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #00BFA5;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #2f4b5d;
            }
        """)
        ok_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        ok_button.clicked.connect(self.accept)

        # Create Cancel button
        cancel_button = QPushButton("Cancel")
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: red;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #FF4C4C;
            }
            QPushButton:pressed {
                background-color: #CC0000;
            }
        """)
        cancel_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        cancel_button.clicked.connect(self.reject)

        # Add buttons to the button box layout, centered
        button_box_layout.addWidget(ok_button)
        button_box_layout.addWidget(cancel_button)
        button_box_layout.setAlignment(Qt.AlignCenter)  # Center the buttons

        layout.addLayout(button_box_layout)  # Add the button box layout to the main layout

        self.setLayout(layout)

    def load_cached_resolution(self):
        """Load resolution from cache and select the corresponding radio button."""

        resolution_model = ResolutionModel()
        # Mendapatkan width dan height dari objek ResolutionModel
        cached_width, cached_height = resolution_model.get_resolution_maps()  # Memanggil metode instansi

        # Memeriksa apakah nilai cache valid
        if cached_width is not None and cached_height is not None:
            # Mencari resolusi yang cocok dengan cache
            for i, (_, res) in enumerate(self.resolutions):
                try:
                    res_width, res_height = map(int, res.split('x'))  # Pisahkan string dan ubah ke integer
                    # Cek apakah resolusi cocok dengan cache
                    if res_width == cached_width and res_height == cached_height:
                        self.button_group.button(i).setChecked(True)  # Pilih radio button yang sesuai
                        break  # Hentikan loop setelah menemukan resolusi yang cocok
                except ValueError:
                    # Tangani kasus jika resolusi tidak bisa diproses
                    logger.error(f"Error processing resolution: {res}")

    def get_selected_resolution(self):
        """Return the width and height of the selected resolution when the dialog is accepted."""
        if self.exec_() == QDialog.Accepted:
            selected_id = self.button_group.checkedId()
            if selected_id != -1:
                resolution = self.resolutions[selected_id][1]  # Get the resolution string (e.g., '1280x720')
                width, height = map(int, resolution.split('x'))  # Split and convert to integers

                resolution_model = ResolutionModel()
                resolution_model.update_resolution_maps(width, height, self.worker)
                return width, height

        return None

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()
