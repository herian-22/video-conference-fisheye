import json
import shutil
import sys
import subprocess

from controller.dialog_media_controller import MediaDialogController
from models.GenerateMapsThread import GenerateMapsThread
from models.cache_model import get_cache_dir, get_record_dir
import os
import cv2
import numpy as np
from PySide6.QtGui import QFont, QShortcut, QKeySequence
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QGridLayout, QStackedWidget, QComboBox, QScrollArea, QMenu, QFileDialog, QSlider,
    QDialog, QProgressBar, QMessageBox, QToolBar, QSizePolicy
)
from PySide6.QtCore import Qt, QSize, QTimer, QRect, QProcess
from config import get_icon
from styles import StyleManager
from models.dialog_media_model import DialogMediaModel
from view.InteractiveVideoLabel import InteractiveVideoLabel
from view.dialog_information_each_view import CameraInformationDialogEachView
from view.dialog_media2 import MediaSourceDialog2
from controller.virtual_camera_controller import VirtualCameraWorker
from PySide6.QtGui import QDrag, QPixmap, QTransform, QIcon
from PySide6.QtCore import QMimeData, Signal
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QWidget
from view.dialog_camera_settings import CameraSettingsForm
from view.dialog_transformation import DialogTransformation
from view.dialog_panorama_config import PanoramaConfiguration
from view.dialog_resolution_config import ResolutionConfigDialog
from view.dialog_camera_information import CameraInformationDialog
from view.dialog_root_password import RootPasswordDialog
from view.dialog_video_list import VideoListDialog
from models.cache_model import CacheModel
from models.config_cache_model import ConfigCacheModel
import datetime
import logging
import platform
from functools import partial
from view.window_original_view import show_window_original_view
import json
import sys
import os

from PySide6.QtCore import QProcess, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
from models.cache_model import CacheModel
from controller.logging_config import setup_logging
from models.config_cache_model import ConfigCacheModel
from styles import apply_theme
from screeninfo import get_monitors
from models.cache_model import get_cache_dir

logger = logging.getLogger(__name__)


