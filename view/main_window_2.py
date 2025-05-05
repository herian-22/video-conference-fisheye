import json
from datetime import datetime

import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QGridLayout, QHBoxLayout, QPushButton, QLabel, QStackedWidget,
    QListWidget,
    QRadioButton, QCheckBox, QComboBox, QScrollArea, QSizePolicy, QMenu, QFileDialog
)
from PySide6.QtCore import Qt, QMetaObject, QSize, QTimer
from config import get_icon
from view.dialog_media import MediaSourceDialog
from controller.virtual_camera_controller import VirtualCameraWorker
from view.loader import CircularLoader
from PySide6.QtGui import QDrag, QPixmap
from PySide6.QtCore import QMimeData, Signal
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QWidget
from view.dialog_camera_settings import CameraSettingsForm 
from view.dialog_panorama_config import PanoramaConfiguration
from view.dialog_resolution_config import ResolutionConfigDialog
from models.cache_model import CacheModel



class DeviceCard(QFrame):
    """Widget untuk setiap perangkat (Card)."""

    moved_up = Signal(str)
    moved_down = Signal(str)
    def __init__(self, name, parent=None, worker=None):
        super().__init__(parent)
        self.cache_model = CacheModel()
        self.worker = worker  # Simpan worker
        self.setObjectName(name)
        self.associated_map = None
        self.setStyleSheet("""
            background-color: #00BFA5;
            border-radius: 4px; 
            padding: 2px;
        """)
        self.setFixedHeight(50)  # Tinggi card yang lebih besar

        # Layout utama
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Baris atas: Label dan tombol
        top_layout = QHBoxLayout()
        top_layout.setSpacing(10)

        # Label perangkat
        self.label = QLabel(name, self)
        self.label.setStyleSheet("font-size: 16px; font-weight: bold;")
        top_layout.addWidget(self.label, alignment=Qt.AlignLeft)

        # Tombol atas, bawah, dan pengaturan
        self.up_button = QPushButton()
        self.up_button.setIcon(get_icon("up_dark"))
        self.up_button.setIconSize(QSize(30, 30)) 
        self.down_button = QPushButton()
        self.down_button.setIconSize(QSize(30, 30)) 
        self.down_button.setIcon(get_icon("down_dark"))
        self.setting_button = QPushButton()
        self.setting_button.setIcon(get_icon("configuration_dark"))

        self.setting_button.clicked.connect(self.show_camera_setting)
        for button in [self.up_button, self.down_button, self.setting_button]:
            button.setFixedSize(40, 30)
            button.setStyleSheet("""
                QPushButton {
                    background-color: white;
                    color: black;
                    font-size: 12px;
                    border-radius: 5px;
                }
                QPushButton:hover {
                    background-color: #eeeeee;
                }
            """)
            top_layout.addWidget(button, alignment=Qt.AlignRight)

        self.up_button.clicked.connect(lambda: self.moved_up.emit(self.objectName()))
        self.down_button.clicked.connect(lambda: self.moved_down.emit(self.objectName()))
        # Tambahkan baris atas ke layout utama
        layout.addLayout(top_layout)

    def mousePressEvent(self, event):
        """Memulai drag ketika mouse ditekan."""
        if event.button() == Qt.LeftButton:
            drag = QDrag(self)
            mime_data = QMimeData()
            mime_data.setText(self.objectName())  # Kirimkan nama card
            drag.setMimeData(mime_data)

            # Tambahkan representasi visual selama drag
            pixmap = QPixmap(self.size())
            self.render(pixmap)
            drag.setPixmap(pixmap)

            drag.exec(Qt.MoveAction)
    
    def show_camera_setting(self):
        """Tampilkan dialog pengaturan kamera dengan nomor card."""
        parent_layout = self.parent().layout()  # Dapatkan layout parent
        if parent_layout:
            index = parent_layout.indexOf(self)  # Dapatkan indeks card ini
            print(f"Card ke-{index + 1} dipilih")  # Debugging

            # Kirim indeks ke CameraSettingsForm
            dialog = CameraSettingsForm(self, (index + 1), self.worker)
            if dialog.exec():
                print("Dialog closed with OK")
            else:
                print("Dialog canceled")

    def set_associated_map(self, map_data):
        """Set map data associated with this card."""
        self.associated_map = map_data
    def set_worker(self, worker):
        """Set map data associated with this card."""
        self.worker = worker

