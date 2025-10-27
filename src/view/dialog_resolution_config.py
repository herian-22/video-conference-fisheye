from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel,
                               QWidget,QRadioButton, QButtonGroup,
                               QHBoxLayout, QPushButton, QSizePolicy, QLayout)
from PySide6.QtCore import Qt
from src.models.resolution_model import ResolutionModel
from src.models.styles import StyleManager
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
        layout.setSizeConstraint(QLayout.SetFixedSize)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint| Qt.MSWindowsFixedSizeDialogHint)
        
        self.setToolTip("Choose an output resolution. This window will stay on top of other apps.")
        self.setStyleSheet(StyleManager.TOOLTIP_STYLE)

        content = QWidget(self)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content.setStyleSheet(StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE)
        
        # Title label
        title_label = QLabel("Select Resolution")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)
        # Ambil ukuran maksimum dari device
        max_width = self.worker.moildev.image_width
        max_height = self.worker.moildev.image_height

        # Daftar resolusi (tetap lengkap)
        self.resolutions = [
            ("640 x 480 (Very Low)", "640x480"),
            ("960 x 720 (Low)", "960x720"),
            ("1280 x 960 (Medium)", "1280x960"),
            ("1600 x 1200 (High)", "1600x1200"),
            ("1920 x 1440 (Very High)", "1920x1440"),
            ("2240 x 1680 (Ultra High)", "2240x1680"),
            ("2560 x 1920 (Extreme)", "2560x1920"),
            ("2880 x 2160 (Super Extreme)", "2880x2160"),
            ("3200 x 2400 (Max)", "3200x2400"),
            ("3520 x 2640 (Ultra Max)", "3520x2640")
        ]

        self.button_group = QButtonGroup()
        

        # Loop untuk menambahkan semua radio button
        for i, (text, res) in enumerate(self.resolutions):
            try:
                # Parse resolusi
                res_width, res_height = map(int, res.split('x'))

                # Buat radio button
                radio = QRadioButton(text)
                radio.setAccessibleName(text)
                self.button_group.addButton(radio, i)
                layout.addWidget(radio)

                # Tentukan tooltip per item
                if res_width > max_width or res_height > max_height:
                    tip = (
                        f"{text}\n"
                        f"Effect: Changes the output canvas and pixel data size to {res_width}×{res_height} "
                        f"(resampling may occur).\n"
                        f"Status: Exceeds device limit ({max_width}×{max_height})."
                    )
                else:
                    tip = (
                        f"{text}\n"
                        f"Output: {res_width}×{res_height}\n"
                        f"Effect: Changes the output canvas and pixel data size to {res_width}×{res_height} "
                        f"(resampling may occur).\n"
                        f"Status: Compatible with device ({max_width}×{max_height})."
                    )

                radio.setToolTip(tip)

                # Non-aktifkan jika melebihi batas perangkat
                if res_width > max_width or res_height > max_height:
                    radio.hide() # Tidak bisa diklik
                    logger.info(f"Disabled resolution {res}: exceeds device limits ({max_width}x{max_height})")
                else:
                    logger.info(f"Enabled resolution {res}: within limits")

            except ValueError as e:
                logger.error(f"Error parsing resolution '{res}': {e}")
                continue 

        layout.addWidget(content)

        # Try to load cached resolution and auto-select it
        self.load_cached_resolution()

        # Create the button box for Ok and Cancel
        button_box_layout = QHBoxLayout()
        # Add margin space to the layout
        button_box_layout.setContentsMargins(0, 10, 0, 10)  # Adds space above and below buttons

        # Create OK button
        ok_button = QPushButton("OK")
        ok_button.setStyleSheet(StyleManager.OK_BUTTON_STYLE)
        ok_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        ok_button.setToolTip("Apply the selected resolution and close the dialog.")
        ok_button.clicked.connect(self.accept)

        # Create Cancel button
        cancel_button = QPushButton("Cancel")
        cancel_button.setStyleSheet(StyleManager.CANCEL_BUTTON_STYLE)
        cancel_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        cancel_button.setToolTip("Discard changes and close")
        cancel_button.clicked.connect(self.reject)

        # Add buttons to the button box layout, centered
        button_box_layout.addWidget(ok_button)
        button_box_layout.addWidget(cancel_button)
        button_box_layout.setAlignment(Qt.AlignCenter)  # Center the buttons

        layout.addLayout(button_box_layout)  # Add the button box layout to the main layout

        self.setLayout(layout)

    def load_cached_resolution(self):
        """Load resolution from cache and select the corresponding radio button."""

        resolution_model = ResolutionModel(self.worker.cache_file)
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
        selected_id = self.button_group.checkedId()
        if selected_id != -1:
            resolution = self.resolutions[selected_id][1]  # Get the resolution string (e.g., '1280x720')
            width, height = map(int, resolution.split('x'))  # Split and convert to integers

            resolution_model = ResolutionModel(self.worker.cache_file)
            resolution_model.update_resolution_maps(width, height, self.worker)
            return width, height

        return None

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()