class DeviceListWidget(QWidget):
    moved_up = Signal(str)
    moved_down = Signal(str)

    def __init__(self, parent=None, limit=2):
        super().__init__(parent)
        self.worker = None
        self.limit = limit
        self.setAcceptDrops(True)
        self.cards = []

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 30, 10)
        self.main_layout.setSpacing(15)

        self.update_device_list(limit)
        self.main_layout.addStretch()

    class DeviceCard(QFrame):
        moved_up = Signal(str)
        moved_down = Signal(str)

        def __init__(self, name, parent=None, worker=None):
            super().__init__(parent)
            self.worker = worker
            self.index = -1
            self.pause_view = None
            self.view_config = None
            self.associated_map = None
            
            # Initialize UI
            self.setup_ui(name)
            
        def setup_ui(self, name):
            """Setup the card UI components and layout"""
            self.setObjectName(name)
            self.setFixedSize(260, 45)
            
            # Main styling
            self.setStyleSheet("""
                DeviceCard {
                    background-color: #00BFA5;
                    border-radius: 4px;
                    padding: 5px;
                }
                QLabel {
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
            
            # Main layout
            main_layout = QVBoxLayout(self)
            main_layout.setContentsMargins(5, 5, 5, 5)
            main_layout.setSpacing(5)
            
            # Top row layout (label + buttons)
            top_layout = QHBoxLayout()
            top_layout.setContentsMargins(0, 0, 0, 0)
            top_layout.setSpacing(5)
            
            # Label
            self.label = QLabel(name)
            top_layout.addWidget(self.label)
            top_layout.addStretch()
            
            # Buttons
            self.setup_buttons(top_layout)
            
            main_layout.addLayout(top_layout)
            
        def setup_buttons(self, layout):
            """Initialize and setup all buttons"""
            # Create buttons
            self.up_button = self.create_button(
                icon="up_dark", 
                tooltip="Set Card Move Up",
                icon_size=QSize(22, 22)
            )
            
            self.down_button = self.create_button(
                icon="down_dark", 
                tooltip="Set Card Move Down",
                icon_size=QSize(22, 22)
            )
            
            self.setting_button = self.create_button(
                icon="configuration_dark", 
                tooltip="Camera Settings",
                icon_size=QSize(16, 16),
                callback=self.show_camera_setting
            )
            
            self.play_button = self.create_button(
                icon="play_dark",  # Will be updated in toggle_play
                tooltip="Play View",
                icon_size=QSize(18, 18),
                callback=self.toggle_play
            )
            
            # Add buttons to layout
            for button in [self.play_button, self.up_button, self.down_button, self.setting_button]:
                button.setFixedSize(30, 25)  # Smaller buttons
                layout.addWidget(button)
                
            # Connect signals
            self.up_button.clicked.connect(lambda: self.moved_up.emit(self.objectName()))
            self.down_button.clicked.connect(lambda: self.moved_down.emit(self.objectName()))
            
        def create_button(self, icon, tooltip, icon_size, callback=None):
            """Helper method to create consistent buttons"""
            button = QPushButton()
            button.setIcon(get_icon(icon))
            button.setIconSize(icon_size)
            button.setToolTip(tooltip)
            button.setStyleSheet(StyleManager.SIDEBAR_CARD_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE)
            
            if callback:
                button.clicked.connect(callback)
                
            return button

        def mousePressEvent(self, event):
            if event.button() == Qt.LeftButton:
                drag = QDrag(self)
                mime_data = QMimeData()
                mime_data.setText(self.objectName())
                drag.setMimeData(mime_data)

                pixmap = QPixmap(self.size())
                self.render(pixmap)
                drag.setPixmap(pixmap)

                drag.exec(Qt.MoveAction)

        def show_camera_setting(self):
            parent_layout = self.parent().layout()
            if parent_layout:
                index = parent_layout.indexOf(self)
                logger.info(f"Card ke-{index + 1} dipilih")
                dialog = CameraSettingsForm(self, (index + 1), self.worker)
                old_virtual_status = self.worker.virtual_status
                self.worker.virtual_status = False
                if dialog.exec():
                    logger.info("Dialog closed with OK")
                    self.worker.virtual_status = old_virtual_status
                else:
                    logger.info("Dialog canceled")
                    self.worker.virtual_status = old_virtual_status

        def set_associated_map(self, map_data):
            self.associated_map = map_data

        def set_worker_and_index(self, worker, index):
            """Set the worker, index, and initial state for the play/pause button."""
            self.worker = worker
            self.index = index + 1

            if self.worker:
                self.play_button.setEnabled(True)
                # Read initial config from the worker
                self.view_config = self.worker.views_config[self.index]
                initial_pause_state = self.view_config.get("pause_view", True)
                self.set_pause_state(initial_pause_state)  # Set initial state based on worker config
            else:
                self.play_button.setEnabled(False)

        def set_pause_state(self, is_paused):
            self.pause_view = is_paused
            self.update_play_button_icon()

        def update_play_button_icon(self):
            if self.pause_view:
                self.play_button.setIcon(get_icon("play_dark"))
                self.play_button.setToolTip("Play View")
            else:
                self.play_button.setIcon(get_icon("pause_dark"))
                self.play_button.setToolTip("Pause View")

        def toggle_play(self):
            if self.worker is None or self.index == -1:
                return

            # Toggle the state of pause_view
            new_state = not self.pause_view
            self.set_pause_state(new_state)
            self.pause_resume_specific_view(self.index, status=new_state) 

        def pause_resume_specific_view(self, index_view, status=False):
            self.worker.update_json_pause_resume_view(index_view, status)

    def _on_view_state_changed(self, index, new_status):
        if 0 <= index <= len(self.cards):
            # Perintahkan kartu yang benar untuk memperbarui state-nya
            self.cards[index - 1].set_pause_state(new_status)

    def update_device_list(self, limit, reset_all=False):
        if reset_all:
            for card in self.cards:
                self.main_layout.removeWidget(card)
                card.setParent(None)
            self.cards = []
        # Remove excess cards if limit is reduced
        if limit < len(self.cards):
            for card in self.cards[limit:]:
                self.main_layout.removeWidget(card)
                card.setParent(None)
            self.cards = self.cards[:limit]

        # Add new cards if limit is increased
        for i in range(len(self.cards), limit):
            card = self.DeviceCard(f"VIEW {i + 1}", self, self.worker)
            card.label.setStyleSheet("""
                QLabel {
                    background: transparent;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
            card.moved_up.connect(self.move_card_up)
            card.moved_down.connect(self.move_card_down)
            self.main_layout.insertWidget(i, card)
            self.cards.append(card)

        # Update pause/play button for all cards
        for i, card in enumerate(self.cards):
            if self.worker:
                card.set_worker_and_index(self.worker, i)  # Ensure the button reflects the correct state

        # Remove old stretches and add one at the end
        while self.main_layout.count() > len(self.cards):
            item = self.main_layout.itemAt(len(self.cards))
            if item.spacerItem():
                self.main_layout.removeItem(item)
            else:
                break
        self.main_layout.addStretch()

    def set_worker(self, worker):
        self.worker = worker
        self.worker.view_state_changed.connect(self._on_view_state_changed)
        for i, card in enumerate(self.cards):
            if i < len(worker.maps):
                card.set_associated_map(worker.maps[i])
            card.set_worker_and_index(worker, i)

    def reset_device_list(self):
        for card in self.cards:
            self.main_layout.removeWidget(card)
        for i, card in enumerate(self.cards):
            self.main_layout.insertWidget(i, card)
        self.main_layout.addStretch()

    def move_card_up(self, card_name):
        self._move_card(card_name, direction=-1)

    def move_card_down(self, card_name):
        self._move_card(card_name, direction=1)

    def _move_card(self, card_name, direction):
        current_index = next((i for i, c in enumerate(self.cards) if c.objectName() == card_name), None)
        if current_index is None:
            return
        new_index = current_index + direction
        if 0 <= new_index < len(self.cards):
            self.cards[current_index], self.cards[new_index] = self.cards[new_index], self.cards[current_index]
            if self.worker:
                self.worker.maps[current_index], self.worker.maps[new_index] = self.worker.maps[new_index], self.worker.maps[current_index]
                self.worker.swap_cache_and_files_images(current_index + 1, new_index + 1)
                self.update_json_order(current_index+1, new_index+1)
                self.worker.reload_views_config()
            self.update_device_list(len(self.cards), reset_all=True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        source_name = event.mimeData().text()
        source_widget = self.findChild(self.DeviceCard, source_name)

        if source_widget and source_widget in self.cards:
            pos = event.position().toPoint()
            new_index = None
            for i in range(len(self.cards)):
                widget = self.cards[i]
                if pos.y() < widget.geometry().center().y():
                    new_index = i
                    break
            if new_index is None:
                new_index = len(self.cards) - 1

            old_index = self.cards.index(source_widget)
            if new_index != old_index:
                self.cards.pop(old_index)
                self.cards.insert(new_index, source_widget)
                if self.worker:
                    self.worker.maps[old_index], self.worker.maps[new_index] = \
                        self.worker.maps[new_index], self.worker.maps[old_index]
                    self.worker.swap_cache_and_files_images(old_index + 1, new_index + 1)
                    self.update_json_order(old_index + 1, new_index + 1)
                    self.worker.reload_views_config()
                self.update_device_list(len(self.cards), reset_all=True)

            event.accept()
        else:
            event.ignore()

    def update_json_order(self, old_index, new_index):
        cache_dir = self.worker.get_cache_dir_for_frame()
        json_file = os.path.join(cache_dir, "views_config.json")
        try:
            with open(json_file, "r") as file:
                config_data = json.load(file)
            views_config = config_data.get("views_config", [])

            # Ensure the indices are valid
            if 0 <= old_index < len(views_config) and 0 <= new_index < len(views_config):
                # Swap the items at old_index and new_index
                views_config[old_index], views_config[new_index] = views_config[new_index], views_config[old_index]

                # Save the updated config data back to the file
                with open(json_file, "w") as file:
                    json.dump(config_data, file, indent=5)
                logger.info(f"Successfully swapped items at indices {old_index} and {new_index}.")
            else:
                logger.error(f"Invalid indices: old_index={old_index}, new_index={new_index}")
        except Exception as e:
            logger.error(f"Error updating JSON: {e}")


class LoadingDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Loading, please wait...")
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setFixedSize(350, 130)
        self.setModal(True)
        self.setStyleSheet(StyleManager.LOADER_STYLE)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Label dengan id untuk styling
        self.label = QLabel("Loading, please wait...")
        self.label.setObjectName("titleLabel")
        self.label.setStyleSheet('''
            QLabel#titleLabel {
            background-color: transparent;
            }
        ''')
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignCenter)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        # Layout horizontal untuk GIF dan label samping
        top_layout = QHBoxLayout()
        top_layout.addWidget(self.label, 1)

        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.progress_bar)

    def update_progress(self, val):
        self.progress_bar.setValue(val)


class FullscreenHintOverlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.ToolTip)

        # panel transparan tipis
        self.setFixedSize(400, 60)
        self.setStyleSheet("""
            QWidget { background-color: rgba(0, 0, 0, 40); border-radius: 12px; }
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setAlignment(Qt.AlignCenter)

        row = QHBoxLayout()
        row.setSpacing(8)
        row.setAlignment(Qt.AlignCenter)

        # label teks biasa
        lbl_text1 = QLabel("To exit full screen, press")
        lbl_text1.setAlignment(Qt.AlignCenter)
        lbl_text1.setStyleSheet("color: white; font-size: 15px;")
        row.addWidget(lbl_text1)

        # label keycap ESC
        key_esc = QLabel("ESC")
        key_esc.setAlignment(Qt.AlignCenter)
        key_esc.setFixedHeight(28)
        key_esc.setMinimumWidth(48)
        key_esc.setStyleSheet("""
            QLabel {
                color: white;
                border: 1px solid rgba(255,255,255,140);
                background: rgba(0,0,0,160);
                border-radius: 6px;
                padding: 2px 8px;
                font-weight: 600;
            }
        """)
        row.addWidget(key_esc)

        # label "or"
        lbl_or = QLabel("or")
        lbl_or.setAlignment(Qt.AlignCenter)
        lbl_or.setStyleSheet("color: white; font-size: 15px;")
        row.addWidget(lbl_or)

        # label keycap F11
        key_f11 = QLabel("F11")
        key_f11.setAlignment(Qt.AlignCenter)
        key_f11.setFixedHeight(28)
        key_f11.setMinimumWidth(48)
        key_f11.setStyleSheet("""
            QLabel {
                color: white;
                border: 1px solid rgba(255,255,255,140);
                background: rgba(0,0,0,160);
                border-radius: 6px;
                padding: 2px 8px;
                font-weight: 600;
            }
        """)
        row.addWidget(key_f11)

        outer.addLayout(row)

    def show_for(self, ms=4000, y_ratio_from_top=0.05):
        """Posisi di tengah horizontal, dan y pada persentase dari atas parent."""
        rect = QRect(0, 0, 1920, 1080)

        x = rect.x() + (rect.width() - self.width()) // 2
        y = rect.y() + int(rect.height() * y_ratio_from_top)
        self.move(x, y)

        self.raise_()
        self.show()
        QTimer.singleShot(ms, self.hide)


class Ui_MainWindow2(QMainWindow):
    def __init__(self):
        super().__init__()
        self.window_primary = None
        self._first_load = False
        self.worker = None
        self.params_cache = {}
        self.device_name = None
        self.loading_dialog = None
        self.loader = None
        self.cache_model = None
        self.camera_cache = {}
        self.controller = None
        self.media_dialog_controller = None
        self.dialog_media_model = None
        self.start_time = datetime.datetime.now()
        self._label_fs_container = False
        self._fs_overlay = None
        self.user_seeking = False
        self.total_frames = 0

        window_geometry = self.geometry()  # Get the geometry (position + size) of the window
        window_x = window_geometry.x()
        window_y = window_geometry.y()

        # Get all connected monitors
        monitors = get_monitors()

        # Determine which monitor the window is on
        for i, monitor in enumerate(monitors):
            # Check if the window's position is within the monitor's geometry
            if (monitor.x <= window_x < monitor.x + monitor.width and
                    monitor.y <= window_y < monitor.y + monitor.height):
                print(f"Window is on Monitor {i + 1}: {monitor.name}, Resolution: {monitor.width} x {monitor.height}")
                break

        if monitor.width >= 3840:
            new_scale = 3.0
        elif monitor.width >= 2560:
            new_scale = 2.0
        elif monitor.width >= 1920:
            new_scale = 1.0
        elif monitor.width >= 1280:
            new_scale = 0.75
        else:
            new_scale = 1.0

        self.change_scale_factor(new_scale)

    def change_scale_factor(self, new_scale):
        """Toggle zoom UI dengan mengubah scale factor"""
        try:
            current_scale = self.get_current_scale_factor()

            # Toggle antara 1x dan 2x scale
            if current_scale != new_scale:
                print(f"Changing scale from {current_scale} to {new_scale}")
                # Set environment variable untuk restart
                os.environ["QT_SCALE_FACTOR"] = str(new_scale)

                # Tampilkan konfirmasi
                reply = QMessageBox.question(
                    self,
                    "Restart Required",
                    f"UI scale will be changed to {new_scale}x. Restart now?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.Yes
                )

                if reply == QMessageBox.Yes:
                    cache_dir = get_cache_dir()
                    cache_path = os.path.join(cache_dir, "cache/views_config.json")

                    # Baca file JSON

                    with open(cache_path, "r") as file:
                        data = json.load(file)  # Load data JSON

                    # Ubah nilai placement_camera
                    data["scale_environment"] = new_scale

                    # Simpan kembali file JSON yang sudah diperbarui
                    with open(cache_path, "w") as file:
                        json.dump(data, file, indent=4)

                    self.restart_application()
                else:
                    # Kembalikan ke nilai semula jika user memilih No
                    os.environ["QT_SCALE_FACTOR"] = str(current_scale)

            else:
                print("Scale factor is already at the desired value.")
                self.setupUi(self)
                self.cache_model.load_views_config()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to toggle zoom: {str(e)}")

    def restart_application(self):
        """Restart aplikasi menggunakan QProcess"""
        try:
            # Dapatkan path executable dan arguments
            python = sys.executable
            args = sys.argv

            # Buat QProcess untuk restart
            process = QProcess()
            process.setProgram(python)
            process.setArguments(args)

            # Start process baru
            process.startDetached()

            # Tutup aplikasi saat ini
            QApplication.quit()

            # QTimer.singleShot(100, QApplication.quit)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to restart: {str(e)}")

    def setupUi(self, MainWindow):
        self.cache_model = CacheModel()

        # Initialize loader
        self.loading_dialog = LoadingDialog()
        self.loading_dialog.hide()

        # Main window setup
        # Simpan referensi ke window utama YANG BENAR
        self.window_primary = MainWindow

        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1920, 1080)
        MainWindow.setWindowIcon(get_icon("moil"))
        MainWindow.setWindowTitle("Fisheye Video Conference System")
        MainWindow.showMaximized()

        # Central Widget
        central_widget = QWidget()
        MainWindow.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Toast notification label
        self.toast_label = QLabel("")
        self.toast_label.setStyleSheet("""
            background-color: #222831;  
            color: white;
            border-radius: 10px; 
            padding: 10px;
            font-size: 16px;  
            font-weight: bold;
        """)
        self.toast_label.setAlignment(Qt.AlignCenter)
        self.toast_label.setFixedHeight(40)
        # self.toast_label.hide()

        # Buat container untuk toast
        self.toast_container = QWidget(central_widget)
        self.toast_container.setStyleSheet("background-color: #1C1C1C;")
        self.toast_container.hide()
        toast_layout = QVBoxLayout(self.toast_container)
        toast_layout.setContentsMargins(0, 10, 0, 0)
        toast_layout.setSpacing(0)
        toast_layout.addWidget(self.toast_label, alignment=Qt.AlignCenter)

        # Tambahkan toast_container ke main_layout
        # main_layout.addWidget(self.toast_container)

        # Main content area (sidebar + video)
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        main_layout.addWidget(content_widget, stretch=1)


        # Sidebar (Device List)
        self.device_list_pages = QStackedWidget()
        self.device_list_pages.setFixedWidth(300)

        # Device List Page
        self.page_device_list = QWidget()
        device_list_layout = QVBoxLayout(self.page_device_list)
        device_list_layout.setContentsMargins(10, 10, 10, 10)
        device_list_layout.setSpacing(15)

        # Feature section
        feature_label = QLabel("Feature")
        feature_label.setStyleSheet("font-size: 18px; font-weight: bold;")

        self.fps_label = QLabel("FPS: 0")
        self.fps_label.setStyleSheet("font-size: 18px; font-weight: bold; color: yellow;")  # Agar rata kanan
        self.fps_label.setAlignment(Qt.AlignRight)

        # Membuat layout horizontal untuk menempatkan kedua label ini
        feature_fps_layout = QHBoxLayout()
        feature_fps_layout.addWidget(feature_label)
        feature_fps_layout.addWidget(self.fps_label)

        # Menambahkan layout ke dalam device_list_layout
        device_list_layout.addLayout(feature_fps_layout)

        # Buttons layout
        buttons_layout = QVBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(10)

        # Camera Information
        self.camera_information_button = QPushButton(" Camera Information")
        self.camera_information_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.camera_information_button.setIcon(get_icon("info"))
        self.camera_information_button.setIconSize(QSize(16, 16))
        self.camera_information_button.setMinimumHeight(30)
        self.camera_information_button.clicked.connect(self.show_camera_information)
        self.camera_information_button.setToolTip("Information about camera")
        buttons_layout.addWidget(self.camera_information_button)
        # Feature buttons

        self.identify_camera_button = QPushButton(" View Numbers Show")
        self.identify_camera_button.setStyleSheet(StyleManager.SUCCES_BUTTON_STYLE)
        self.identify_camera_button.setIcon(get_icon("identify_view"))
        self.identify_camera_button.setIconSize(QSize(16, 16))
        self.identify_camera_button.setMinimumHeight(30)
        self.identify_camera_button.clicked.connect(self.toggle_identify_camera)
        self.identify_camera_button.hide()
        self.identify_camera_button.setToolTip("Switch Identify")
        buttons_layout.addWidget(self.identify_camera_button)

        self.reset_label_button = QPushButton(" Reset Label Default")
        self.reset_label_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.reset_label_button.setIcon(get_icon("refresh"))
        self.reset_label_button.setIconSize(QSize(16, 16))
        self.reset_label_button.setMinimumHeight(30)
        self.reset_label_button.clicked.connect(self.reset_label)
        self.reset_label_button.hide()
        self.reset_label_button.setToolTip("Reset All Label Name")
        buttons_layout.addWidget(self.reset_label_button)

        self.panorama_button = QPushButton(" Panorama Config")
        self.panorama_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.panorama_button.setIcon(get_icon("settings_panorama"))
        self.panorama_button.setIconSize(QSize(16, 16))
        self.panorama_button.setMinimumHeight(30)
        self.panorama_button.clicked.connect(self.show_panorama_config)
        self.panorama_button.hide()
        self.panorama_button.setToolTip("Open Settings Panorama")
        buttons_layout.addWidget(self.panorama_button)


        self.resolution_button = QPushButton(" Resolution Config")
        self.resolution_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.resolution_button.setIcon(get_icon("resolution"))
        self.resolution_button.setIconSize(QSize(16, 16))
        self.resolution_button.setMinimumHeight(30)
        self.resolution_button.clicked.connect(self.show_resolution_config)
        self.resolution_button.setToolTip("Change Resolution")
        buttons_layout.addWidget(self.resolution_button)

        # self.reset_all_config_button = QPushButton(" Reset All Settings")
        # self.reset_all_config_button.setStyleSheet(
        #     StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        # )
        # self.reset_all_config_button.setIcon(get_icon("reset_all"))
        # self.reset_all_config_button.setIconSize(QSize(16, 16))
        # self.reset_all_config_button.setMinimumHeight(30)
        # self.reset_all_config_button.clicked.connect(self.reset_all_config)
        # self.reset_all_config_button.setToolTip("Reset All Configuration")
        # buttons_layout.addWidget(self.reset_all_config_button)

        self.window_original_view_button = QPushButton(" Original View Window")
        self.window_original_view_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.window_original_view_button.setIcon(get_icon("original_window"))
        self.window_original_view_button.setIconSize(QSize(16, 16))
        self.window_original_view_button.setMinimumHeight(30)
        self.window_original_view_button.clicked.connect(lambda: self.show_window_original_view())
        self.window_original_view_button.setToolTip("Show Original View Window")
        buttons_layout.addWidget(self.window_original_view_button)

        # current_scale = self.get_current_scale_factor()
        # if current_scale >= 2.0:
        #     zoom_button_text = "Decrease Scale UI "
        #     zoom_tooltip_text = "Return the UI to its default size (requires restart)."
        # else:
        #     zoom_button_text = "Increase Scale UI "
        #     zoom_tooltip_text = "Enlarge the UI for better visibility (requires restart)."
        #
        # self.zoom_ui_button = QPushButton(zoom_button_text)
        # self.zoom_ui_button.setStyleSheet(
        #     StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        # )
        # self.zoom_ui_button.setIcon(get_icon("expand"))
        # self.zoom_ui_button.setIconSize(QSize(16, 16))
        # self.zoom_ui_button.setMinimumHeight(30)
        # self.zoom_ui_button.clicked.connect(self.toggle_zoom_ui)
        # self.zoom_ui_button.setToolTip(zoom_tooltip_text)
        # buttons_layout.addWidget(self.zoom_ui_button)

        self.video_list_button = QPushButton(" Recorded Videos")
        self.video_list_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.video_list_button.setIcon(get_icon("recorded"))
        self.video_list_button.setIconSize(QSize(16, 16))
        self.video_list_button.setMinimumHeight(30)
        self.video_list_button.clicked.connect(self.show_video_list)
        self.video_list_button.setToolTip("Show Recorded Videos")
        buttons_layout.addWidget(self.video_list_button)

        # Orientation Feature buttons layout
        orientation_buttons_layout = QHBoxLayout()
        orientation_buttons_layout.setContentsMargins(0, 0, 0, 0)
        orientation_buttons_layout.setSpacing(5)

        # Orientation label
        self.orientation_label = QLabel("Camera Orientation ")
        self.orientation_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        buttons_layout.addWidget(self.orientation_label)

        # Upside button
        self.upside_button = QPushButton("Upside")
        self.upside_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        )
        self.upside_button.setIcon(get_icon("up"))  # Ganti dengan icon yang sesuai
        self.upside_button.setIconSize(QSize(16, 16))
        self.upside_button.setMinimumHeight(30)
        self.upside_button.clicked.connect(lambda: self.set_active_orientation_button("upside"))
        self.upside_button.setToolTip("Upside orientation")
        self.upside_button.setEnabled(False)  # Nonaktifkan secara default
        orientation_buttons_layout.addWidget(self.upside_button)

        # Front button
        self.front_button = QPushButton("Front")
        self.front_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        )
        self.front_button.setIcon(get_icon("center"))  # Ganti dengan icon yang sesuai
        self.front_button.setIconSize(QSize(16, 16))
        self.front_button.setMinimumHeight(30)
        self.front_button.clicked.connect(lambda: self.set_active_orientation_button("front"))
        self.front_button.setToolTip("Front orientation")
        self.front_button.setEnabled(True)  # Aktifkan secara default
        orientation_buttons_layout.addWidget(self.front_button)

        # Downside button
        self.downside_button = QPushButton("Downside")
        self.downside_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        )
        self.downside_button.setIcon(get_icon("down"))  # Ganti dengan icon yang sesuai
        self.downside_button.setIconSize(QSize(16, 16))
        self.downside_button.setMinimumHeight(30)
        self.downside_button.clicked.connect(lambda: self.set_active_orientation_button("downside"))
        self.downside_button.setToolTip("Downside orientation")
        self.downside_button.setEnabled(True)  # Aktifkan secara default
        orientation_buttons_layout.addWidget(self.downside_button)

        # Tambahkan layout orientation buttons ke buttons_layout
        buttons_layout.addLayout(orientation_buttons_layout)

        # layout for 3 buttons
        newlayout = QHBoxLayout()
        newlayout.setContentsMargins(0, 0, 0, 0)

        feature_cache_label = QLabel("Cache Feature ")
        feature_cache_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        buttons_layout.addWidget(feature_cache_label)

        self.reset_all_config_button = QPushButton(" Reset")
        self.reset_all_config_button.setStyleSheet(
            StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        )
        self.reset_all_config_button.setIcon(get_icon("reset_all"))
        self.reset_all_config_button.setIconSize(QSize(16, 16))
        self.reset_all_config_button.setMinimumHeight(30)
        self.reset_all_config_button.clicked.connect(self.reset_all_config)
        self.reset_all_config_button.setToolTip("Reset All Configuration")
        newlayout.addWidget(self.reset_all_config_button)

        self.export_button = QPushButton(" Export")
        self.export_button.setStyleSheet(
            StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        )
        self.export_button.setIcon(get_icon("export"))
        self.export_button.setIconSize(QSize(16, 16))
        self.export_button.setMinimumHeight(30)
        self.export_button.clicked.connect(self.export_settings)
        self.export_button.setToolTip("Export Configuration")
        newlayout.addWidget(self.export_button)

        buttons_layout.addLayout(newlayout)
        device_list_layout.addLayout(buttons_layout)

        self.import_button = QPushButton(" Import")
        self.import_button.setStyleSheet(
            StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        )
        self.import_button.setIcon(get_icon("import"))
        self.import_button.setIconSize(QSize(16, 16))
        self.import_button.setMinimumHeight(30)
        self.import_button.clicked.connect(self.import_settings)
        self.import_button.setToolTip("Import Configuration")
        newlayout.addWidget(self.import_button)

        # View List section
        self.view_list_label = QLabel("View List")
        self.view_list_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.view_list_label.hide()
        device_list_layout.addWidget(self.view_list_label)

        # Device list scroll area
        scroll_area = QScrollArea()
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet(StyleManager.SIDEBAR_CARD_SCROLLBAR_STYLE)
        scroll_area.setWidgetResizable(True)

        self.device_list_widget = DeviceListWidget()
        scroll_area.setWidget(self.device_list_widget)
        device_list_layout.addWidget(scroll_area, stretch=1)
        self.device_list_widget.hide()

        self.page_device_list.setLayout(device_list_layout)
        self.device_list_pages.addWidget(self.page_device_list)
        content_layout.addWidget(self.device_list_pages)
        self.device_list_pages.hide()

        # Video area
        self.video_area = QWidget()
        self.video_area.setStyleSheet("background-color: #1C1C1C;")
        video_area_layout = QVBoxLayout(self.video_area)
        video_area_layout.setContentsMargins(0, 0, 0, 0)
        video_area_layout.addWidget(self.toast_container)
        video_area_layout.addStretch(1)
        # Main video container
        self.video_container = QWidget()
        main_container_layout = QHBoxLayout(self.video_container)
        main_container_layout.setContentsMargins(0, 0, 0, 0)
        main_container_layout.setSpacing(0)


        # Create a wrapper widget for center content + vertical slider
        center_slider_wrapper = QWidget()
        wrapper_layout = QHBoxLayout(center_slider_wrapper, alignment=Qt.AlignTop)
        wrapper_layout.setContentsMargins(0, 0, 0, 0)
        wrapper_layout.setSpacing(0)  # No space between center and slider

        # Center widget with video and horizontal slider
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        # Video label
        self.video_label = InteractiveVideoLabel("Waiting for video...")
        self.video_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # self.video_label.setScaledContents(False)  # biar kita yang atur scaling
        self.video_label.doubleClicked.connect(self.on_double_click)
        self.video_label.scrolledUp.connect(self.on_scroll_up)
        self.video_label.scrolledDown.connect(self.on_scroll_down)
        self.video_label.dragDropped.connect(self.on_drag_drop)
        self.video_label.customContextMenuRequested.connect(self.show_video_context_menu)

        # Horizontal slider
        self.horizontal_slider = QSlider(Qt.Horizontal)
        self.horizontal_slider.setRange(1, 99)
        self.horizontal_slider.setFixedWidth(1280)
        self.horizontal_slider.setStyleSheet(StyleManager.HORIZONTAL_SLIDER_STYLE)
        self.horizontal_slider.hide()
        self.horizontal_slider.sliderReleased.connect(self.on_slider_horizontal_value_change)

        # Vertical slider
        self.vertical_slider = QSlider(Qt.Vertical)
        self.vertical_slider.setRange(1, 99)
        self.vertical_slider.setFixedHeight(720)
        self.vertical_slider.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Minimum)
        self.vertical_slider.setStyleSheet(StyleManager.VERTICAL_SLIDER_STYLE)
        self.vertical_slider.hide()
        self.vertical_slider.sliderReleased.connect(self.on_slider_vertical_value_change)

        # playback layout
        self.playback_layout = QHBoxLayout()
        self.playback_layout.setContentsMargins(5, 5, 5, 5)
        self.playback_layout.setSpacing(5)

        self.reverse_button = QPushButton() 
        self.reverse_button.setIcon(get_icon("reverse"))
        self.reverse_button.setIconSize(QSize(24, 24))
        self.reverse_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.reverse_button.setToolTip("Reverse Video")
        self.reverse_button.clicked.connect(self.on_reverse_button_clicked)
        self.reverse_button.hide()

        self.reset_video_button = QPushButton()
        self.reset_video_button.setIcon(get_icon("refresh"))
        self.reset_video_button.setIconSize(QSize(24, 24))
        self.reset_video_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.reset_video_button.setToolTip("Reset Video")
        self.reset_video_button.clicked.connect(self.on_reset_video_button_clicked)
        self.reset_video_button.hide()

        self.forward_button = QPushButton()
        self.forward_button.setIcon(get_icon("forward"))
        self.forward_button.setIconSize(QSize(24, 24))
        self.forward_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.forward_button.setToolTip("Forward Video")
        self.forward_button.clicked.connect(self.on_forward_button_clicked)
        self.forward_button.hide()

        self.fullscreen_button = QPushButton()
        self.fullscreen_button.setIcon(get_icon("fullscreen"))
        self.fullscreen_button.setIconSize(QSize(24, 24))
        self.fullscreen_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.fullscreen_button.setToolTip("Toggle Fullscreen")
        self.fullscreen_button.clicked.connect(self._toggle_label_fullscreen)
        self.fullscreen_button.hide()

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setEnabled(False)
        self.slider.hide()

        self.slider.sliderPressed.connect(self.on_slider_pressed)
        self.slider.sliderReleased.connect(self.on_slider_released)
        self.slider.valueChanged.connect(self.on_slider_value_changed)

        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.hide()



        self.playback_layout.addWidget(self.reverse_button)
        self.playback_layout.addWidget(self.reset_video_button)
        self.playback_layout.addWidget(self.forward_button)
        self.playback_layout.addWidget(self.fullscreen_button)
        self.playback_layout.addWidget(self.slider)
        self.playback_layout.addWidget(self.time_label)

        # Build center layout
        # center_layout.addWidget(self.toast_container)
        # center_layout.addStretch()
        center_layout.addWidget(self.video_label)
        center_layout.addWidget(self.horizontal_slider)
        center_layout.addLayout(self.playback_layout)

        # Add to wrapper (center + vertical slider)
        wrapper_layout.addWidget(center_widget)
        slider_v_layout = QVBoxLayout()
        slider_v_layout.addWidget(self.vertical_slider)
        slider_v_layout.addStretch(1)
        wrapper_layout.addLayout(slider_v_layout)

        # Add wrapper to main container (centered)
        main_container_layout.addStretch(1)  # Left stretch
        main_container_layout.addWidget(center_slider_wrapper)  # Centered content
        main_container_layout.addStretch(1)  # Right stretch
        video_area_layout.addWidget(self.video_container, stretch=1)
        content_layout.addWidget(self.video_area, stretch=1)

        video_area_layout.addStretch(1)

        # Bottom bar
        self.bottom_bar = QWidget()
        self.bottom_bar.setFixedHeight(50)
        bottom_bar_layout = QHBoxLayout(self.bottom_bar)
        bottom_bar_layout.setContentsMargins(10, 0, 10, 0)
        # Set style for tooltips globally
        self.bottom_bar.setStyleSheet(StyleManager.TOOLTIP_STYLE)


        # Bottom bar buttons
        buttons = [
            ("start", "START CAMERA", self.start_stop_button_camera, "Start/Stop camera streaming"),
            ("pause", "PAUSE CAMERA", self.pause_button_camera, "Pause camera streaming temporarily"),
            ("record", "START RECORD", self.record_video, "Start/Stop video recording"),
            ("original", "ORIGINAL MODE", lambda: self.set_view_mode(None), "Switch to original camera view"),
            ("discussion2", "DISCUSSION MODE", lambda: self.set_view_mode("discussion_mode"),
             "Discussion view mode with multiple participants"),
            ("global", "GLOBAL MODE", lambda: self.set_view_mode("global_mode"), "Global view mode showing wide angle"),
            ("patrol", "PATROL MODE", lambda: self.set_view_mode("patrol_mode"), "Automatic patrol view mode"),
            ("presentation", "PRESENTATION", lambda: self.set_view_mode("presentation_mode"),
             "Presentation view mode focusing on speaker"),
        ]

        for icon, text, callback, tooltip in buttons:
            btn = QPushButton(text)
            btn.setIcon(get_icon(icon))
            btn.setIconSize(QSize(24, 24))
            btn.setToolTip(tooltip)


            # Set default style untuk Record Button
            if text.strip() == "START RECORD":
                btn.setStyleSheet(StyleManager.ON_BUTTON_STYLE)  # Default OFF style
            else:
                btn.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)  # Style normal

            if callback:
                btn.clicked.connect(callback)

            bottom_bar_layout.addWidget(btn)
            attr_name = "btn_" + text.lower().strip().replace(" ", "_")
            setattr(self, attr_name, btn)
        self.btn_presentation.hide()
        self.btn_original_mode.hide()
        self.btn_discussion_mode.hide()
        self.btn_global_mode.hide()
        self.btn_patrol_mode.hide()

        # Panorama visibility toggle
        self.remove_panorama_button = QPushButton("Panorama Show")
        self.remove_panorama_button.setIcon(get_icon("visible"))
        self.remove_panorama_button.setIconSize(QSize(24, 24))
        self.remove_panorama_button.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
        self.remove_panorama_button.setToolTip("Toggle panorama visibility")
        bottom_bar_layout.addWidget(self.remove_panorama_button)
        self.remove_panorama_button.clicked.connect(self.set_panorama_show)
        self.remove_panorama_button.hide()

        bottom_bar_layout.addStretch()

        # Person limit control
        limit_layout = QHBoxLayout()
        self.limit_label = QLabel("Limit Person:")
        self.limit_label.setStyleSheet("color: white; font-size: 12px;")
        self.limit_label.hide()
        bottom_bar_layout.addWidget(self.limit_label)

        self.limit_dropdown = QComboBox()
        self.limit_dropdown.addItems([str(i) for i in [2, 3, 4, 6, 8, 9]])
        self.limit_dropdown.setFixedWidth(50)
        # limit_value = ConfigCacheModel().get_limit_view()
        # self.limit_dropdown.setCurrentText(str(limit_value))
        self.limit_dropdown.setToolTip("Set maximum number of visible people")
        self.limit_dropdown.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.limit_dropdown.currentTextChanged.connect(self.set_limit_anypoint_view)
        self.limit_dropdown.hide()
        bottom_bar_layout.addWidget(self.limit_dropdown)

        # Config button
        self.config_button = QPushButton("Config")
        self.config_button.setIcon(get_icon("configuration"))
        self.config_button.setIconSize(QSize(24, 24))
        self.config_button.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        self.config_button.setToolTip("Open configuration settings")
        bottom_bar_layout.addWidget(self.config_button)
        self.config_button.hide()
        self.config_button.clicked.connect(self.toggle_device_list)

        # AI Tracking button
        self.ai_tracking = QPushButton("AI Tracking (OFF)")
        self.ai_tracking.setIcon(get_icon("ai"))
        self.ai_tracking.setIconSize(QSize(24,24))
        self.ai_tracking.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
        self.ai_tracking.setToolTip("Toggle AI tracking feature")
        self.ai_tracking.hide()
        bottom_bar_layout.addWidget(self.ai_tracking)
        self.ai_tracking.clicked.connect(self.set_status_ai_tracking)

        main_layout.addWidget(self.bottom_bar)
        self.btn_pause_camera.hide()
        self.btn_start_record.hide()
        # self.default_value_slider()

        # self.start_stop_button_camera()

        # Simpan referensinya biar tidak di-GC
        self.sc_fullscreen = QShortcut(QKeySequence(Qt.Key_F11), MainWindow)
        self.sc_fullscreen.setContext(Qt.WindowShortcut)  # atau Qt.ApplicationShortcut jika mau global
        self.sc_fullscreen.activated.connect(self._toggle_label_fullscreen)

        self.sc_escape = QShortcut(QKeySequence(Qt.Key_Escape), MainWindow)
        self.sc_escape.setContext(Qt.WindowShortcut)
        self.sc_escape.activated.connect(self._exit_label_fullscreen)

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)  # Hanya dipanggil sekali setelah 5 detik
        self.timer.timeout.connect(self.auto_set_view_mode)  # Jika timeout, panggil auto_set_view_mode

    def hide_playback_layout(self):
        self.slider.hide()
        self.time_label.hide()
        self.reverse_button.hide()
        self.reset_video_button.hide()
        self.forward_button.hide()
        self.fullscreen_button.hide()

    def show_playback_layout(self):
        self.slider.show()
        self.time_label.show()
        self.reverse_button.show()
        self.reset_video_button.show()
        self.forward_button.show()
        self.fullscreen_button.show()

    def hide_camera_direction(self):
        self.orientation_label.hide()
        self.upside_button.hide()
        self.front_button.hide()
        self.downside_button.hide()
        self.default_toggle_buttons_placement()

    def show_camera_direction(self):
        self.orientation_label.show()
        self.upside_button.show()
        self.front_button.show()
        self.downside_button.show()
        self.default_toggle_buttons_placement()

    def _toggle_label_fullscreen(self):
        if self._label_fs_container:
            self._exit_label_fullscreen()
        else:
            self._enter_label_fullscreen()

    def _ensure_fs_overlay(self):
        if self._fs_overlay is None:
            # parent = self (QMainWindow) supaya nutup semua area
            self._fs_overlay = FullscreenHintOverlay(self)
        # pastikan ukurannya pas
        self._fs_overlay.setGeometry(self.rect())
        return self._fs_overlay

    def _enter_label_fullscreen(self):
        self._label_fs_container = True
        overlay = self._ensure_fs_overlay()
        overlay.show_for()
        self.window_primary.showFullScreen()
        self.device_list_pages.hide()
        self.bottom_bar.hide()
        self.hide_show_qslider(False)
        width, height = int(1920), int(1080)
        self.worker.change_canvas_resolution(width, height)
        self.video_label.setFixedSize(width, height)

    def _exit_label_fullscreen(self):
        self._label_fs_container = False
        if self._fs_overlay:
            self._fs_overlay.hide()
        self.window_primary.showMaximized()
        self.bottom_bar.show()
        self.worker.change_canvas_resolution(1280, 720)
        self.video_label.setFixedSize(1280, 720)
        self.hide_show_qslider(self.worker.view_mode)

    def default_value_slider(self):
        vertical = self.worker.slider_vertical * 100
        horizontal = self.worker.slider_horizontal * 100
        self.vertical_slider.setValue(vertical)
        self.horizontal_slider.setValue(horizontal)

    def on_slider_vertical_value_change(self):
        # This function will be called every time the value of the slider changes
        slider_value = self.vertical_slider.value()
        if slider_value < 4:
            slider_value = 4
            self.vertical_slider.setValue(slider_value)
        if slider_value > 98:
            slider_value = 98
            self.vertical_slider.setValue(slider_value)
        self.worker.change_value_slider_vertical(slider_value)
        logger.info(f"Slider vertical value changed to: {slider_value}")

    def on_slider_horizontal_value_change(self):
        # This function will be called every time the value of the slider changes
        slider_value = self.horizontal_slider.value()
        if slider_value < 25:
            slider_value = 25
            self.horizontal_slider.setValue(slider_value)

        self.worker.change_value_horizontal_vertical(slider_value)
        logger.info(f"Slider horizontal value changed to: {slider_value}")

    def hide_show_qslider(self, view_mode):
        if view_mode == "discussion_mode":
            if self.worker.set_panorama_show:
                self.vertical_slider.show()
                self.horizontal_slider.hide()
            else:
                self.vertical_slider.hide()
                self.horizontal_slider.hide()
        elif view_mode == "patrol_mode":
            self.vertical_slider.hide()
            self.horizontal_slider.show()
        else:
            self.vertical_slider.hide()
            self.horizontal_slider.hide()

    def show_video_context_menu(self, pos):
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

        x, y = pos.x(), pos.y()

        # Create context menu
        context_menu = QMenu(self)
        context_menu.setStyleSheet(StyleManager.CONTEXT_MENU_STYLE)

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)

        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
        elif view_mode == "patrol_mode":
            index_view = self.worker.get_view_by_point_patrol_mode(x, y)
        else:
            index_view = -1

        camera_info_action = context_menu.addAction(get_icon("info"), "View Information")
        camera_info_action.triggered.connect(lambda checked=False, idx=index_view: self.show_camera_information_each_view(idx))

        # Parent "Save" dengan icon + panah kanan (submenu)
        save_menu = context_menu.addMenu(get_icon("download"), "Save Image")
        # Ubah dari addAction menjadi addMenu untuk membuat submenu
        resolution_main_menu = save_menu.addMenu("Save All Views As…")

        for label, resolution in self.resolutions:
            action = resolution_main_menu.addAction(label)
            action.triggered.connect(lambda checked=False, res=resolution: self._download_current_frame_with_resolution(res))

        if view_mode is not None:
            save_idx = index_view + 1
            if save_idx <= 0:
                # Untuk menyimpan panorama asli
                panorama_ori_save = save_menu.addAction("Save Panorama View As")
                panorama_ori_save.triggered.connect(self._download_panorama)

                # Untuk menyimpan panorama yang disesuaikan
                panorama_save = save_menu.addAction("Save Adjust Panorama View As")
                panorama_save.triggered.connect(self._download_adjust_panorama)
            else:
                save_idx_name = f"Anypoint View {save_idx}"

                # Mengubah menjadi submenu untuk konsistensi
                view_save_menu = save_menu.addMenu(f"Save {save_idx_name}")

                # Langsung menambahkan pilihan resolusi tanpa submenu tambahan
                for label, resolution in self.resolutions:
                    resolution_action = view_save_menu.addAction(f"{label}")
                    resolution_action.triggered.connect(
                        lambda checked=False, idx=index_view, res=resolution:
                        self.save_video_image_as(idx, res)  # Langsung panggil fungsi save dengan resolusi
                    )

                # Jika bukan dalam "presentation_mode", tambahkan submenu untuk tampilan yang disesuaikan
                if view_mode is not None and view_mode != "presentation_mode":
                    adj_anypoint_save = save_menu.addAction(f"Save Adjust {save_idx_name} As")
                    adj_anypoint_save.triggered.connect(
                        lambda _=False, idx=index_view: self._download_anypoint_single(idx))
        else:
            original_fisheye = save_menu.addAction("Save Original Fisheye")
            original_fisheye.triggered.connect(self._download_original_frame)

        if index_view < 0:
            index_view = -1
        view_config = self.worker.views_config[index_view + 1]
        pause_view = view_config["pause_view"]
        show_original_fisheye = view_config["show_original_fisheye"]
        if view_mode == "discussion_mode" or view_mode == "patrol_mode":
            if index_view >= 0:
                if show_original_fisheye:
                    show_original_image_action = context_menu.addAction(get_icon("hide_image"), "Hide Original Image")
                    show_original_image_action.triggered.connect(lambda: self.show_hide_original_view(index_view + 1, False))
                else:
                    show_original_image_action = context_menu.addAction(get_icon("image"), "Show Original Image")
                    show_original_image_action.triggered.connect(lambda: self.show_hide_original_view(index_view + 1, True))
        
        show_window_original_view_action = context_menu.addAction(get_icon("image"), "Show Original View Window")
        show_window_original_view_action.triggered.connect(lambda: self.show_window_original_view())

        if view_mode is not None:  # Memastikan view_mode tidak None
            if pause_view:
                pause_view_action = context_menu.addAction(get_icon("start"), "Resume View")
                pause_view_action.triggered.connect(
                    lambda checked=False, idx=index_view: self.pause_resume_specific_view(idx, False))
            else:
                pause_view_action = context_menu.addAction(get_icon("pause"), "Pause View")
                pause_view_action.triggered.connect(
                    lambda checked=False, idx=index_view: self.pause_resume_specific_view(idx, True))

            open_view_action = context_menu.addAction(get_icon("configuration"), "Configuration View Setting")
            open_view_action.triggered.connect(lambda checked=False, idx=index_view: self.show_camera_setting_action(idx))

        if index_view >= 0:
            transform_action = context_menu.addAction(get_icon("transform"), "Adjust Perspective Transformation")
            transform_action.triggered.connect(lambda checked=False, idx=index_view: self.show_transformation_dialog(idx))

        selected_point_transformation = view_config["selected_point_transformation"]
        if selected_point_transformation:
            transform_reset_action = context_menu.addAction(get_icon("refresh"), "Reset Perspective Transformation")
            transform_reset_action.triggered.connect(
                lambda checked=False: self.delete_cache_when_reset(index_view)
            )
        if view_mode is not None:
            flip_horizontal_action = context_menu.addAction(get_icon("flip_h"), "Flip Horizontally")
            flip_horizontal_action.triggered.connect(lambda checked=False, idx=index_view: self.flip_horizontal(idx))

            flip_vertical_action = context_menu.addAction(get_icon("flip_v"), "Flip Vertically")
            flip_vertical_action.triggered.connect(lambda checked=False, idx=index_view: self.flip_vertical(idx))

            if index_view < 0:
                index_view = -1
            flip_configuration = self.worker.views_config[index_view+1]
            vertical, horizontal = flip_configuration["vertical_flip"], flip_configuration["horizontal_flip"]

            if horizontal or vertical:
                flip_vertical_action = context_menu.addAction(get_icon("refresh"), "Reset Image Orientation")
                flip_vertical_action.triggered.connect(lambda checked=False, idx=index_view: self.reset_flip(idx))

        # Show the context menu
        context_menu.exec_(self.video_label.mapToGlobal(pos))

    def _download_current_frame_with_resolution(self, resolution):
        """Handle the image saving based on the selected resolution and view index."""

        # Get the current image (pixmap) from the video label
        pixmap = self.video_label.pixmap()
        if pixmap is None or pixmap.isNull():
            pixmap = self.video_label.grab()  # Take a screenshot if no pixmap available

        if pixmap and not pixmap.isNull():
            # Resize the image according to the selected resolution
            width, height = map(int, resolution.split('x'))
            resized_pixmap = pixmap.scaled(width, height, Qt.KeepAspectRatio)  # Keep aspect ratio

            now = datetime.datetime.now()
            default_name = now.strftime("moil_meeting_%d_%m_%Y_%H_%M_%S.png")

            # Ask user for the file path to save the resized image
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_name,
                                                       "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)")

            # If user selects a file path, save the image
            if file_path:
                resized_pixmap.save(file_path)  # Save the resized image
                QMessageBox.information(self, "Image Saved", f"Image saved as {file_path}")
            else:
                QMessageBox.warning(self, "Save Cancelled", "Image saving was cancelled.")
        else:
            QMessageBox.warning(self, "No Image", "No image available to save.")

    def _download_original_frame(self):
        img = getattr(self.worker, "current_frame", None)
        if img is None:
            # handle gracefully
            logger.error("No Original Fisheye to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("original_fisheye_%d_%m_%Y_%H_%M_%S.png")

        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Original Fisheye as",
            default_name,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if not ok:
            logger.error(f"Failed to save image to {fn}")

    def _download_adjust_panorama(self):
        img = getattr(self.worker, "panorama_image_adjust", None)
        if img is None:
            # handle gracefully
            logger.error("No panorama image to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("adjust_panorama_%d_%m_%Y_%H_%M_%S.png")

        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Adjust Panorama As",
            default_name,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if not ok:
            logger.error(f"Failed to save image to {fn}")

    def _download_panorama(self):
        img = getattr(self.worker, "panorama_image", None)
        if img is None:
            # handle gracefully
            logger.error("No panorama image to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("original_panorama_%d_%m_%Y_%H_%M_%S.png")

        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Adjust Panorama As",
            default_name,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if not ok:
            logger.error(f"Failed to save image to {fn}")

    def _download_anypoint_single(self, index_1_based: int):
        """
        Simpan satu anypoint image sesuai index (1..8) dari worker.anypoint_image.
        """
        # pastikan state ada
        if getattr(self.worker, "anypoint_image", None) is None or getattr(self.worker, "grid_info", None) is None:
            QMessageBox.warning(self, "Download Anypoint", "Canvas/grid belum tersedia.")
            return

        gi = self.worker.grid_info
        rows = int(gi["rows"])
        cols = int(gi["cols"])
        ew = int(gi["each_width"])
        eh = int(gi["each_height"])
        sx = int(gi.get("start_x", 0))
        sy = int(gi.get("start_y", 0))
        views_count = int(gi.get("views_count", rows * cols))

        # konversi 1-based → 0-based
        idx0 = int(index_1_based)

        # hitung baris/kolom (row-major)
        r = idx0 // cols
        c = idx0 % cols

        x1 = sx + c * ew
        y1 = sy + r * eh
        x2 = x1 + ew
        y2 = y1 + eh

        canvas = self.worker.anypoint_image
        H, W = canvas.shape[:2]
        # clamp supaya aman
        x1c, y1c = max(0, x1), max(0, y1)
        x2c, y2c = min(W, x2), min(H, y2)
        if x1c >= x2c or y1c >= y2c:
            QMessageBox.critical(self, "Download Anypoint", "ROI di luar kanvas. Cek grid_info.")
            return

        # crop (copy saat save untuk menghindari perubahan saat loop terus jalan)
        cell = canvas[y1c:y2c, x1c:x2c].copy()

        # dialog simpan
        ts = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
        default_name = f"adjust_anypoint_{index_1_based}_{ts}.png"

        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Simpan Anypoint View",
            default_name,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return

        ext = os.path.splitext(fn)[1].lower()
        if ext == "":
            if selected_filter.startswith("PNG"):
                fn += ".png"
            elif selected_filter.startswith("JPEG"):
                fn += ".jpg"
            elif selected_filter.startswith("BMP"):
                fn += ".bmp"
            else:
                fn += ".png"

        # pastikan uint8 BGR untuk OpenCV
        if cell.dtype != np.uint8:
            cell = np.clip(cell, 0, 255).astype(np.uint8)
        # kalau sumbernya RGB, convert: cell = cv2.cvtColor(cell, cv2.COLOR_RGB2BGR)

        ok = cv2.imwrite(fn, cell)
        if ok:
            QMessageBox.information(self, "Download Anypoint", f"Saved: {fn}")
        else:
            QMessageBox.critical(self, "Download Anypoint", f"Failed Save : {fn}")

    def get_current_scale_factor(self):
        """Mendapatkan scale factor saat ini dari environment"""
        return float(os.environ.get("QT_SCALE_FACTOR", "1"))

    # def toggle_zoom_ui(self):
    #     """Toggle zoom UI dengan mengubah scale factor"""
    #     try:
    #         current_scale = self.get_current_scale_factor()
    #
    #         # Toggle antara 1x dan 2x scale
    #         new_scale = 2.0 if current_scale == 1.0 else 1.0
    #
    #         # Set environment variable untuk restart
    #         os.environ["QT_SCALE_FACTOR"] = str(new_scale)
    #
    #         # Tampilkan konfirmasi
    #         reply = QMessageBox.question(
    #             self,
    #             "Restart Required",
    #             f"UI scale will be changed to {new_scale}x. Restart now?",
    #             QMessageBox.Yes | QMessageBox.No,
    #             QMessageBox.Yes
    #         )
    #
    #         if reply == QMessageBox.Yes:
    #             self.restart_application()
    #         else:
    #             # Kembalikan ke nilai semula jika user memilih No
    #             os.environ["QT_SCALE_FACTOR"] = str(current_scale)
    #
    #     except Exception as e:
    #         QMessageBox.critical(self, "Error", f"Failed to toggle zoom: {str(e)}")

    def show_video_list(self):
        """
        Show the video list dialog and handle video playback.
        Ensures the worker is running and dialog is properly shown.
        """
        # Pastikan worker ada dan sedang berjalan
        if not hasattr(self, 'worker') or self.worker is None or not self.worker.isRunning():
            QMessageBox.information(self, "Info", "Please start the camera first to play videos.")
            return

        try:
            # Buat dialog baru
            dialog = VideoListDialog(self, self.worker)
            
            # Gunakan exec_() (untuk PySide6, exec() adalah built-in, jadi gunakan exec_ atau ganti ke exec)
            # Di PySide6, Anda bisa tetap gunakan .exec() sebagai ganti .exec_()
            result = dialog.exec()  # Mengembalikan QDialog.Accepted atau QDialog.Rejected

            if result == QDialog.Accepted:
                # Opsional: lakukan sesuatu setelah dialog ditutup (misal: reload video, update UI)
                logger.info("Video list dialog closed successfully.")
            else:
                logger.info("Video list dialog was canceled.")

        except Exception as e:
            # Tangani kemungkinan error saat membuat atau menampilkan dialog
            logger.error(f"Failed to show video list dialog: {e}")
            QMessageBox.critical(self, "Error", f"Could not open video list: {str(e)}")

            
            
    def show_camera_setting_action(self, index):
        current_status = self.worker.virtual_status
        if index < 0:
            dialog = PanoramaConfiguration(self, self.worker)
            self.worker.virtual_status = False
        else:
            dialog = CameraSettingsForm(self, index + 1, self.worker)
            self.worker.virtual_status = False

        if dialog.exec():
            logger.info("Dialog Camera Setting ditutup dengan OK.")
            self.worker.virtual_status = current_status
        else:
            logger.info("Dialog Camera Setting dibatalkan.")
            self.worker.virtual_status = current_status

    def delete_cache_when_reset(self, index):
        """Delete the selected_point_transformation and save it to the cache file."""
        msg_box_rst_pers = QMessageBox()
        msg_box_rst_pers.setWindowTitle("Confirm Reset")
        msg_box_rst_pers.setText("Are you sure you want to reset perspective configuration?")
        msg_box_rst_pers.setStyleSheet(StyleManager.ALERT_STYLE)
        msg_box_rst_pers.setWindowIcon(get_icon("moil"))
        msg_box_rst_pers.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box_rst_pers.setDefaultButton(QMessageBox.No)

        reply_conf_pers = msg_box_rst_pers.exec()
        if reply_conf_pers == QMessageBox.Yes:
            cache_dir = self.worker.get_cache_dir_for_frame()
            cache_path = os.path.join(cache_dir, "views_config.json")
            # Read the existing data from the cache
            try:
                with open(cache_path, 'r') as file:
                    data = json.load(file)
                # Update resolution_maps
                data["views_config"][index + 1]["selected_point_transformation"] = None
                # Save the updated resolution_maps back to the cache file
                with open(cache_path, 'w') as file:
                    json.dump(data, file, indent=4)
                # Call generate_maps() in VirtualCameraWorker after updating the resolution
                if self.worker.isRunning():
                    self.worker.reload_views_config()
            except IOError as e:
                logger.error(f"Error saving when delete to cache: {e}")

    def show_transformation_dialog(self, index_view):
        if self.worker.isRunning():
            dialog = DialogTransformation(parent=self, index=index_view, worker=self.worker)
            self.worker.virtual_status = False
        else:
            logger.info("Tidak ada perangkat untuk konfigurasi transformasi.")

        if dialog.exec():
            logger.info("Dialog Transformation ditutup dengan OK.")
            self.worker.virtual_status = True
        else:
            logger.info("Dialog Transformation dibatalkan.")
            self.worker.virtual_status = True
            
    def save_video_image_as(self, index_view, res):
        if index_view < 0:
            index_view = 0
            filename = "panorama_view"
        else:
            index_view += 1
            filename = "anypoint_view_" + str(index_view)
        # Get the current pixmap (image) from video_label
        view_mode = self.worker.view_mode
        if view_mode is None:
            pixmap = self.worker.create_pixmap_from_current_frame()
            filename = "Original_Fisheye_"
        elif view_mode == "discussion_mode":
            view = self.worker.views_config[index_view]
            pixmap = self.worker.create_pixmap_from_map(view, res)
        elif view_mode == "presentation_mode":
            view = self.worker.views_config[self.worker.default_view_presentation+1]
            pixmap = self.worker.create_pixmap_from_map(view, res)
            filename = str(view_mode) + "_view_"
        else:
            pixmap = self.video_label.pixmap()
            filename = str(view_mode) + "_view_"

        if pixmap:
            # Generate filename with current date, time, seconds, and milliseconds in the format: YYYY-MM-DD HH-MM-SS-SSS
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
            default_filename = f"_{current_time}.png"  # Default filename with timestamp
            final_filename = filename + default_filename
            # Open a file dialog to save the image
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", final_filename,
                                                       "Images (*.png *.xpm *.jpg *.jpeg)")

            if file_path:
                # Save the pixmap to the selected file path without any scaling (original resolution)
                pixmap.save(file_path)

    def pause_resume_specific_view(self, index_view, status=False):
        self.worker.update_json_pause_resume_view(index_view+1, status)

    def flip_horizontal(self, index_view):
        self.worker.update_json_flip(index_view+1, horizontal_flip=True)

    def flip_vertical(self, index_view):
        self.worker.update_json_flip(index_view+1, vertical_flip=True)

    def reset_flip(self, index_view):
        self.worker.update_json_flip(index_view+1, reset_flip=True)


    def on_double_click(self, x, y):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            return

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)
            if index_view < 0:
                return self.set_view_mode("global_mode")

            view_config = self.worker.views_config[index_view + 1]
            show_original_fisheye = view_config["show_original_fisheye"]
            if show_original_fisheye:
                self.set_view_mode(None)
            else:
                self.worker.change_default_view_presentation(index_view)
                self.set_view_mode("presentation_mode")
        elif view_mode == "presentation_mode":
            self.set_view_mode("discussion_mode")
        elif view_mode == "global_mode":
            self.set_view_mode("discussion_mode")
        elif view_mode is None:
            self.set_view_mode("discussion_mode")
        else:
            return None

    def on_scroll_up(self, x, y):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            return

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)
            index_view += 1
        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
            index_view += 1
        elif view_mode == "patrol_mode":
            index_view = 1
        else:
            return None
        # check index anypoint
        if index_view <= 0:
            return None
        view = self.worker.views_config[index_view]
        alpha, beta, zoom = view["args"]
        rotation_angle = view["rotation_angle"]
        zoom += 1
        self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom, rotation_angle)

    def on_scroll_down(self, x, y):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            return

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)
            index_view += 1
        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
            index_view += 1
        elif view_mode == "patrol_mode":
            index_view = 1
        else:
            return None

        #check index anypoint
        if index_view <= 0:
            return None
        view = self.worker.views_config[index_view]
        alpha, beta, zoom = view["args"]
        rotation_angle = view["rotation_angle"]
        zoom -= 1
        self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom, rotation_angle)

    def on_drag_drop(self, x_press, y_press, x_release, y_release):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            return
        width = self.video_label.width()
        height = self.video_label.height()

        if (x_press < 0 or x_press > width or y_press < 0 or y_press > height or
                x_release < 0 or x_release > width or y_release < 0 or y_release > height):
            logger.info("on Drag and Drop - x y out of content.")
            return

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_drag = self.worker.get_view_index_by_point(x_press, y_press)
            index_drop = self.worker.get_view_index_by_point(x_release, y_release)

        def calculation_alpha_beta(alpha_old, beta_old):
            dx = x_press - x_release
            dy = y_press - y_release
            sensitivity = 0.1
            if self.worker.placement_camera == "DOWN" or self.worker.placement_camera == "FRONT":
                alpha = alpha_old - (dy * sensitivity)
                beta = beta_old + (dx * sensitivity)
            else:
                alpha = alpha_old + (dy * sensitivity)
                beta = beta_old - (dx * sensitivity)
            # Batasi nilai pitch dan yaw sesuai range
            new_alpha = max(0, min(alpha, 90))
            new_beta = beta
            return new_alpha, new_beta

        if view_mode == "discussion_mode":
            # Return none if you get index panorama
            if index_drag < 0 or index_drop < 0 or index_drop >= self.worker.limit_anypoint_show:
                return None
            # Logic for drag and drop same index for update alpha beda
            if index_drag == index_drop:
                index_anypoint = index_drag + 1
                view = self.worker.views_config[index_anypoint]
                alpha_old, beta_old, zoom_old = view["args"]
                rotation_angle = view["rotation_angle"]
                new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old)
                self.worker.update_json_and_generate_map(index_anypoint, new_alpha, new_beta, zoom_old, rotation_angle)

            # logic for switch maps anypoint
            else:
                if self.worker:
                    self.worker.maps[index_drag], self.worker.maps[index_drop] = \
                        self.worker.maps[index_drop], self.worker.maps[index_drag]
                    self.worker.swap_cache_and_files_images(index_drag + 1, index_drop + 1)
                    self.device_list_widget.update_json_order(index_drag + 1, index_drop + 1)
                    self.worker.reload_views_config()

            self.device_list_widget.update_device_list(self.worker.limit_anypoint_show)

        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
            index_view += 1
            view = self.worker.views_config[index_view]
            alpha_old, beta_old, zoom_old = view["args"]
            rotation_angle = view["rotation_angle"]
            new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old)
            self.worker.update_json_and_generate_map(index_view, new_alpha, new_beta, zoom_old, rotation_angle)

        elif view_mode == "patrol_mode":
            index_view = 1
            view = self.worker.views_config[index_view]
            alpha_old, beta_old, zoom_old = view["args"]
            rotation_angle = view["rotation_angle"]
            new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old)
            self.worker.update_json_and_generate_map(index_view, new_alpha, new_beta, zoom_old, rotation_angle)

        else:
            return None

    def default_identify_camera(self):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_identify_show_value()
        if check:
            self.identify_camera_button.setText("View Numbers Show")
            self.identify_camera_button.setStyleSheet(StyleManager.SUCCES_BUTTON_STYLE)
        else:
            self.identify_camera_button.setText("View Numbers Hide")
            self.identify_camera_button.setStyleSheet(StyleManager.DANGER_BUTTON_STYLE)

    def toggle_identify_camera(self):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_identify_show_value()
        if check:
            self.identify_camera_button.setText("View Numbers Hide")
            self.identify_camera_button.setStyleSheet(StyleManager.DANGER_BUTTON_STYLE)
            self.worker.change_identify_show(False)
        else:
            self.identify_camera_button.setText("View Numbers Show")
            self.identify_camera_button.setStyleSheet(StyleManager.SUCCES_BUTTON_STYLE)
            self.worker.change_identify_show(True)

    def default_toggle_buttons_placement(self, generate=False):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            return
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")
        try:
            with open(cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return None
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return None

        # Ambil nilai placement_camera jika tersedia
        placement_camera = data.get("placement_camera")
        if placement_camera is None:
            logger.warning("Tidak ada nilai 'placement_camera' dalam file cache!")
            return None

        # Panggil fungsi toggle_buttons_placement dengan nilai yang ditemukanmen
        self.set_active_orientation_button(placement_camera, generate=generate)

    def generate_maps_switch_camera_driection(self, direction):
        """ direction can be UP, DOWN, FRONT"""
        if self.worker.choose_path_frame == "media":
            file_extension = os.path.splitext(self.worker.device)[1].lower()
            if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                self.hide_playback_layout()

        self.worker.switch_status_placement_camera(direction)
        self.hide_show_qslider(None)
        self.video_label.hide()
        self.loading_dialog.progress_bar.setValue(0)
        self.worker.frame_processed.disconnect()

        self._first_load = False
        self.generate_maps_thread = GenerateMapsThread(self.worker)
        self.generate_maps_thread.progress.connect(self.loading_dialog.update_progress)
        self.generate_maps_thread.finished.connect(self.on_generate_finished)
        self.loading_dialog.show()
        self.generate_maps_thread.start()

    def show_panorama_config(self):
        """Show the panorama configuration dialog"""
        dialog = PanoramaConfiguration(self, self.worker)
        self.worker.virtual_status = False
        if dialog.exec():
            self.worker.virtual_status = True
            values = dialog.get_values()
            logger.info("Panorama configuration values:", values)
        else:
            logger.info("Panorama Config dibatalkan.")
            self.worker.virtual_status = True

    def show_hide_original_view(self, index, value):
        self.worker.update_json_and_reload_config_view(index, "show_original_fisheye", value)

    def show_camera_information(self):
        dialog = CameraInformationDialog(self.device_name, self.start_time, self.worker, self)
        dialog.exec_()

    def show_camera_information_each_view(self, index_view):
        dialog = CameraInformationDialogEachView(self.worker, index_view+1, self)
        dialog.exec_()

    def show_resolution_config(self):
        dialog = ResolutionConfigDialog(self, self.worker)
        selected_res = dialog.get_selected_resolution()

        if selected_res:
            logger.info(f"Selected resolution: {selected_res}")

    def show_window_original_view(self):
        """Show a new window with original view and ensure it stays on top"""
        if not hasattr(self, 'original_view_window') or not self.original_view_window:
            self.original_view_window = show_window_original_view(self, self.worker)
            # Set it to stay on top
            self.original_view_window.setWindowFlags(
                self.original_view_window.windowFlags() | Qt.WindowStaysOnTopHint
            )
            self.original_view_window.show()
        else:
            self.original_view_window.update_worker(self.worker)
            if self.original_view_window.isHidden():
                self.original_view_window.show()
            # Ensure it stays on top
            self.original_view_window.setWindowFlags(
                self.original_view_window.windowFlags() | Qt.WindowStaysOnTopHint
            )
            self.original_view_window.show()
            self.original_view_window.raise_()
            self.original_view_window.activateWindow()

    def destroy_window_original_view(self):
        """Close and destroy the original view window if it exists"""
        if hasattr(self, 'original_view_window') and self.original_view_window:
            self.original_view_window.close()  # Memicu closeEvent
            self.original_view_window.deleteLater()  # Lepaskan dari memori Qt
            self.original_view_window = None  # Reset referensi

    def set_status_ai_tracking(self):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_status_face_tracker()
        if check:
            self.ai_tracking.setText("AI Tracking (OFF)")
            self.worker.index_stopped.disconnect()
            self.worker.index_moving.disconnect()
            self.ai_tracking.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
            self.worker.switch_status_face_tracker(False)
        else:
            self.ai_tracking.setText("AI Tracking (ON)")
            self.ai_tracking.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
            self.worker.switch_status_face_tracker(True)
            self.worker.index_moving.connect(self.on_index_moving)
            self.worker.index_stopped.connect(self.on_index_stopped)

    def auto_set_view_mode(self):
        """Dipanggil secara otomatis setelah 5 detik jika tidak ada index_stopped."""
        # print("No index_stopped received, auto setting view mode to presentation_mode.")
        self.set_view_mode("discussion_mode")
    def on_index_moving(self, index):
        """Dipanggil saat index_moving dipancarkan."""
        # print(f"Moving index: {index}")

        # Memulai timer saat ada index_moving
        self.timer.start(5000)  # 5000 ms = 5 detik

        # Set mode tampilan sesuai pergerakan
        self.set_view_mode("presentation_mode")

    def on_index_stopped(self, index):
        """Dipanggil saat index_stopped dipancarkan."""
        # print(f"Stop index: {index}")

        # Menghentikan timer jika ada index_stopped
        self.timer.stop()

        # Set mode tampilan sesuai perhentian
        self.set_view_mode("discussion_mode")
    def switch_page(self, index):
        self.device_list_pages.setCurrentIndex(index)

    def toggle_device_list(self):
        if self.device_list_pages.isVisible():
            self.device_list_pages.hide()
        else:
            self.device_list_pages.show()
            self.default_toggle_buttons_placement()

    def start_stop_button_camera(self):
        current_text = self.btn_start_camera.text()
        if current_text == "START CAMERA":
            self.show_add_device_dialog()
            self.remove_panorama_button.hide()
            self.identify_camera_button.hide()
            # self.hide_camera_direction()
            self.panorama_button.hide()
            self.view_list_label.hide()
            self.device_list_widget.hide()
            self.limit_label.hide()
            self.limit_dropdown.hide()
            self.ai_tracking.hide()

        else:
            confirm_dialog = QMessageBox()
            confirm_dialog.setStyleSheet(StyleManager.ALERT_STYLE)
            confirm_dialog.setWindowTitle("Confirmation")
            confirm_dialog.setText("Are you sure you want to stop the camera?")
            confirm_dialog.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            confirm_dialog.setDefaultButton(QMessageBox.No)
            
            if confirm_dialog.exec() == QMessageBox.No:
                return
            
            if hasattr(self, 'worker') and self.worker.isRunning():
                if self.worker.record_status is not None:
                    self.worker.stop_recording()
                self.worker.stop()
                self.config_button.hide()
                self.device_list_pages.hide()
                self.ai_tracking.hide()
                self.limit_label.hide()
                self.limit_dropdown.hide()
                self.remove_panorama_button.hide()
                self.btn_start_camera.setText("START CAMERA")
                self.btn_start_camera.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
                self.btn_start_camera.setIcon(get_icon('start'))
                self.btn_pause_camera.setText(" PAUSE CAMERA")
                self.btn_pause_camera.setIcon(get_icon('pause'))
                self.btn_pause_camera.hide()
                self.btn_start_record.setText(" START RECORD")
                self.btn_start_record.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
                self.btn_start_record.hide()
                self.hide_show_qslider(None)
                self.btn_presentation.hide()
                self.btn_original_mode.hide()
                self.btn_discussion_mode.hide()
                self.btn_global_mode.hide()
                self.btn_patrol_mode.hide()

                # Optionally, wait for the worker to finish before deleting it
                self.worker.wait()  # This ensures the worker thread has finished all tasks

                # Delete the worker object from memory
                self.worker.deleteLater()  # Safely delete the worker and free up resources

                # Optionally, set worker to None to prevent accessing it again
                self.worker = None
                self.destroy_window_original_view()
                self.hide_playback_layout()
                self._first_load = False

    def pause_button_camera(self):
        if hasattr(self, 'worker') and self.worker.isRunning():
            if self.worker.virtual_status:
                self.worker.virtual_status = False
                self.worker.save_delete_image(-1, True)
                self.btn_pause_camera.setText(" PLAY CAMERA")
                self.btn_pause_camera.setIcon(get_icon('start'))
                self.worker.pause_recording()
            else:
                self.worker.virtual_status = True
                self.worker.save_delete_image(-1, False)
                self.btn_pause_camera.setText(" PAUSE CAMERA")
                self.btn_pause_camera.setIcon(get_icon('pause'))
                self.worker.start_recording()

                view_mode = self.worker.view_mode
                if view_mode is None:
                    self.vertical_slider.hide()
                    self.horizontal_slider.hide()
                    self.config_button.show()
                    self.remove_panorama_button.hide() 
                    self.identify_camera_button.hide()
                    self.hide_camera_direction()
                    self.panorama_button.hide()
                    self.view_list_label.hide()
                    self.device_list_widget.hide()
                    self.limit_label.hide()
                    self.limit_dropdown.hide()
                    self.ai_tracking.hide()
                elif view_mode == "presentation_mode":
                    self.vertical_slider.hide()
                    self.horizontal_slider.hide()
                    self.config_button.show()
                    self.remove_panorama_button.hide()  
                    self.identify_camera_button.hide()
                    self.show_camera_direction()
                    self.panorama_button.hide()
                    self.view_list_label.show()
                    self.device_list_widget.show()
                    self.limit_label.hide()
                    self.limit_dropdown.hide()
                    self.ai_tracking.hide()
                    self.device_list_widget.update_device_list(1)
                elif view_mode == "discussion_mode":
                    self.horizontal_slider.hide()
                    self.cek_panorama_show()
                    self.config_button.show()
                    self.identify_camera_button.show()
                    self.remove_panorama_button.show()
                    self.show_camera_direction()
                    self.panorama_button.show()
                    self.view_list_label.show()
                    self.device_list_widget.show()
                    self.limit_label.show()
                    self.limit_dropdown.show()
                    self.ai_tracking.show()
                    self.set_limit_anypoint_view()
                elif view_mode == "patrol_mode":
                    self.horizontal_slider.show()
                    self.vertical_slider.hide()
                    self.config_button.show()
                    self.remove_panorama_button.hide()
                    self.identify_camera_button.hide()
                    self.show_camera_direction()
                    self.panorama_button.show()
                    self.view_list_label.show()
                    self.device_list_widget.show()
                    self.limit_label.hide()
                    self.limit_dropdown.hide()
                    self.ai_tracking.hide()
                    self.device_list_widget.update_device_list(1)
                else:
                    self.vertical_slider.hide()
                    self.horizontal_slider.hide()
                    self.config_button.show()
                    self.remove_panorama_button.hide()  
                    self.identify_camera_button.hide()
                    self.show_camera_direction()
                    self.panorama_button.show()
                    self.view_list_label.hide()
                    self.device_list_widget.hide()
                    self.limit_label.hide()
                    self.limit_dropdown.hide()
                    self.ai_tracking.hide()
    
    def show_toast(self, message, duration=5000):
        """Menampilkan pesan toast di bagian atas layar."""
        self.toast_label.setText(message)
        self.toast_label.adjustSize()
        # self.toast_label.show()
        self.toast_container.show()

        # Timer untuk menghilangkan toast setelah durasi tertentu
        QTimer.singleShot(duration, self.toast_container.hide)

    def record_video(self):
        try:
            # Get the record button
            record_btn = self.btn_start_record
            
            # Check current state
            if record_btn.text().strip() == "START RECORD":
                # Switch to recording state
                record_btn.setText(" STOP RECORD")
                record_btn.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
                # Start recording

                if hasattr(self, 'worker') and self.worker.isRunning():
                    self.worker.start_recording()
                    self.show_toast('<font color="red">▶</font>  Recording Started', 2000)
            else:
                while True:
                    if hasattr(self, 'worker') and self.worker.isRunning():
                        if self.worker.outfile is not None and self.worker.writer_original is not None and self.worker.writer_preview is not None:
                            # Switch back to ready state
                            record_btn.setText(" START RECORD")
                            record_btn.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
                            # Stop recording
                            if hasattr(self, 'worker') and self.worker.isRunning():
                                message = '<font color="red">■</font>  Recording Finished. \n The recording has been saved to ' + self.worker.outfile.get('preview')
                                self.worker.stop_recording()
                                self.show_toast(message, 7000)
                            break
                    else:
                        break
        except AttributeError as e:
            logger.error(f"Error in record_video: {e}")
            # Debugging: print available attributes
            logger.info("Available buttons:", [attr for attr in dir(self) if attr.startswith('btn_')])
    
    def check_root(self):
        """Memeriksa apakah aplikasi dijalankan dengan akses root"""
        if os.geteuid() != 0:
            # Membuka dialog untuk memasukkan password root
            password_linux = self.controller.model.password_linux
            dialog = RootPasswordDialog()
            if password_linux is not None:
                cek_password = dialog.validate_password(password_linux)
                if cek_password:

                    dialog.setup_v4l2loopback(password_linux)
                else:
                    dialog.exec()
            else:
                dialog.exec()

            if dialog.password_validated:
                return True
            else:
                self.show_root_access_error()
                return False
        else:
            logger.info("Scripts running under root.")
            return True
    
    def show_root_access_error(self):
        """Show a popup message that root access is required"""
        msg = QMessageBox()
        # msg.setIcon(QMessageBox.Critical)
        msg.setText("Root access is required to continue.")
        msg.setInformativeText("Please enter the correct root password.")
        msg.setWindowTitle("Root Access Required")
        msg.setStyleSheet(StyleManager.ALERT_STYLE)
        msg.exec_()

    def show_add_device_dialog(self):
        if not self.media_dialog_controller:
            self.dialog_media_model = DialogMediaModel()
            self.media_dialog_controller = MediaDialogController(self.dialog_media_model)
            self.controller = self.media_dialog_controller

        if platform.system() == 'Linux':
            check = self.check_root()
            if not check:
                return None

        latest_source = self.controller.model.latest_source
        msg_box = QMessageBox()
        check_token = self.controller.model.check_token_current()
        check_file_camera_parameters = self.controller.model.check_and_create_file_camera_parameters_json()

        if latest_source is not None and check_token and check_file_camera_parameters:
            msg_box.setWindowTitle("Use Last Resource?")
            msg_box.setText(f"Do you want to use the last used resource from {latest_source} ?")
            msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            msg_box.setDefaultButton(QMessageBox.No)
            msg_box.setWindowIcon(get_icon('moil'))
            msg_box.setStyleSheet(StyleManager.ALERT_STYLE)
            msg_box.raise_()
            reply = msg_box.exec_()
        else:
            reply = QMessageBox.No

        if reply == QMessageBox.Yes:
            source = latest_source
            if source == "camera":
                camera_param_cache = self.controller.model.current_camera_parameters
                params = camera_param_cache[1]
                device = camera_param_cache[0]
                ok, reason = self.controller.model.is_camera_available(device)
            elif source == "media":
                media_param_cache = self.controller.model.current_media_parameters
                media_path_cache = self.controller.model.cache_media_path
                params = media_param_cache
                device = media_path_cache
                ok, reason = self.controller.model.is_file_available(device)
            elif source == "camUrl":
                camUrl_param_cache = self.controller.model.current_cameraurl_parameters
                camUrl_path_cache = self.controller.model.cache_cameraurl_path
                params = camUrl_param_cache
                device = camUrl_path_cache
                ok, reason = self.controller.model.is_stream_available(device)
            else:
                ok, reason = False, f"Unknown source {source}"

            if ok:
                self.controller.set_selected_values(params, device)
                try:
                    self.start_virtual_camera(source, params, device)

                    return  # sukses, stop disini
                except Exception as e:
                    logger.error(f"Error starting virtual camera from cache: {e}")
            else:
                # tampilkan error dulu
                err_box = QMessageBox()
                err_box.setIcon(QMessageBox.Critical)
                err_box.setWindowTitle("Resource Unavailable")
                err_box.setText(reason)

                # Terapkan style
                err_box.setStyleSheet("""
                    QMessageBox {
                        background-color: #222831;
                        color: white;
                        font-family: Arial;
                        min-width: 900px;
                        min-height: 900px;
                    }
                    
                    QMessageBox QPushButton {
                        min-width: 80px;
                        padding: 5px 10px;
                        border-radius: 4px;
                        border: 1px solid #444;
                    }
                    
                    QMessageBox QPushButton[text="Yes"],
                    QMessageBox QPushButton[text="&Yes"] {
                        background-color: #00BFA5; 
                        color: white; 
                        font-size: 14px;
                        padding: 4px 8px; 
                        border-radius: 5px;
                        border: none;  
                    }
                    QMessageBox QPushButton[text="Yes"]:hover,
                    QMessageBox QPushButton[text="&Yes"]:hover {
                        background-color: #008E76;
                    }
                    
                    QMessageBox QPushButton[text="No"],
                    QMessageBox QPushButton[text="&No"] {
                        background-color: red; 
                        color: white; 
                        font-size: 14px;
                        padding: 4px 8px; 
                        border-radius: 5px;
                        border: none;  
                    }
                    QMessageBox QPushButton[text="No"]:hover,
                    QMessageBox QPushButton[text="&No"]:hover {
                        background-color: #FF4C4C;
                    }
                    
                    QMessageBox QPushButton[text="OK"],
                    QMessageBox QPushButton[text="&OK"] {
                        background-color: #00BFA5;
                        color: white;
                    }
                    QMessageBox QPushButton[text="OK"]:hover,
                    QMessageBox QPushButton[text="&OK"]:hover {
                        background-color: #008E76;
                    }
                    QMessageBox QPushButton[text="OK"]:pressed,
                    QMessageBox QPushButton[text="&OK"]:pressed {
                        background-color: #00735C;
                    }
                """)

                err_box.exec_()
                # lanjut ke blok else (buka dialog manual)

        # kalau reply == No ATAU ok == False
        dialog = MediaSourceDialog2(self.controller, self)
        if dialog.exec():
            selected_values = dialog.get_selected_values()
            selected_name = dialog.get_selected_name()
            params = selected_values["parameter"]
            device = selected_values["media_path"]
            source = selected_values["source"]
            self.device_name = selected_name["device_name"]
            self.controller.set_selected_values(params, device)
            self.controller.model.update_latest_source_cache_from_json(source)
            try:
                self.start_virtual_camera(source, params, device)
            except Exception as e:
                logger.error(f"Error starting virtual camera from dialog: {e}")
        else:
            logger.info("Dialog cancelled")

    def update_slider(self, current_frame, total_frames):
        """Update slider position based on current frame."""
        if total_frames <= 0:
            return  # Hindari division by zero
        
        self.total_frames = total_frames
        
        if not self.user_seeking:
            self.slider.blockSignals(True)  # Block signals to prevent recursion
            self.slider.setMaximum(total_frames - 1)
            self.slider.setValue(current_frame)
            self.slider.blockSignals(False)

        # Update time label
        if hasattr(self, 'worker') and self.worker and hasattr(self.worker, 'fps') and self.worker.fps > 0:
            current_time = current_frame / self.worker.fps
            total_time = total_frames / self.worker.fps
            self.time_label.setText(
                f"{self.format_time(current_time)} / {self.format_time(total_time)}"
            )

    def on_slider_value_changed(self):
        """Dipanggil saat slider diubah oleh pengguna."""
        if self.user_seeking:
            # Menghitung frame berdasarkan posisi slider
            frame = self.slider.value()
            self.jump_to_frame(frame)

    def jump_to_frame(self, frame):
        """Melompat ke frame tertentu berdasarkan nilai slider."""
        if hasattr(self, 'worker') and self.worker and hasattr(self.worker, 'seek_to_frame'):
            self.worker.seek_to_frame(frame)
        self.current_frame = frame
        self.update_slider(frame, self.total_frames)

    def on_slider_pressed(self):
        """Dipanggil saat slider ditekan, menandakan pengguna mulai menyeret."""
        self.user_seeking = True

    def on_slider_released(self):
        """Dipanggil saat pengguna melepas slider."""
        self.user_seeking = False
        frame = self.slider.value()
        self.jump_to_frame(frame)

    def on_reset_video_button_clicked(self):
        frame = 0
        self.user_seeking = False
        if self.worker:
            self.worker.seek_to_frame(frame)

    def on_reverse_button_clicked(self):
        frame = max(self.slider.value() - (5 * self.worker.fps), 0)
        self.user_seeking = False
        if self.worker:
            self.worker.seek_to_frame(frame)

    def on_forward_button_clicked(self):
        frame = self.slider.value() + (5 * self.worker.fps)
        self.user_seeking = False
        if self.worker:
            self.worker.seek_to_frame(frame)

    def format_time(self, seconds):
        """Format waktu dalam menit:detik."""
        minutes = int(seconds) // 60
        secs = int(seconds) % 60
        milliseconds = int((seconds - int(seconds)) * 100)
        return f"{minutes:02}:{secs:02}.{milliseconds:02}"

    def reset_all_config(self):
        msg_box_rst_conf = QMessageBox()
        msg_box_rst_conf.setWindowTitle("Confirm Reset")
        msg_box_rst_conf.setText("Are you sure you want to reset all configuration?")
        msg_box_rst_conf.setStyleSheet(StyleManager.ALERT_STYLE)
        msg_box_rst_conf.setWindowIcon(get_icon("moil"))
        msg_box_rst_conf.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box_rst_conf.setDefaultButton(QMessageBox.No)

        reply_conf = msg_box_rst_conf.exec()
        if reply_conf == QMessageBox.Yes:
            if self.worker.choose_path_frame == "media":
                file_extension = os.path.splitext(self.worker.device)[1].lower()
                if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                    self.hide_playback_layout()
            cache_dir = self.worker.get_cache_dir_for_frame()
            cache_file = os.path.join(cache_dir, "views_config.json")
            CacheModel.reset_cache(cache_file)
            self.worker.reload_views_config()
            self.hide_show_qslider(None)
            self.video_label.hide()
            self._first_load=True
            self.worker.frame_processed.disconnect()
            self.loading_dialog.progress_bar.setValue(0)
            self.generate_maps_thread = GenerateMapsThread(self.worker)
            self.generate_maps_thread.progress.connect(self.loading_dialog.update_progress)
            self.generate_maps_thread.finished.connect(self.on_generate_finished)
            self.loading_dialog.show()
            self.generate_maps_thread.start()

    def start_virtual_camera(self, source, parameters, device):
        """Start the virtual camera worker."""
        self.worker = None
        self.worker = VirtualCameraWorker(source, parameters, device, view="discussion_mode")
        self.video_label.hide()
        self.loading_dialog.progress_bar.setValue(0)
        self.generate_maps_thread = GenerateMapsThread(self.worker)
        self.generate_maps_thread.progress.connect(self.loading_dialog.update_progress)
        self.generate_maps_thread.finished.connect(self.on_generate_finished)
        self.loading_dialog.show()
        self.generate_maps_thread.start()
        self.hide_playback_layout()

    def on_generate_finished(self):
        self.device_list_widget.set_worker(self.worker)
        self.device_list_widget.update_device_list(self.worker.limit_anypoint_show)
        self.worker.frame_processed.connect(self.update_video_label)
        self.worker.fps_updated.connect(self.update_fps_label)
        self.default_value_slider()
        limit_value = self.worker.limit_anypoint_show
        self.limit_dropdown.setCurrentText(str(limit_value))

        if not hasattr(self, 'worker') or not self.worker.isRunning():
            self.worker.error_signal.connect(self.handle_error)
            self.worker.start()

        # ── bersihkan thread ────────────────────────
        if self.generate_maps_thread is not None:
            self.generate_maps_thread.deleteLater()  # minta Qt hapus
            self.generate_maps_thread = None  # putus referensi Python

    def update_fps_label(self, fps):
        """Update the QLabel with the fps."""
        self.fps_label.setText(f"FPS: {str(fps)}")

    def update_video_label(self, pixmap):
        """Update the QLabel with the processed frame."""
        self.video_label.setPixmap(pixmap)
        self.loading_dialog.hide()
        self.video_label.show()
        if not hasattr(self, "_first_load") or not self._first_load:
            if self.worker is not None:
                self.hide_show_qslider(self.worker.view_mode)
                self.default_toggle_buttons_placement()
                self.default_identify_camera()
                self.btn_start_camera.setText("STOP CAMERA")
                self.btn_start_camera.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
                self.btn_start_camera.setIcon(get_icon('stop'))
                self.config_button.show()
                self.btn_pause_camera.show()
                self.btn_pause_camera.setStyleSheet(StyleManager.SECONDARY_BUTTON_STYLE)
                self.btn_start_record.show()
                self.btn_presentation.show()
                self.btn_presentation.show()
                self.btn_original_mode.show()
                self.btn_discussion_mode.show()
                self.btn_global_mode.show()
                self.btn_patrol_mode.show()

                # discussion view mode
                self.identify_camera_button.show()
                self.remove_panorama_button.show()
                self.show_camera_direction()
                self.panorama_button.show()
                self.view_list_label.show()
                self.device_list_widget.show()
                self.limit_label.show()
                self.limit_dropdown.show()
                self.ai_tracking.show()
                self.set_limit_anypoint_view()
                self.cek_panorama_show()
                self.reset_label_button.show()
                if self.worker.choose_path_frame == "media":
                    file_extension = os.path.splitext(self.worker.device)[1].lower()
                    if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                        self.show_playback_layout()
                        self.worker.position_updated.connect(self.update_slider)
                        self.slider.setEnabled(True)
                self._first_load = True

    def handle_error(self, error_message):
        """Handle errors emitted from the worker."""
        self.hide_show_qslider(None)
        self.btn_start_camera.setText("START CAMERA")
        self.btn_start_camera.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        self.btn_start_camera.setIcon(get_icon('start'))
        self.config_button.hide()
        self.worker.deleteLater()  # minta Qt hapus
        self._first_load = False
        logger.error(f"Error: {error_message}")

    def closeEvent(self, event):
        """Ensure the worker thread stops when the application closes."""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.stop()
            self._first_load = False
        event.accept()

    def set_view_mode(self, view_mode):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or self.worker is None or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the view mode.")
            return self.show_add_device_dialog()

        self.hide_show_qslider(view_mode)
        self.complete_mode_change(view_mode)

    def complete_mode_change(self, view_mode):
        """Complete the mode change process and hide the loader."""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.set_view_mode(view_mode)
        if view_mode is None:
            self.config_button.show()
            self.remove_panorama_button.hide()
            self.identify_camera_button.hide()
            self.hide_camera_direction()
            self.panorama_button.hide()
            self.view_list_label.hide()
            self.device_list_widget.hide()
            self.limit_label.hide()
            self.limit_dropdown.hide()
            self.ai_tracking.hide()
            self.reset_label_button.hide()
        elif view_mode == "presentation_mode":
            self.config_button.show()
            self.remove_panorama_button.hide()
            self.identify_camera_button.hide()
            self.show_camera_direction()
            self.panorama_button.hide()
            self.view_list_label.show()
            self.device_list_widget.show()
            self.limit_label.hide()
            self.limit_dropdown.hide()
            self.ai_tracking.show()
            self.device_list_widget.update_device_list(1)
            self.reset_label_button.hide()
        elif view_mode == "discussion_mode":
            self.config_button.show()
            self.identify_camera_button.show()
            self.remove_panorama_button.show()
            self.show_camera_direction()
            self.panorama_button.show()
            self.view_list_label.show()
            self.device_list_widget.show()
            self.limit_label.show()
            self.limit_dropdown.show()
            self.ai_tracking.show()
            self.set_limit_anypoint_view()
            self.cek_panorama_show()
            self.reset_label_button.show()
        elif view_mode == "patrol_mode":
            self.config_button.show()
            self.remove_panorama_button.hide()
            self.identify_camera_button.hide()
            self.show_camera_direction()
            self.panorama_button.show()
            self.view_list_label.show()
            self.device_list_widget.show()
            self.limit_label.hide()
            self.limit_dropdown.hide()
            self.ai_tracking.hide()
            self.device_list_widget.update_device_list(1)
            self.reset_label_button.hide()
        else:
            self.config_button.show()
            self.remove_panorama_button.hide() 
            self.identify_camera_button.hide()
            self.show_camera_direction()
            self.panorama_button.show()
            self.view_list_label.hide()
            self.device_list_widget.hide()
            self.limit_label.hide()
            self.limit_dropdown.hide()
            self.ai_tracking.hide()
            self.reset_label_button.hide()


    def set_panorama_show(self):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_panorama_show_value()
        if check:
            self.remove_panorama_button.setText("Panorama Hide")
            self.remove_panorama_button.setIcon(get_icon("invisible"))
            self.remove_panorama_button.setIconSize(QSize(24, 24))
            self.remove_panorama_button.setToolTip("Switch Show Panorama")

            self.remove_panorama_button.setStyleSheet(
                StyleManager.OFF_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
            )
            self.worker.change_panorama_show(False)
            self.vertical_slider.hide()
        else:
            self.remove_panorama_button.setText("Panorama Show")
            self.remove_panorama_button.setIcon(get_icon("visible"))
            self.remove_panorama_button.setToolTip("Switch Hide Panorama")
            self.remove_panorama_button.setIconSize(QSize(24, 24)) 
            self.remove_panorama_button.setStyleSheet(
                StyleManager.ON_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
            )
            self.worker.change_panorama_show(True)
            self.vertical_slider.show()

    def cek_panorama_show(self):
        check = self.worker.get_panorama_show_value()
        if check:
            self.remove_panorama_button.setText("Panorama Show")
            self.remove_panorama_button.setIcon(get_icon("visible"))
            self.remove_panorama_button.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
            self.vertical_slider.show()
        else:
            self.remove_panorama_button.setText("Panorama Hide")
            self.remove_panorama_button.setIcon(get_icon("invisible"))

            self.remove_panorama_button.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
            self.vertical_slider.hide()

    def set_limit_anypoint_view(self):
        new_limit = int(self.limit_dropdown.currentText())
        self.worker.change_limit_anypoint_show(new_limit)
        self.device_list_widget.set_worker(self.worker)
        self.device_list_widget.update_device_list(new_limit)
        logger.info(f"Limit changed to: {self.limit_dropdown.currentText()}")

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
    
    def show_loader(self):
        self.loader.move(self.geometry().center() - self.loader.rect().center())
        self.loader.show()
        QApplication.processEvents()

    def hide_loader(self):
        self.loader.hide()

    def reset_label(self):
        msg_box_rst_lbl = QMessageBox()
        msg_box_rst_lbl.setWindowTitle("Confirm Reset")
        msg_box_rst_lbl.setText("Are you sure you want to reset all label?")
        msg_box_rst_lbl.setStyleSheet(StyleManager.ALERT_STYLE)
        msg_box_rst_lbl.setWindowIcon(get_icon("moil"))
        msg_box_rst_lbl.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box_rst_lbl.setDefaultButton(QMessageBox.No)

        reply_label = msg_box_rst_lbl.exec()
        if reply_label == QMessageBox.Yes:
            for index in range(8):
                self.worker.update_json_label_settings(index, None, 16, "Center")
            self.views_config = self.worker.views_config

    def export_settings(self):
        # Get the path to the config file
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")
        cache_choosen_path = self.worker.choose_path_frame

        # Get the current date and time to format the filename
        current_time = datetime.datetime.now()
        formatted_time = current_time.strftime("%Y-%m-%d_%H-%M")  # Format: YYYY-MM-DD_HH-MM

        # Define the destination filename with the timestamp
        destination_filename = f"view_config_{cache_choosen_path}_{formatted_time}.json"

        # Open a file dialog to select the destination path
        destination_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Configuration",
            destination_filename,  # Set the default filename
            "JSON Files (*.json);;All Files (*)"
        )

        # If a destination was selected, copy the file
        if destination_path:
            try:
                shutil.copy(cache_path, destination_path)
                QMessageBox.information(self, "Success", "Configuration exported successfully!")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to export configuration: {str(e)}")

    def import_settings(self):
        # Get the path to the current config file (views_config.json)
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")

        # Open a file dialog to select the configuration file to import
        import_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Configuration",
            "",
            "JSON Files (*.json);;All Files (*)"
        )
        # If a file was selected
        if import_path:

            if not CacheModel().check_cache_validity(cache_path=import_path, file_import=True):
                return QMessageBox.warning(self, "Error", f"Failed to import configuration: invalid or outdated version.")
            try:
                # Check if the old config exists and delete it
                if os.path.exists(cache_path):
                    os.remove(cache_path)

                # Rename the selected file to views_config.json in the cache directory
                shutil.copy(import_path, cache_path)

                self.worker.reload_views_config()
                self.hide_show_qslider(None)
                self.video_label.hide()
                self.worker.frame_processed.disconnect()
                self.loading_dialog.progress_bar.setValue(0)
                if self.worker.choose_path_frame == "media":
                    file_extension = os.path.splitext(self.worker.device)[1].lower()
                    if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                        self.hide_playback_layout()
                self.generate_maps_thread = GenerateMapsThread(self.worker)
                self.generate_maps_thread.progress.connect(self.loading_dialog.update_progress)
                self.generate_maps_thread.finished.connect(self.on_generate_finished)
                self.loading_dialog.show()
                self.generate_maps_thread.start()

                # Inform the user of success
                QMessageBox.information(self, "Success", "Configuration imported successfully!")
            except Exception as e:
                # In case of an error
                QMessageBox.warning(self, "Error", f"Failed to import configuration: {str(e)}")

    
    def set_active_orientation_button(self, active_button, generate=True):
        """Set active orientation button and disable others (UI only)"""
        # Reset semua button ke state normal
        normal_style = StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        active_style = StyleManager.ON_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        disable_style = StyleManager.DISABLED_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        if active_button is None:
            active_button = disable_style
        # Atur style dan status enabled untuk semua button
        if active_button == "upside" or active_button == "UP":
            self.upside_button.setStyleSheet(normal_style)
            self.front_button.setStyleSheet(disable_style)
            self.downside_button.setStyleSheet(disable_style)
            
            self.upside_button.setEnabled(False)
            self.front_button.setEnabled(True)
            self.downside_button.setEnabled(True)
            if generate:
                self.generate_maps_switch_camera_driection("UP")

        elif active_button == "front" or active_button == "FRONT":
            self.upside_button.setStyleSheet(disable_style)
            self.front_button.setStyleSheet(normal_style)
            self.downside_button.setStyleSheet(disable_style)
            
            self.upside_button.setEnabled(True)
            self.front_button.setEnabled(False)
            self.downside_button.setEnabled(True)
            if generate:
                self.generate_maps_switch_camera_driection("FRONT")

        elif active_button == "downside" or active_button == "DOWN":
            self.upside_button.setStyleSheet(disable_style)
            self.front_button.setStyleSheet(disable_style)
            self.downside_button.setStyleSheet(normal_style)
            
            self.upside_button.setEnabled(True)
            self.front_button.setEnabled(True)
            self.downside_button.setEnabled(False)
            if generate:
                self.generate_maps_switch_camera_driection("DOWN")