class DeviceListWidget(QWidget):
    """Widget untuk mengelola daftar perangkat."""
    def __init__(self, parent=None, limit=8):
        super().__init__(parent)
        self.worker = None
        self.setAcceptDrops(True)
        self.cards = []
        self.limit = limit

        # Layout utama
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 30, 10)
        self.main_layout.setSpacing(15)

        # Initially, create the device cards based on the initial limit
        self.update_device_list(limit)

        self.main_layout.addStretch()  # Tambahkan stretch di akhir

    def update_device_list(self, limit):
        """Update the number of device cards displayed based on the limit."""

        # First, remove excess cards if the new limit is smaller
        if limit < len(self.cards):
            for card in self.cards[limit:]:
                card.setParent(None)  # Disconnect card from layout
            self.cards = self.cards[:limit]  # Keep only the cards up to the new limit

        # If the new limit is greater than the current number of cards, add more cards
        for i in range(len(self.cards), limit):
            card = DeviceCard(f"VIEW {i + 1}", self, worker=self.worker)
            card.moved_up.connect(self.move_card_up)
            card.moved_down.connect(self.move_card_down)
            self.main_layout.insertWidget(i, card)  # Insert at the correct position
            self.cards.append(card)  # Keep track of the card

        # The layout structure (stretch) should remain unaffected
        self.main_layout.addStretch()

    def reset_device_list(self):
        """Reset the device list to its original order."""
        self.cards.sort(key=lambda card: int(card.objectName().split()[-1]))  # Urutkan berdasarkan nama 'CAM X'
        for card in self.cards:
            self.main_layout.removeWidget(card)
            self.main_layout.insertWidget(self.cards.index(card), card)
        if self.worker and self.worker.maps:
            original_maps = self.worker.maps[:len(self.cards)]
            self.worker.maps = original_maps

    def set_worker(self, worker):
        """Set the worker to access video frames."""
        self.worker = worker
        for i, card in enumerate(self.cards):
            if i < len(worker.maps):
                card.set_associated_map(worker.maps[i])
            card.set_worker(worker)

    def move_card_up(self, card_name):
        self._move_card(card_name, direction=-1)
        self.reset_device_list()

    def move_card_down(self, card_name):
        self._move_card(card_name, direction=1)
        self.reset_device_list()

    def _move_card(self, card_name, direction):
        current_index = next((i for i, card in enumerate(self.cards) if card.objectName() == card_name), None)
        if current_index is None:
            return
        new_index = current_index + direction
        if 0 <= new_index < len(self.cards):
            self.cards[current_index], self.cards[new_index] = self.cards[new_index], self.cards[current_index]
            self.main_layout.insertWidget(new_index, self.cards[new_index])
            if self.worker:
                self.worker.maps[current_index], self.worker.maps[new_index] = \
                    self.worker.maps[new_index], self.worker.maps[current_index]
                self.update_json_order(current_index + 1, new_index + 1)
        self.reset_device_list()

    def dragEnterEvent(self, event):
        """Handle ketika drag memasuki widget."""
        event.accept()

    def dropEvent(self, event):
        """Handle ketika drop terjadi."""
        source_name = event.mimeData().text()
        source_widget = self.findChild(QFrame, source_name)

        if source_widget:
            # Hapus widget dari layout sementara
            self.main_layout.removeWidget(source_widget)
            pos = event.position().toPoint()

            # Tentukan indeks baru berdasarkan posisi drop
            new_index = None
            for i in range(self.main_layout.count() - 1):  # Jangan hitung stretch
                widget = self.main_layout.itemAt(i).widget()
                if widget and widget.geometry().contains(pos):
                    new_index = i
                    break

            # Jika tidak ada posisi ditemukan, tambahkan di akhir
            if new_index is None:
                new_index = self.main_layout.count() - 1  # Posisi sebelum stretch

            # Cari indeks lama widget yang di-drag
            old_index = self.cards.index(source_widget)

            # Perbarui urutan `cards`
            self.cards.pop(old_index)
            self.cards.insert(new_index, source_widget)

            # Tambahkan kembali widget pada posisi baru
            self.main_layout.insertWidget(new_index, source_widget)

            # Sinkronkan urutan dengan `worker.maps`
            if self.worker:
                map_data = self.worker.maps.pop(old_index)
                self.worker.maps.insert(new_index, map_data)

                # Perbarui urutan JSON
                self.update_json_order(old_index+1, new_index+1)

            event.accept()
        self.reset_device_list()

    def update_json_order(self, old_index, new_index):
        """Perbarui urutan dalam JSON setelah drop."""
        json_file = "cache/views_config.json"

        try:
            # Load JSON dari file
            with open(json_file, "r") as file:
                config_data = json.load(file)

            # Perbarui urutan dalam views_config
            views_config = config_data["views_config"]
            moved_item = views_config.pop(old_index)
            views_config.insert(new_index, moved_item)

            # Simpan kembali ke file JSON
            with open(json_file, "w") as file:
                json.dump(config_data, file, indent=4)

        except Exception as e:
            print(f"Error updating JSON: {e}")

