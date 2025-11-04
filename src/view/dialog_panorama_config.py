import json
import os

from src.models.config import get_icon
import cv2
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QDoubleSpinBox, QPushButton, QWidget, QLayout)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QImage, QCloseEvent
from src.models.styles import StyleManager
import logging

logger = logging.getLogger(__name__)


class PanoramaConfiguration(QDialog):
    def __init__(self, parent=None, worker=None):
        super().__init__(parent)
        self.is_v_flipped = None
        self.is_h_flipped = None
        self.views_config = None
        self.displayed_height = None
        self.displayed_width = None
        self.maps = None
        self.setWindowTitle("Panorama Configuration")
        self.worker = worker
        self.worker.frame_original.connect(self.update_frame_panorama)
        self.view_config = self.worker.views_config[0]
        self.pause_view = self.view_config["pause_view"]

        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 15, 20, 20)  # Add margins around the main layout
        main_layout.setSpacing(15)  # Increased spacing between elements

        # Title label
        title_label = QLabel("Panorama Configuration")
        self.setWindowIcon(get_icon("moil"))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            font-size: 18px; 
            font-weight: bold; 
            margin-bottom: 10px;
            padding-top: 10px;
        """)
        main_layout.addWidget(title_label)
        main_layout.addStretch()
        main_layout.addSpacing(5)  # Add extra space after title

        # Create the QLabel and set its alignment and style
        self.image_label = QLabel("Panorama View")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("margin-bottom: 15px;")
        self.image_label.setFixedSize(640*2, 480)
        # Add the image label to the layout
        main_layout.addWidget(self.image_label)
        main_layout.addStretch()
        main_layout.setSizeConstraint(QLayout.SetFixedSize)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint| Qt.MSWindowsFixedSizeDialogHint)

        # Input Controls in One Row
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(15)
        controls_layout.setContentsMargins(15, 10, 15, 10)

        # Helper Function to create label + spinbox widget
        def create_labeled_spinbox(label_text, spinbox):
            widget = QWidget()
            layout = QVBoxLayout()
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(2)

            label = QLabel(label_text)
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("font-size: 12px; font-weight: bold;")

            spinbox.setAlignment(Qt.AlignCenter)
            spinbox.setMinimumWidth(80)

            layout.addWidget(label)
            layout.addWidget(spinbox)
            widget.setLayout(layout)
            widget.label = label
            return widget

        # Initialize all spinboxes
        self.alphamax_spin = QDoubleSpinBox()
        self.alpha_spin = QDoubleSpinBox()
        self.beta_spin = QDoubleSpinBox()
        self.crop_top_spin = QDoubleSpinBox()
        self.crop_btm_spin = QDoubleSpinBox()
        self.crop_left_spin = QDoubleSpinBox()
        self.crop_right_spin = QDoubleSpinBox()

        # Set ranges and steps
        self.alphamax_spin.setRange(-180, 360.0)
        self.alphamax_spin.setSingleStep(0.5)

        self.alpha_spin.setRange(-180, 360.0)
        self.alpha_spin.setSingleStep(0.5)

        self.beta_spin.setRange(-180, 360.0)
        self.beta_spin.setSingleStep(0.5)

        for spin in [self.crop_top_spin, self.crop_btm_spin, self.crop_left_spin, self.crop_right_spin]:
            spin.setRange(0.0, 99.0)
            spin.setSingleStep(1.0)

        # simpan widget dalam atribut supaya bisa diubah nanti
        # Create widgets and add tooltips
        self.alpha_max_widget = create_labeled_spinbox("Alpha Max", self.alphamax_spin)
        self.alpha_max_widget.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.alpha_max_widget.setToolTip("Maximum value for alpha.")

        self.alpha_widget = create_labeled_spinbox("Alpha", self.alpha_spin)
        self.alpha_widget.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.alpha_widget.setToolTip("Controls the alpha transparency level.")

        self.beta_widget = create_labeled_spinbox("Beta", self.beta_spin)
        self.beta_widget.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.beta_widget.setToolTip("Controls the beta value for adjustment.")

        self.crop_top_widget = create_labeled_spinbox("Crop Top", self.crop_top_spin)
        self.crop_top_widget.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.crop_top_widget.setToolTip("Amount to crop from the top of the image.")

        self.crop_bottom_widget = create_labeled_spinbox("Crop Bottom", self.crop_btm_spin)
        self.crop_bottom_widget.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.crop_bottom_widget.setToolTip("Amount to crop from the bottom of the image.")

        self.crop_left_widget = create_labeled_spinbox("Crop Left", self.crop_left_spin)
        self.crop_left_widget.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.crop_left_widget.setToolTip("Amount to crop from the left side of the image.")

        self.crop_right_widget = create_labeled_spinbox("Crop Right", self.crop_right_spin)
        self.crop_right_widget.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.crop_right_widget.setToolTip("Amount to crop from the right side of the image.")

        # tambahkan ke layout
        controls_layout.addWidget(self.alpha_max_widget)
        controls_layout.addWidget(self.alpha_widget)
        controls_layout.addWidget(self.beta_widget)
        controls_layout.addWidget(self.crop_top_widget)
        controls_layout.addWidget(self.crop_bottom_widget)
        controls_layout.addWidget(self.crop_left_widget)
        controls_layout.addWidget(self.crop_right_widget)

        main_layout.addLayout(controls_layout)
        main_layout.addStretch()

        button_style_primary = """
                    QPushButton {
                        background-color: #00473E;
                        color: white;
                        font-size: 14px;
                        padding: 11px;
                        border-radius: 10px;
                    }
                    QPushButton:hover {
                        background-color: #008E76;
                    }
                    QPushButton:pressed {
                        background-color: #00735C;
                    }
                    """

        button_style_danger = """
                            QPushButton {
                                background-color: #8A0000;
                                color: white;
                                font-size: 14px;
                                padding: 11px;
                                border-radius: 10px;
                            }
                             QPushButton:hover {
                                background-color: #FF4C4C;  /* Lighter red when hovered */
                            }
                            QPushButton:pressed {
                                background-color: #CC0000;  /* Darker red when pressed */
                            }
                            """

        # Button layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)  # Space between buttons

        # Play/Pause Button
        self.play_button = QPushButton()
        self.play_button.setToolTip("Play/Pause Panorama View")
        self.play_button.setStyleSheet(button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.play_button.hide()
        button_layout.addWidget(self.play_button)

        # Tombol Flip Horizontal
        self.flip_h_button = QPushButton("Flip Horizontal")
        self.flip_h_button.setToolTip("Flip Panorama View Horizontally")
        self.flip_h_button.setIcon(get_icon("flip_h"))
        self.flip_h_button.setIconSize(QSize(16, 16)) 
        self.flip_h_button.setStyleSheet(button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.flip_h_button.clicked.connect(self.flip_horizontal)
        button_layout.addWidget(self.flip_h_button)

        # Tombol Flip Vertical
        self.flip_v_button = QPushButton("Flip Vertical")
        self.flip_v_button.setToolTip("Flip Panorama View Vertically")
        self.flip_v_button.setIcon(get_icon("flip_v"))
        self.flip_v_button.setIconSize(QSize(16, 16)) 
        self.flip_v_button.setStyleSheet(button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.flip_v_button.clicked.connect(self.flip_vertical)
        button_layout.addWidget(self.flip_v_button)

        # Tombol Flip Reset
        self.flip_reset_button = QPushButton("Reset Flip")
        self.flip_reset_button.setToolTip("Reset Flip Panorama View")
        self.flip_reset_button.setIcon(get_icon("refresh"))
        self.flip_reset_button.setIconSize(QSize(16, 16)) 
        self.flip_reset_button.setStyleSheet(button_style_danger + StyleManager.TOOLTIP_STYLE)
        self.flip_reset_button.clicked.connect(self.flip_reset)
        button_layout.addWidget(self.flip_reset_button)

        button_layout.addStretch()

        # OK button
        self.ok_button = QPushButton("OK")
        self.ok_button.setStyleSheet(StyleManager.OK_BUTTON_STYLE)
        self.ok_button.setFixedWidth(100)
        self.ok_button.clicked.connect(self.accept)
        button_layout.addWidget(self.ok_button)

        # Cancel button
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setStyleSheet(StyleManager.CANCEL_BUTTON_STYLE)
        self.cancel_button.setFixedWidth(100)
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        main_layout.addLayout(button_layout)

        self.setStyleSheet(StyleManager.generate_spinbox_style())

        self.load_initial_values()
        self.update_crop_labels_panorama()
        self.update_pano_input_fields_from_controller()
        self.update_maps_panorama()
        self.alphamax_spin.valueChanged.connect(self.on_input_changed)
        self.alpha_spin.valueChanged.connect(self.on_input_changed)
        self.beta_spin.valueChanged.connect(self.on_input_changed)
        self.crop_top_spin.valueChanged.connect(self.on_input_changed)
        self.crop_btm_spin.valueChanged.connect(self.on_input_changed)
        self.crop_right_spin.valueChanged.connect(self.on_input_changed)
        self.crop_left_spin.valueChanged.connect(self.on_input_changed)
        self.update_play_button()

    def update_play_button(self):
        """
        Function to update the Play/Pause button's
        appearance based on the pause_view status
        """
        if self.pause_view:
            self.play_button.setText("Play")
            self.play_button.setIcon(get_icon("start"))
            self.play_button.setIconSize(QSize(16, 16)) 
        else:
            self.play_button.setText("Pause")
            self.play_button.setIcon(get_icon("pause"))
            self.play_button.setIconSize(QSize(16, 16)) 

        self.play_button.clicked.connect(self.toggle_play_pause)

    def toggle_play_pause(self):
        """
        Function to handle the Play/Pause button click event
        It will call pause_resume_specific_view to toggle the status
        """
        if self.play_button.text() == "Play":
            # Jika tombol Play diklik, ubah status tampilan ke 'resume'
            self.pause_resume_specific_view(0, status=False)
            self.play_button.setText("Pause")
            self.play_button.setIcon(get_icon("pause"))
            self.play_button.setIconSize(QSize(16, 16)) 
        else:
            # Jika tombol Pause diklik, ubah status tampilan ke 'pause'
            self.pause_resume_specific_view(0, status=True)
            self.play_button.setText("Play")
            self.play_button.setIcon(get_icon("start"))
            self.play_button.setIconSize(QSize(16, 16)) 

    def pause_resume_specific_view(self, index_view, status=False):
        """
        Updates the pause/resume status of the view and updates the views_config
        """
        self.worker.update_json_pause_resume_view(index_view, status)
        self.views_config = self.worker.views_config

    def flip_horizontal(self):
        self.worker.update_json_flip(0, horizontal_flip=True)
        self.views_config = self.worker.views_config
        self.update_crop_labels_panorama()
        self.update_maps_panorama()
        self.load_initial_values()

    def flip_vertical(self):
        self.worker.update_json_flip(0, vertical_flip=True)
        self.views_config = self.worker.views_config
        self.update_crop_labels_panorama()
        self.update_maps_panorama()
        self.load_initial_values()

    def flip_reset(self):
        self.worker.update_json_flip(0, reset_flip=True)
        self.views_config = self.worker.views_config
        self.update_crop_labels_panorama()
        self.update_maps_panorama()
        self.load_initial_values()

    def load_initial_values(self):
        """Memuat nilai alpha dan beta dari JSON dan mengatur input field"""
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)
                placement_camera = config_data["placement_camera"]
                self.views_config = self.worker.views_config
                # Ambil nilai alpha dan beta dari JSON
                alpha_max = config_data[placement_camera]["views_config"][0]["args"][0]
                alpha = config_data[placement_camera]["views_config"][0]["args"][1]
                beta = config_data[placement_camera]["views_config"][0]["args"][2]

                top = config_data[placement_camera]["views_config"][0]["crop_value"][0]
                btm = config_data[placement_camera]["views_config"][0]["crop_value"][1]
                right = config_data[placement_camera]["views_config"][0]["crop_value"][2]
                left = config_data[placement_camera]["views_config"][0]["crop_value"][3]

                # Perbarui input fields
                self.alphamax_spin.setValue(alpha_max)
                self.alpha_spin.setValue(alpha)
                self.beta_spin.setValue(beta)
                self.crop_top_spin.setValue(top)
                self.crop_btm_spin.setValue(btm)
                self.crop_right_spin.setValue(right)
                self.crop_left_spin.setValue(left)

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def on_input_changed(self):
        """Menangani perubahan nilai input field dan memanggil fungsi untuk memperbarui data."""
        alpha_max = self.alphamax_spin.value()
        alpha = self.alpha_spin.value()
        beta = self.beta_spin.value()

        top = self.crop_top_spin.value()
        btm = self.crop_btm_spin.value()
        right = self.crop_right_spin.value()
        left = self.crop_left_spin.value()

        total_value_vertical = top + btm
        total_value_horizontal = right + left

        # Ensure the total value is between 0 and 99
        if total_value_vertical < 0.0:
            self.crop_top_spin.setValue(0.0)
            top = 0.0
        elif total_value_vertical > 99.0:
            max_allowed_crop_btm = 99.0 - top
            self.crop_btm_spin.setValue(max_allowed_crop_btm)
            btm = max_allowed_crop_btm

        if total_value_horizontal < 0.0:
            self.crop_right_value.setValue(0.0)
            right = 0.0
        elif total_value_horizontal > 99.0:
            max_allowed_crop_left = 99.0 - right
            self.crop_left_value.setValue(max_allowed_crop_left)
            left = max_allowed_crop_left

        # Memanggil fungsi untuk memperbarui JSON dan generate map
        self.worker.update_json_and_generate_map_pano(0, alpha_max, alpha, beta, top, btm, right, left)
        self.update_maps_panorama()
        self.load_initial_values()

    def update_maps_panorama(self):
        """Menyimpan data mapping (map_x, map_y) dari worker ke dalam self.maps secara real-time."""
        self.maps = self.worker.maps_pano  # Simpan nilai terbaru dari worker

    def update_frame_panorama(self, frame):
        """Menampilkan frame yang sudah di-remap di QLabel (`image_label`) agar tampil seragam dengan `original_video`."""

        if self.maps is None:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return

        map_x_data, map_y_data = self.maps[0]
        view_config = self.views_config[0]
        pause_view = view_config["pause_view"]

        if pause_view:
            frame = self.worker.get_saved_original_pause_view(0)

        # Terapkan transformasi peta (remap)
        processed_frame = cv2.remap(frame, map_x_data, map_y_data, interpolation=cv2.INTER_LINEAR)

        processed_frame = cv2.resize(processed_frame,
                                     (processed_frame.shape[1] * 2, processed_frame.shape[0]),
                                     interpolation=cv2.INTER_LINEAR)

        if view_config.get("horizontal_flip", False):
            processed_frame = cv2.flip(processed_frame, 1)  # Flip horizontally
        if view_config.get("vertical_flip", False):
            processed_frame = cv2.flip(processed_frame, 0)  # Flip vertically

        # Dapatkan ukuran asli frame hasil transformasi
        original_height, original_width = processed_frame.shape[:2]

        # Hitung rasio aspek asli dari frame video
        aspect_ratio = original_width / original_height
        target_width, target_height = 1280, 480
        target_aspect_ratio = target_width / target_height

        if aspect_ratio > target_aspect_ratio:
            # Jika frame lebih lebar, sesuaikan tinggi
            new_width = target_width
            new_height = int(target_width / aspect_ratio)
        else:
            # Jika frame lebih tinggi, sesuaikan lebar
            new_height = target_height
            new_width = int(target_height * aspect_ratio)

        # Resize frame agar sesuai dengan ukuran maksimal 1280x480
        resized_frame = cv2.resize(processed_frame, (new_width, new_height), interpolation=cv2.INTER_LINEAR)

        if pause_view:
            self.worker.put_icon_pause(resized_frame)

        # Konversi frame yang sudah di-resize ke format QImage (RGB)
        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width
        qimage = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888)

        # Konversi ke QPixmap
        pixmap = QPixmap.fromImage(qimage)

        # Set gambar ke QLabel
        self.image_label.setPixmap(pixmap)

        # Optional: Resize QLabel to match the image size (if you want it to resize dynamically)
        self.image_label.resize(pixmap.size())

    def get_values(self):
        """Return the current values from the spin boxes"""
        return {
            'alpha': self.alpha_spin.value(),
            'top': self.crop_top_spin.value(),
            'left': self.crop_left_spin.value(),
            'beta': self.beta_spin.value(),
            'btm': self.crop_btm_spin.value(),
            'right': self.crop_right_spin.value(),
            'alphamax': self.alphamax_spin.value()
        }

    def update_pano_input_fields_from_controller(self):
        """Memperbarui nilai input field alpha dan beta di UI."""
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return
        # Baca JSON dari file
        with open(cache_file, "r") as file:
            config_data = json.load(file)
            placement_camera = config_data["placement_camera"]
            self.views_config = self.worker.views_config
            # Ambil nilai alpha dan beta dari JSON
            alpha_max = config_data[placement_camera]["views_config"][0]["args"][0]
            alpha = config_data[placement_camera]["views_config"][0]["args"][1]
            beta = config_data[placement_camera]["views_config"][0]["args"][2]

            top = config_data[placement_camera]["views_config"][0]["crop_value"][0]
            btm = config_data[placement_camera]["views_config"][0]["crop_value"][1]
            right = config_data[placement_camera]["views_config"][0]["crop_value"][2]
            left = config_data[placement_camera]["views_config"][0]["crop_value"][3]

        self.alphamax_spin.setValue(alpha_max)
        self.alpha_spin.setValue(alpha)
        self.beta_spin.setValue(beta)
        self.crop_top_spin.setValue(top)
        self.crop_btm_spin.setValue(btm)
        self.crop_right_spin.setValue(right)
        self.crop_left_spin.setValue(left)

    def update_crop_labels_panorama(self):
        view = self.worker.views_config[0]
        horizontal_flip = view["horizontal_flip"]
        vertical_flip = view["vertical_flip"]

        if horizontal_flip != self.is_h_flipped:
            # Perbarui status tersimpan
            self.is_h_flipped = horizontal_flip

        if vertical_flip != self.is_v_flipped:
            self.is_v_flipped = vertical_flip

        self.crop_left_widget.label.setText("Crop Right" if self.is_h_flipped else "Crop Left")
        self.crop_right_widget.label.setText("Crop Left" if self.is_h_flipped else "Crop Right")

        self.crop_top_widget.label.setText("Crop Bottom" if self.is_v_flipped else "Crop Top")
        self.crop_bottom_widget.label.setText("Crop Top" if self.is_v_flipped else "Crop Bottom")

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()

