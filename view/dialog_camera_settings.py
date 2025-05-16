import json
import os
from datetime import datetime

import cv2
from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QDoubleSpinBox, QPushButton, QGridLayout, QSpacerItem, QSizePolicy, QDialog, QMenu, QFileDialog
)
from PySide6.QtCore import QSize

from controller.virtual_camera_controller import VirtualCameraWorker
from models.util.moilutils import MoilUtils
from config import get_icon

from models.cache_model import CacheModel


class CameraSettingsForm(QDialog):
    def __init__(self, parent=None, index=None, worker=None,):
        super().__init__(parent)
        self.worker = worker  # Simpan worker
        self.index = index  # Simpan index dari DeviceCard
        self.maps = None
        self.current_frame = None
        self.worker.maps_anypoint.connect(self.update_maps_anypoint)
        self.worker.frame_original.connect(self.update_frame)
        self.worker.frame_original.connect(self.update_frame_anypoint)
        self.worker.update_alpha_beta_signal.connect(self.update_input_fields_from_controller)
        self.is_handling_click = False
        self.moildev = VirtualCameraWorker.moildev
        self.setStyleSheet("background-color: #222831")
        self.cache_model = CacheModel()

        # Layout utama
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)

        # Judul
        title_label = QLabel(f"View {index} Settings")
        title_label.setStyleSheet("color: white; font-size: 18px; font-weight: bold; text-align: center;")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        self.setWindowIcon(get_icon("moil"))
        self.setWindowTitle("View Settings")

        # Layout untuk tampilan video
        video_layout = QHBoxLayout()
        video_layout.setSpacing(40)  # Atur jarak antar video

        # Anypoint View
        anypoint_layout = QVBoxLayout()
        anypoint_layout.setSpacing(5)

        anypoint_label = QLabel("Anypoint View")
        anypoint_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        anypoint_label.setAlignment(Qt.AlignCenter)
        anypoint_label.setFixedHeight(30)

        self.anypoint_video = QLabel("Anypoint View Placeholder")
        self.anypoint_video.setStyleSheet("background-color: #d3d3d3; border: 1px solid #000;")
        self.anypoint_video.setFixedSize(640, 480)
        self.anypoint_video.setAlignment(Qt.AlignCenter)

        # Set a placeholder image (if needed)
        self.anypoint_video.setPixmap(QPixmap("path_to_image.jpg"))  # Example of setting an image

        # Connect the custom context menu event
        self.anypoint_video.setContextMenuPolicy(Qt.CustomContextMenu)
        self.anypoint_video.customContextMenuRequested.connect(self.show_context_menu)

        anypoint_layout.addWidget(anypoint_label)
        anypoint_layout.addWidget(self.anypoint_video)
        video_layout.addLayout(anypoint_layout)

        # Original View
        original_layout = QVBoxLayout()
        original_layout.setSpacing(10)

        original_label = QLabel("Original View")
        original_label.setStyleSheet("color: white; font-size: 14px; font-weight: bold;")
        original_label.setAlignment(Qt.AlignCenter)
        original_label.setContentsMargins(0, 0, 0, 0)
        original_label.setFixedHeight(20)

        self.original_video = QLabel("Original View Placeholder")
        self.original_video = ClickableLabel()  # Menggunakan QLabel yang bisa diklik
        self.original_video.setStyleSheet("background-color: #d3d3d3; border: 1px solid #000;")
        self.original_video.setFixedSize(320, 240)
        self.original_video.setAlignment(Qt.AlignCenter)
        self.original_video.setScaledContents(True)
        # Hubungkan klik ke fungsi
        self.original_video.clicked.connect(self.handle_click_on_video)

        original_layout.addWidget(original_label)
        original_layout.addWidget(self.original_video)
        video_layout.addLayout(original_layout)

        # Tambahkan layout video ke layout utama
        main_layout.addLayout(video_layout)

        # Layout bawah (kontrol dan navigasi)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(20)

        # Kontrol Parameter
        control_layout = QVBoxLayout()
        control_layout.setSpacing(5)

        # Alpha
        self.alpha_input = QDoubleSpinBox()  # Menyimpan referensi ke alpha_input
        alpha_layout = QHBoxLayout()
        alpha_layout.setSpacing(5)  # Kurangi jarak antar elemen
        alpha_label = QLabel("alpha:")
        alpha_label.setStyleSheet("font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;")
        alpha_label.setMaximumWidth(50)
        self.alpha_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.alpha_input.setFixedWidth(90)
        self.alpha_input.setFixedHeight(30)
        self.alpha_input.setDecimals(2)  # Atur jumlah angka desimal
        self.alpha_input.setRange(-100.0, 100.0)  # Rentang nilai
        self.alpha_input.setSingleStep(0.1)  # Langkah kenaikan/penurunan
        self.alpha_input.setStyleSheet("""QDoubleSpinBox {
                                             background: #2A3240;
                                             color: white;
                                             font-size: 12px;
                                             padding: 6px;
                                             border-radius: 5px;
                                             border-color: white;
                                          }""")
        alpha_layout.addWidget(alpha_label)
        alpha_layout.addWidget(self.alpha_input)
        control_layout.addLayout(alpha_layout)

        # Beta
        self.beta_input = QDoubleSpinBox()  # Menyimpan referensi ke beta_input
        beta_layout = QHBoxLayout()
        beta_layout.setSpacing(5)
        beta_label = QLabel("beta:")
        beta_label.setStyleSheet("font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;")
        beta_label.setMaximumWidth(50)
        self.beta_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.beta_input.setFixedWidth(90)
        self.beta_input.setFixedHeight(30)
        self.beta_input.setDecimals(2)
        self.beta_input.setRange(-100.0, 100.0)
        self.beta_input.setSingleStep(0.1)
        self.beta_input.setStyleSheet("""QDoubleSpinBox {
                                             background: #2A3240;
                                             color: white;
                                             font-size: 12px;
                                             padding: 6px;
                                             border-radius: 5px;
                                             border-color: white;
                                          }""")
        beta_layout.addWidget(beta_label)
        beta_layout.addWidget(self.beta_input)
        control_layout.addLayout(beta_layout)

        bottom_layout.addLayout(control_layout)

        # Zoom
        self.zoom_input = QDoubleSpinBox()
        zoom_layout = QHBoxLayout()
        zoom_layout.setSpacing(5)
        zoom_label = QLabel("zoom:")
        zoom_label.setStyleSheet("font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;")
        zoom_label.setMaximumWidth(50)
        self.alpha_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.zoom_input.setFixedWidth(90)
        self.zoom_input.setFixedHeight(30)
        self.zoom_input.setDecimals(2)
        self.zoom_input.setRange(0.0, 100.0)
        self.zoom_input.setSingleStep(0.1)
        self.zoom_input.setStyleSheet("""
                QDoubleSpinBox {
                    background: #2A3240;
                    color: white;
                    font-size: 12px;
                    padding: 6px;
                    border-radius: 5px;
                    border-color: white;
                    }
                QDoubleSpinBox QAbstractItemView {
                    selection-background-color: ;
                    }
                    """)

        zoom_layout.addWidget(zoom_label)
        zoom_layout.addWidget(self.zoom_input)
        control_layout.addLayout(zoom_layout)

        # Rotate
        self.rotate_input = QDoubleSpinBox()
        rotate_layout = QHBoxLayout()
        rotate_layout.setSpacing(5)
        rotate_label = QLabel("rotate:")
        rotate_label.setStyleSheet("font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;")
        rotate_label.setMaximumWidth(50)
        self.rotate_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.rotate_input.setFixedWidth(90)
        self.rotate_input.setFixedHeight(30)
        self.rotate_input.setDecimals(2)
        self.rotate_input.setRange(0.0, 360.0)
        self.rotate_input.setSingleStep(0.1)
        self.rotate_input.setStyleSheet("""
                QDoubleSpinBox {
                    background: #2A3240;
                    color: white;
                    font-size: 12px;
                    padding: 6px;
                    border-radius: 5px;
                    border-color: white;
                    }
                QDoubleSpinBox QAbstractItemView {
                    selection-background-color: ;
                    }
                    """)

        rotate_layout.addWidget(rotate_label)
        rotate_layout.addWidget(self.rotate_input)
        control_layout.addLayout(rotate_layout)

        bottom_layout.addLayout(control_layout)

        # Navigasi
        nav_layout = QGridLayout()
        nav_layout.setHorizontalSpacing(2)
        nav_layout.setVerticalSpacing(2)
        up_button = QPushButton()
        up_button.setIcon(get_icon("up"))
        up_button.setIconSize(QSize(30, 30))
        up_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 24px; padding: 10px; border-radius: 4px;")
        down_button = QPushButton()
        down_button.setIcon(get_icon("down"))
        down_button.setIconSize(QSize(30, 30))
        down_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 24px; padding: 4px; border-radius: 4px;")
        left_button = QPushButton()
        left_button.setIcon(get_icon("left"))
        left_button.setIconSize(QSize(30, 30))
        left_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")
        right_button = QPushButton()
        right_button.setIcon(get_icon("right"))
        right_button.setIconSize(QSize(30, 30))
        right_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")
        center_button = QPushButton()
        center_button.setIcon(get_icon("center"))
        center_button.setIconSize(QSize(20,20))
        center_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")

        for button in [up_button, down_button, left_button, right_button, center_button]:
            button.setFixedSize(35, 35)

        center_button.setObjectName("center_button")
        center_button.clicked.connect(self.onclick_anypoint_navigator)
        up_button.setObjectName("up_button")
        up_button.clicked.connect(self.onclick_anypoint_navigator)
        down_button.setObjectName("down_button")
        down_button.clicked.connect(self.onclick_anypoint_navigator)
        left_button.setObjectName("left_button")
        left_button.clicked.connect(self.onclick_anypoint_navigator)
        right_button.setObjectName("right_button")
        right_button.clicked.connect(self.onclick_anypoint_navigator)

        nav_layout.addWidget(up_button, 0, 1)
        nav_layout.addWidget(left_button, 1, 0)
        nav_layout.addWidget(center_button, 1, 1)
        nav_layout.addWidget(right_button, 1, 2)
        nav_layout.addWidget(down_button, 2, 1)

        bottom_layout.addLayout(nav_layout)

        # Tambahkan spacer di kanan bawah
        bottom_layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # Tambahkan layout bawah ke layout utama
        original_layout.addLayout(bottom_layout)
        self.load_initial_values()
        self.alpha_input.valueChanged.connect(self.on_input_changed)
        self.beta_input.valueChanged.connect(self.on_input_changed)
        self.zoom_input.valueChanged.connect(self.on_input_changed)
        self.rotate_input.valueChanged.connect(self.on_input_changed)

        # Tambahkan original container (yang sekarang berisi video dan controls) ke video_layout
        video_layout.addLayout(original_layout)

        # Tambahkan video_layout ke main_layout
        main_layout.addLayout(video_layout)

    def show_context_menu(self, pos):
        # Create context menu
        context_menu = QMenu(self)

        # Add "Save Image As" action to the menu
        save_action = context_menu.addAction("Save Image As")
        save_action.triggered.connect(self.save_image_as)

        # Show the context menu
        context_menu.exec_(self.anypoint_video.mapToGlobal(pos))

    def save_image_as(self):
        # Get the current pixmap (image)
        # pixmap = self.anypoint_video.pixmap()
        anypoint_index = int(self.index)
        view = self.worker.views_config[anypoint_index]
        pixmap = self.worker.create_pixmap_from_map(view)

        if pixmap:
            # Generate filename with current date and time in the format YYYY-MM-DD hh-mm
            current_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
            default_filename = f"image_{current_time}.png"  # Default filename with timestamp

            # Open a file dialog to save the image
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_filename,
                                                       "Images (*.png *.xpm *.jpg *.jpeg)")

            if file_path:
                # Save the pixmap to the selected file path
                pixmap.save(file_path)

    def load_initial_values(self):
        """Memuat nilai alpha dan beta dari JSON dan mengatur input field"""
        cache_file = "cache/views_config.json"

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            print("Error: File cache/views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

            self.views_config = config_data["views_config"]

            if 0 <= self.index < len(config_data["views_config"]):
                # Ambil nilai alpha dan beta dari JSON
                alpha = config_data["views_config"][self.index]["args"][0]
                beta = config_data["views_config"][self.index]["args"][1]
                zoom = config_data["views_config"][self.index]["args"][2]
                rotation_angle = config_data["views_config"][self.index]["rotation_angle"]

                # Perbarui input fields
                self.alpha_input.setValue(alpha)
                self.beta_input.setValue(beta)
                self.zoom_input.setValue(zoom)
                self.rotate_input.setValue(rotation_angle)
            else:
                print(f"Error: Index {self.index} out of range.")

        except json.JSONDecodeError:
            print("Error: File cache/views_config.json tidak valid.")
            self.cache_model.delete_cache()
            self.load_initial_values()

    def on_input_changed(self):
        """Menangani perubahan nilai input field dan memanggil fungsi untuk memperbarui data."""
        if self.is_handling_click:
            # Jangan jalankan update jika sedang menangani klik
            return

        alpha = self.alpha_input.value()
        beta = self.beta_input.value()
        zoom = self.zoom_input.value()
        rotation_angle = self.rotate_input.value()

        # Memanggil fungsi untuk memperbarui JSON dan generate map
        self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle)
        self.load_initial_values()
        # print(f"Updated JSON with alpha={alpha}, beta={beta}, and zoom={zoom}")

    def handle_click_on_video(self, x, y):
        """Mengonversi koordinat klik dari QLabel ke resolusi asli frame sebelum resize, hanya jika klik berada dalam gambar."""
        if self.current_frame is None:
            print("Frame belum tersedia!")
            return

        # Pastikan ukuran asli frame tersedia
        if self.original_frame_width == 0 or self.original_frame_height == 0:
            # print("Ukuran asli frame tidak diketahui!")
            return

        # Ambil nilai zoom dari input field
        zoom = self.zoom_input.value()  # Mengambil nilai zoom dari input field

        # Pastikan klik berada dalam area gambar (bukan padding atau desain lainnya)
        if x < self.x_offset or x > self.x_offset + self.displayed_width_original or \
                y < self.y_offset or y > self.y_offset + self.displayed_width_original:
            # print("Klik berada di luar area gambar!")
            return

        # Hitung rasio skala antara ukuran tampilan dan ukuran asli frame
        scale_x = self.original_frame_width / self.displayed_width_original
        scale_y = self.original_frame_height / self.displayed_height_original

        # Konversi koordinat klik ke pixel asli dalam video
        real_x = int((x - self.x_offset) * scale_x)
        real_y = int((y - self.y_offset) * scale_y)

        # print(f"Klik pada QLabel: X={x}, Y={y} -> Koordinat asli: X={real_x}, Y={real_y}")

        alpha, beta = self.moildev.get_alpha_beta(real_x, real_y)
        if self.views_config is None or not (0 <= self.index < len(self.views_config)):
            print(f"Error: Konfigurasi view dengan index {self.index} tidak ditemukan.")
            return

        # Pilih konfigurasi berdasarkan indeks
        view_config = self.views_config[self.index]

        # Ambil rotation_angle dari konfigurasi
        rotation_angle = view_config["rotation_angle"]

        # print(f"Klik pada QLabel: Alpha={alpha}, Beta={beta}")

        self.is_handling_click = True

        # Perbarui JSON dan generate ulang map hanya untuk indeks tersebut
        self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle)
        # Panggil update_frame untuk menggambar ulang
        # self.update_frame(self.current_frame)
        self.is_handling_click = False

    def update_maps_anypoint(self, maps_data):
        """Menyimpan data mapping (map_x, map_y) dari worker ke dalam self.maps secara real-time."""
        self.maps = maps_data  # Simpan nilai terbaru dari worker

    def update_frame_anypoint(self):
        """Menampilkan frame di QLabel (`anypoint_video`) agar tampil seragam dengan `original_video`."""

        if self.maps is None or len(self.maps) <= self.index - 1:
            print("Maps belum tersedia atau index di luar batas")
            return

        map_x_data, map_y_data = self.maps[self.index - 1]

        # Terapkan transformasi peta (remap) pada current_frame
        if self.current_frame is None:
            print("Current frame belum tersedia")
            return


        processed_frame = cv2.remap(self.current_frame, map_x_data, map_y_data, interpolation=cv2.INTER_LINEAR)

        # Dapatkan ukuran asli frame hasil transformasi
        original_height, original_width = processed_frame.shape[:2]

        # Ukuran QLabel yang sudah didesain
        target_width, target_height = 640, 480

        # Hitung rasio aspek asli dari frame video
        aspect_ratio = original_width / original_height
        target_aspect_ratio = target_width / target_height

        if aspect_ratio > target_aspect_ratio:
            # Jika frame lebih lebar, sesuaikan tinggi
            new_width = target_width
            new_height = int(target_width / aspect_ratio)
        else:
            # Jika frame lebih tinggi, sesuaikan lebar
            new_height = target_height
            new_width = int(target_height * aspect_ratio)

        # Resize frame agar sesuai dengan ukuran QLabel
        resized_frame = cv2.resize(processed_frame, (new_width, new_height), interpolation=cv2.INTER_LINEAR)

        # Convert the frame to RGB format for displaying in QLabel
        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width
        qimage = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888)

        # Convert QImage to QPixmap
        pixmap = QPixmap.fromImage(qimage)

        # Set the fixed size of QLabel
        self.anypoint_video.setFixedSize(target_width, target_height)

        # Scale pixmap to fit QLabel size
        scaled_pixmap = pixmap.scaled(target_width, target_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # Update QLabel with the new pixmap
        self.anypoint_video.setPixmap(scaled_pixmap)

    def update_frame(self, frame):
        """Menampilkan frame di QLabel dengan ukuran tetap 640x480 sesuai desain, dengan klik hanya pada area gambar."""

        if frame is None:
            print("Frame belum tersedia, menunggu data...")
            return

            # Pastikan self.maps sudah valid
        if self.maps is None or len(self.maps) <= self.index - 1:
            print(f"Error: self.maps tidak valid atau indeks {self.index - 1} di luar batas.")
            return

            # Pastikan self.views_config sudah ada dan pilih konfigurasi berdasarkan indeks
        if self.views_config is None or not (0 <= self.index < len(self.views_config)):
            print(f"Error: Konfigurasi view dengan index {self.index} tidak ditemukan.")
            return

        # Pilih konfigurasi berdasarkan indeks
        view_config = self.views_config[self.index]

        # Ambil rotation_angle dari konfigurasi
        rotation_angle = view_config["rotation_angle"]

        self.current_frame = MoilUtils.rotate_image(frame.copy(), rotation_angle)

        # self.current_frame = frame.copy()  # Simpan frame asli untuk referensi

        map_x_data, map_y_data = self.maps[self.index - 1]

        if map_x_data is not None and map_y_data is not None:
            # Gunakan salinan frame asli untuk menggambar polygon baru
            frame_with_polygon = self.current_frame.copy()
            frame_with_polygon = MoilUtils.draw_polygon(frame_with_polygon, map_x_data, map_y_data, is_fov=False)
        else:
            print("Maps belum tersedia atau index di luar batas")
            return

        # Simpan ukuran asli frame sebelum resize
        self.original_frame_width = frame_with_polygon.shape[1]
        self.original_frame_height = frame_with_polygon.shape[0]

        # Ukuran QLabel yang sudah didesain
        target_width, target_height = 320, 240

        # Hitung rasio aspek asli dari frame video
        aspect_ratio = self.original_frame_width / self.original_frame_height
        target_aspect_ratio = target_width / target_height

        if aspect_ratio > target_aspect_ratio:
            # Jika frame lebih lebar, sesuaikan tinggi
            new_width = target_width
            new_height = int(target_width / aspect_ratio)
        else:
            # Jika frame lebih tinggi, sesuaikan lebar
            new_height = target_height
            new_width = int(target_height * aspect_ratio)

        # Resize frame agar sesuai dengan QLabel
        resized_frame = cv2.resize(frame_with_polygon, (new_width, new_height), interpolation=cv2.INTER_LINEAR)

        # Simpan informasi tampilan untuk perhitungan koordinat klik
        self.displayed_width_original = new_width
        self.displayed_height_original = new_height

        # Hitung offset gambar dalam QLabel
        self.x_offset = (target_width - new_width) // 2
        self.y_offset = (target_height - new_height) // 2

        # Konversi frame ke format QImage (RGB)
        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width
        qimage = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888)

        # Konversi ke QPixmap
        pixmap = QPixmap.fromImage(qimage)

        # **Pastikan QLabel tetap menggunakan ukuran 640x480**
        self.original_video.setFixedSize(target_width, target_height)

        # **Tampilkan gambar dalam QLabel dengan scaling agar pas**
        scaled_pixmap = pixmap.scaled(target_width, target_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        # Set gambar ke QLabel
        self.original_video.setPixmap(scaled_pixmap)

    def onclick_anypoint_navigator(self):
        sender_button = self.sender()  # Ambil tombol yang memicu event
        # Ambil nilai zoom dari input field
        zoom = self.zoom_input.value()  # Mengambil nilai zoom dari input field
        if sender_button:
            button_name = sender_button.objectName()  # Dapatkan nama objek
            alpha, beta = self.get_alpha_beta_for_radio_mode(button_name)  # Ambil nilai alpha & beta
            self.is_handling_click = True
            rotation_angle = self.rotate_input.value()
            self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle) # Perbarui JSON dan generate ulang map hanya untuk indeks tersebut
            self.is_handling_click = False

    def update_input_fields_from_controller(self, alpha, beta, zoom, rotation_angle):
        """Memperbarui nilai input field alpha dan beta di UI."""
        self.alpha_input.setValue(alpha)
        self.beta_input.setValue(beta)
        self.zoom_input.setValue(zoom)
        self.rotate_input.setValue(rotation_angle)
        # print(f"UI updated with alpha={alpha} and beta={beta}")


    def get_alpha_beta_for_radio_mode(self, button_name):
        """
        Get alpha and beta angles for Anypoint View in radio mode.

        This method returns the alpha and beta angles based on the button name in radio mode of Anypoint View.

        Arg:
            button_name (str): The name of the button clicked in radio mode.

        Return:
            tuple: A tuple containing the alpha and beta angles.
        """
        alpha, beta = 0, 0
        if button_name == "up_button":
            alpha = 90
        elif button_name == "down_button":
            alpha = 90
            beta = 180
        elif button_name == "center_button":
            beta = 0
        elif button_name == "left_button":
            alpha = 90
            beta = -90
        elif button_name == "right_button":
            alpha = 90
            beta = 90
        return alpha, beta

from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtCore import Qt, Signal

class ClickableLabel(QLabel):
    clicked = Signal(int, int)  # Signal untuk mengirim koordinat (x, y)

    def mousePressEvent(self, event):
        self.clicked.emit(event.x(), event.y())  # Mengirim koordinat klik