class Ui_MainWindow2(QMainWindow):
    def setupUi(self, MainWindow, controller):
        self.controller = controller
        self.cache_model = CacheModel()
        # Inisialisasi loader
        self.loader = CircularLoader(self)
        self.loader.hide()  # Sembunyikan loader awalnya
        
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1440, 768)
        MainWindow.setWindowIcon(get_icon("moil"))
        MainWindow.setWindowTitle("Fisheye Video Conference System")
        # MainWindow.setStyleSheet("background-color:#2E3B4E")

        MainWindow.showMaximized()

        # Central Widget
        central_widget = QWidget()
        MainWindow.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top Layout
        top_layout = QHBoxLayout()
        main_layout.addLayout(top_layout)

        # Device List Area
        self.device_list_pages = QStackedWidget()
        # self.device_list_pages.setStyleSheet("background-color: #1F2A3C;")
        top_layout.addWidget(self.device_list_pages)

        # Device List Area
        self.device_list_pages = QStackedWidget()

        # self.device_list_pages.setStyleSheet("background-color: #1F2A3C;")
        top_layout.addWidget(self.device_list_pages)

        self.page_device_list = QWidget()
        self.page_device_list.setFixedWidth(300)
        device_list_layout = QVBoxLayout(self.page_device_list)
        device_list_layout.setContentsMargins(10, 10, 10, 10)

        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(15)

        # buttons layout
        buttons_layout = QGridLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(10)
        buttons_layout.setColumnStretch(0, 1)
        buttons_layout.setColumnStretch(1, 1)
        buttons_layout.setColumnMinimumWidth(0, 100)
        buttons_layout.setColumnMinimumWidth(1, 100)

        button_size_policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        button_size_policy.setHorizontalStretch(1)
        button_size_policy.setVerticalStretch(0)

        button_style = """
            QPushButton {
                background-color: #00BFA5; 
                color: white; 
                font-size: 16px;
                border-radius: 8px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #00735C;
            }
        """

        # create button function
        # def create_button(text):
        #     btn = QPushButton(text)
        #     btn.setSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)
        #     btn.setStyleSheet(button_style)
        #     btn.setMinimumSize(180, 40)
        #     return btn


        # Section 1: Feature label
        feature_label = QLabel("Feature")
        feature_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        sidebar_layout.addWidget(feature_label)
        sidebar_layout.addLayout(buttons_layout)

        # Section 2: Identify Camera (Toggle ON/OFF)
        self.identify_camera_button = QPushButton("Identify Camera OFF")
        self.identify_camera_button.setSizePolicy(button_size_policy)
        self.identify_camera_button.setStyleSheet(button_style)
        self.identify_camera_button.setIcon(get_icon("identify"))
        self.identify_camera_button.setMinimumSize(120, 30)
        self.identify_camera_button.clicked.connect(lambda: self.toggle_identify_camera())
        sidebar_layout.addWidget(self.identify_camera_button)
        # buttons_layout.addWidget(self.identify_camera_button, 0, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        # Section 3: Camera Upside/Downside (Toggle)
        self.camera_orientation_button = QPushButton()
        self.camera_orientation_button.setSizePolicy(button_size_policy)
        self.camera_orientation_button.setStyleSheet(button_style)
        self.camera_orientation_button.setIcon(get_icon("fisheyecam"))
        self.camera_orientation_button.setMinimumSize(120, 30)
        # Call default_toggle_buttons_placement to set the initial state from cache
        self.default_toggle_buttons_placement()
        sidebar_layout.addWidget(self.camera_orientation_button)
        # buttons_layout.addWidget(self.camera_orientation_button, 1, 0, alignment=Qt.AlignmentFlag.AlignLeft)

        # Section 4: Panorama Config button
        self.panorama_button = QPushButton("Panorama Config")
        self.panorama_button.setSizePolicy(button_size_policy)
        self.panorama_button.setStyleSheet(button_style)
        self.panorama_button.setIcon(get_icon("panorama"))
        self.panorama_button.setMinimumSize(110, 30)
        self.panorama_button.clicked.connect(self.show_panorama_config)
        sidebar_layout.addWidget(self.panorama_button)
        # buttons_layout.addWidget(self.panorama_button, 0, 1, alignment=Qt.AlignmentFlag.AlignLeft)

        # resolution button
        self.resolution_button = QPushButton("Resolution Config")
        self.resolution_button.setSizePolicy(button_size_policy)
        self.resolution_button.setStyleSheet(button_style)
        self.resolution_button.setIcon(get_icon("resolution"))
        self.resolution_button.setMinimumSize(110, 30)
        self.resolution_button.clicked.connect(self.show_resolution_config)
        sidebar_layout.addWidget(self.resolution_button)
        # buttons_layout.addWidget(self.resolution_button, 1, 1, alignment=Qt.AlignmentFlag.AlignLeft)

        # Section 5: view list label
        view_list_label = QLabel("View List")
        view_list_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        sidebar_layout.addWidget(view_list_label)

        # Tambahkan sidebar layout ke device_list_layout
        device_list_layout.addLayout(sidebar_layout)

        # Tambahkan Placement_layout ke device_list_layout
        # device_list_layout.addLayout(placement_layout)



        # Tambahkan QScrollArea
        scroll_area = QScrollArea()
        # scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)  # Nonaktifkan slider horizontal
        scroll_area.setStyleSheet("border: none;")

        # Buat DeviceListWidget dan tambahkan ke QScrollArea
        self.device_list_widget = DeviceListWidget()
        scroll_area.setWidget(self.device_list_widget)

        # Tambahkan QScrollArea ke layout
        device_list_layout.addWidget(scroll_area)

        # Tetapkan layout ke page
        self.page_device_list.setLayout(device_list_layout)
        self.device_list_pages.addWidget(self.page_device_list)

        self.add_device_button = QPushButton("Add Device")
        self.add_device_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        )
        self.page_device_list.setLayout(device_list_layout)
        self.device_list_pages.addWidget(self.page_device_list)

        # Main Content Area
        self.main_area = QWidget()
        self.main_area.setStyleSheet("background-color: #1C1C1C;")
        main_area_layout = QVBoxLayout(self.main_area)

        self.video_label = QLabel("Waiting for video...")
        self.video_label.setPixmap(get_icon("moil").pixmap(200, 200))
        self.video_label.setStyleSheet("color: white; font-size: 18px;")
        self.video_label.setAlignment(Qt.AlignCenter)

        # Add context menu to video_label
        self.video_label.setContextMenuPolicy(Qt.CustomContextMenu)
        self.video_label.customContextMenuRequested.connect(self.show_video_context_menu)

        main_area_layout.addWidget(self.video_label)

        top_layout.addWidget(self.main_area)
        top_layout.setStretchFactor(self.main_area, 1)

        # Bottom Bar
        self.bottom_bar = QWidget()
        self.bottom_bar.setFixedHeight(50)
        # self.bottom_bar.setStyleSheet("background-color: #2E3B4E;")
        bottom_bar_layout = QHBoxLayout(self.bottom_bar)
        bottom_bar_layout.setContentsMargins(10, 0, 10, 0)

        self.add_device_button = QPushButton()
        self.add_device_button.setIcon(get_icon("open"))
        self.add_device_button.setIconSize(QSize(20,20))
        self.add_device_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;")
        self.add_device_button.clicked.connect(self.show_add_device_dialog)
        bottom_bar_layout.addWidget(self.add_device_button)
        
        # Play Button
        play_button = QPushButton()
        play_button.setIcon(get_icon("start"))
        play_button.setIconSize(QSize(20,20))
        play_button.setStyleSheet("background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(play_button)

        # Original View Button
        original_button = QPushButton(" ORIGINAL MODE")
        original_button.setIcon(get_icon("original"))
        original_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(original_button)
        original_button.clicked.connect(lambda: self.set_view_mode(None))

        # Panorama View Button
        panorama_button = QPushButton(" DISCUSSION MODE")
        panorama_button.setIcon(get_icon("discussion2"))
        panorama_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(panorama_button)
        panorama_button.clicked.connect(lambda: self.set_view_mode("discussion_mode"))

        # Gallery View Button
        gallery_view_button = QPushButton(" GLOBAL MODE")
        gallery_view_button.setIcon(get_icon("global"))
        gallery_view_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(gallery_view_button)
        gallery_view_button.clicked.connect(lambda: self.set_view_mode("global_mode"))

        speaker_view_button = QPushButton(" PATROL MODE")
        speaker_view_button.setIcon(get_icon("patrol"))
        speaker_view_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(speaker_view_button)
        speaker_view_button.clicked.connect(lambda: self.set_view_mode("patrol_mode"))

        presentation_view_button = QPushButton(" PRESENTATION")
        presentation_view_button.setIcon(get_icon("presentation"))  # Set ikon
        
        # presentation_view_button.setIconSize(QSize(32, 32))
        presentation_view_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(presentation_view_button)
        presentation_view_button.clicked.connect(lambda: self.set_view_mode("presentation_mode"))

        # remove panorama button
        self.remove_panorama_button = QPushButton(" Show Panorama")
        self.remove_panorama_button.setIcon(get_icon("invisible"))
        self.remove_panorama_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(self.remove_panorama_button)
        self.remove_panorama_button.clicked.connect(lambda: self.set_panorama_show())

        # Inisialisasi tombol panorama untuk menyembunyikannya pada awalnya
        self.remove_panorama_button.hide()


        bottom_bar_layout.addStretch()

        # Label and Dropdown for "Limit Person"
        limit_layout = QHBoxLayout()

        limit_label = QLabel("Limit Person:")
        limit_label.setStyleSheet("color: white; font-size: 12px;")
        limit_layout.addWidget(limit_label)

        self.limit_dropdown = QComboBox()
        self.limit_dropdown.addItems([str(i) for i in range(2, 9)])  # Add values 2-8
        self.limit_dropdown.setFixedWidth(50)
        limit_layout.addWidget(self.limit_dropdown)
        self.limit_dropdown.currentTextChanged.connect(lambda: self.set_limit_anypoint_view())
        bottom_bar_layout.addLayout(limit_layout)
        
        # config button
        self.device_list_pages.hide()
        self.config_button = QPushButton("Config")
        self.config_button.setIcon(get_icon("configuration"))
        self.config_button.setStyleSheet( "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(self.config_button)
        self.config_button.clicked.connect(self.toggle_device_list)

        # config button
        self.ai_tracking = QPushButton("AI Tracking (OFF)")
        self.ai_tracking.setStyleSheet(
            "background-color: red; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(self.ai_tracking)
        self.ai_tracking.clicked.connect(self.set_status_ai_tracking)

        # record_button = QPushButton("Record")
        # record_button.setStyleSheet(
        #     "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        # )
        # bottom_bar_layout.addWidget(record_button)

        # bottom_bar_layout.addStretch()

        # ai_tracking_button = QPushButton("AI Tracking")
        # ai_tracking_button.setStyleSheet("color: white; background: none;")
        # bottom_bar_layout.addWidget(ai_tracking_button)

        # lock_and_zoom_button = QPushButton("Lock and Zoom")
        # lock_and_zoom_button.setStyleSheet("color: white; background: none;")
        # bottom_bar_layout.addWidget(lock_and_zoom_button)

        main_layout.addWidget(self.bottom_bar)

    def show_video_context_menu(self, pos):
        # Create context menu
        context_menu = QMenu(self)

        # Add "Save Image As" action to the menu
        save_action = context_menu.addAction("Save Image As")
        save_action.triggered.connect(self.save_video_image_as)

        # Show the context menu
        context_menu.exec_(self.video_label.mapToGlobal(pos))

    def save_video_image_as(self):
        # Get the current pixmap (image) from video_label
        pixmap = self.video_label.pixmap()

        if pixmap:
            # Generate filename with current date, time, seconds, and milliseconds in the format: YYYY-MM-DD HH-MM-SS-SSS
            current_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
            default_filename = f"video_image_{current_time}.png"  # Default filename with timestamp

            # Open a file dialog to save the image
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_filename,
                                                       "Images (*.png *.xpm *.jpg *.jpeg)")

            if file_path:
                # Save the pixmap to the selected file path without any scaling (original resolution)
                pixmap.save(file_path)

    def toggle_identify_camera(self):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            print("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_identify_show_value()
        if check:
            self.identify_camera_button.setText("Identify Camera OFF")
            self.identify_camera_button.setStyleSheet(
                "background-color: red; color: white; font-size: 16px; font-weight : 600; border-radius: 8px;")
            self.worker.change_identify_show(False)
        else:
            self.identify_camera_button.setText("Identify Camera ON")
            self.identify_camera_button.setStyleSheet(
                "background-color: green; color: white; font-size: 16px; font-weight : 600; border-radius: 8px;")
            self.worker.change_identify_show(True)

    def default_toggle_buttons_placement(self):
        cache_path = "cache/views_config.json"
        # Baca file JSON
        try:
            with open(cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            print("❌ File cache tidak ditemukan!")
            return None
        except json.JSONDecodeError:
            print("❌ File cache memiliki format JSON yang tidak valid!")
            return None

        # Ambil nilai placement_camera jika tersedia
        placement_camera = data.get("placement_camera")

        if placement_camera is None:
            print("⚠️ Tidak ada nilai 'placement_camera' dalam file cache!")
            return None

        # Panggil fungsi toggle_buttons_placement dengan nilai yang ditemukan
        self.toggle_buttons_placement(placement_camera)

    def toggle_buttons_placement(self, selected):
        # Remove the previous connection to avoid multiple signals being connected
        self.camera_orientation_button.clicked.disconnect()

        # Update the button text and connect to the appropriate handler
        if selected == "UP":
            self.camera_orientation_button.setText("Flip Camera Downside")
            self.camera_orientation_button.clicked.connect(lambda: self.toggle_buttons_placement("DOWN"))
        elif selected == "DOWN":
            self.camera_orientation_button.setText("Flip Camera Upside")
            self.camera_orientation_button.clicked.connect(lambda: self.toggle_buttons_placement("UP"))

        # Ensure the worker is running before changing the mode
        if hasattr(self, 'worker') and self.worker.isRunning():
            # Pass the selected value to the worker
            self.worker.switch_status_placement_camera(selected)
        else:
            print("Worker is not running. Start the worker before changing the mode.")

    def show_panorama_config(self):
        """Show the panorama configuration dialog"""
        dialog = PanoramaConfiguration(self)
        if dialog.exec():
            values = dialog.get_values()
            print("Panorama configuration values:", values)
            # Di sini Anda bisa menambahkan logika untuk memproses nilai-nilai yang diinput
            if hasattr(self, 'worker') and self.worker.isRunning():
                # Contoh: mengirim nilai ke worker
                self.worker.update_panorama_config(
                    alpha=values['alpha'],
                    beta=values['beta'],
                    top=values['top'],
                    bottom=values['btm'],
                    left=values['left'],
                    right=values['right']
                )
    
    def show_resolution_config(self):
        dialog = ResolutionConfigDialog(self, self.worker)
        selected_res = dialog.get_selected_resolution()
        
        if selected_res:
            print(f"Selected resolution: {selected_res}")

    def set_status_ai_tracking(self):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            print("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_status_face_tracker()
        # Perbarui teks tombol sesuai status get_status_face_tracker
        if check:
            self.ai_tracking.setText("AI Tracking (OFF)")

            self.ai_tracking.setStyleSheet(
                "background-color: red; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
            self.worker.switch_status_face_tracker(False)
        else:
            self.ai_tracking.setText("AI Tracking (ON)")
            self.ai_tracking.setStyleSheet(
                "background-color: green; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
            self.worker.switch_status_face_tracker(True)

    def switch_page(self, index):
        self.device_list_pages.setCurrentIndex(index)

    def toggle_device_list(self):
        if self.device_list_pages.isVisible():
            self.device_list_pages.hide()
        else:
            self.device_list_pages.show()

    def show_add_device_dialog(self):
        # Stop the worker thread if it is running
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait()  # Ensure the thread is fully stopped before proceeding
        dialog = MediaSourceDialog(self.controller, self)
        if dialog.exec():  # If dialog is accepted
            # values = dialog.get_values()
            # print(values)
            selected_values = dialog.get_selected_values()
            self.controller.set_selected_values(
                # selected_values["camera_parameter"],
                selected_values["device_index"]
            )
            device = selected_values["device_index"]
            try:
                self.start_virtual_camera(device)
            except Exception as e:
                self.cache_model.delete_cache()
                print(f"Error starting virtual camera: {e}")
        else:
            print("Dialog cancelled")

    # def start_virtual_camera(self, camera_parameter, device):
    def start_virtual_camera(self, device):
        """Start the virtual camera worker."""
        self.worker = VirtualCameraWorker(device, None)

        self.device_list_widget.set_worker(self.worker)
        # Reset device list to default order
        self.device_list_widget.reset_device_list()
        # self.worker = VirtualCameraWorker(camera_parameter, device, None)
        self.worker.frame_processed.connect(self.update_video_label)
        self.worker.error_signal.connect(self.handle_error)
        self.worker.start()

    def update_video_label(self, pixmap):
        """Update the QLabel with the processed frame."""
        self.video_label.setPixmap(pixmap)

    def handle_error(self, error_message):
        """Handle errors emitted from the worker."""
        print(f"Error: {error_message}")

    def closeEvent(self, event):
        """Ensure the worker thread stops when the application closes."""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.stop()
        event.accept()

    def set_view_mode(self, view_mode):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            print("Worker is not running. Start the worker before changing the view mode.")
            return self.show_add_device_dialog()

        # Tampilkan loader
        # self.loader.show()
        # self.loader.move(self.geometry().center() - self.loader.rect().center())  # Tempatkan di tengah
        self.complete_mode_change(view_mode)
        # Simulasikan proses panjang
        # QTimer.singleShot(2000, lambda: self.complete_mode_change(view_mode))  # Simulasi proses 2 detik

    def complete_mode_change(self, view_mode):
        """Complete the mode change process and hide the loader."""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.set_view_mode(view_mode)

        # Sembunyikan atau tampilkan tombol panorama sesuai mode
        if view_mode == "discussion_mode":
            self.remove_panorama_button.show()  # Tampilkan tombol
        else:
            self.remove_panorama_button.hide()  # Sembunyikan tombol
        # Sembunyikan loader setelah proses selesai
        self.loader.hide()
        # Sembunyikan loader setelah proses selesai
        self.loader.hide()

    def set_panorama_show(self):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            print("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_panorama_show_value()
        # Perbarui teks tombol sesuai status panorama
        if check:
            self.remove_panorama_button.setText("Remove Panorama")
            self.remove_panorama_button.setIcon(get_icon("invisible"))

            self.remove_panorama_button.setStyleSheet(
                "background-color: red; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
            self.worker.change_panorama_show(False)
        else:
            self.remove_panorama_button.setText("Show Panorama")
            self.remove_panorama_button.setIcon(get_icon("visible"))
            self.remove_panorama_button.setStyleSheet(
                "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
            self.worker.change_panorama_show(True)
        

    def set_limit_anypoint_view(self):
        new_limit = int(self.limit_dropdown.currentText())
        self.device_list_widget.update_device_list(new_limit)
        self.worker.change_limit_anypoint_show(new_limit)
        print(f"Limit changed to: {self.limit_dropdown.currentText()}")

    def draw_polygon(image, mapX, mapY, is_fov=False):
        """
        Return image with a drawn polygon indicating the remapped area given an anypoint map pair.

        Args:
            image: input image
            map_x: anypoint mapX
            map_y: anypoint mapY

        Returns:
            image with a polygon

        - Example:

        .. code-block:: python

            img = mutils.read_image('sample_image.jpg')
            c_type = mutils.select_type_camera()
            m_instance = mutils.connect_to_moildev(type_camera=c_type)
            mx, my = m_instance.maps_anypoint(0, -90, 4)
            img = mutils.draw_polygon(img, mx, my)

        """
        hi, wi = image.shape[:2]
        x1, y1, x2, y2, x3, y3, x4, y4 = [], [], [], [], [], [], [], []

        for x in range(wi):
            if x < len(mapX[0]) and mapX[0, x] != 0 and mapY[0, x] != 0:
                x1.append(mapX[0, x])
                y1.append(mapY[0, x])

            if x < len(mapX[0]) and mapY[-1, x] != 0 and mapX[-1, x] != 0:
                x3.append(mapX[-1, x])
                y3.append(mapY[-1, x])

        for y in range(hi):
            if y < len(mapX[:, 0]) and mapY[y, 0] != 0 and mapX[y, 0] != 0:
                x2.append(mapX[y, 0])
                y2.append(mapY[y, 0])

            if y < len(mapX[:, 0]) and mapX[y, -1] != 0 and mapY[y, -1] != 0:
                x4.append(mapX[y, -1])
                y4.append(mapY[y, -1])

        if is_fov:
            r = np.array([x3, y3])
            points3 = r.T.reshape((-1, 1, 2))

            # Draw polyline on original image
            cv2.polylines(image, np.int32([points3]), False, (0, 255, 0), 10)
            return image

        else:
            p = np.array([x1, y1])
            q = np.array([x2, y2])
            r = np.array([x3, y3])
            s = np.array([x4, y4])
            points = p.T.reshape((-1, 1, 2))
            points2 = q.T.reshape((-1, 1, 2))
            points3 = r.T.reshape((-1, 1, 2))
            points4 = s.T.reshape((-1, 1, 2))

            # Draw polyline on original image
            if wi > 1944:
                line = 10

            elif 1300 <= wi <= 1944:
                line = 6

            elif 800 <= wi < 1300:
                line = 3

            else:
                line = 5

            cv2.polylines(image, np.int32([points]), False, (0, 0, 255), line)
            cv2.polylines(image, np.int32([points2]), False, (255, 0, 0), line)
            cv2.polylines(image, np.int32([points3]), False, (0, 255, 0), line)
            cv2.polylines(image, np.int32([points4]), False, (0, 255, 0), line)
            return image