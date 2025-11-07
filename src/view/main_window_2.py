from PySide6.QtGui import QShortcut, QKeySequence
from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import (QMessageBox, QStackedWidget, QComboBox, QScrollArea, QSlider,
                               QSizePolicy)
from PySide6.QtCore import Qt, QSize
from src.models.config import get_icon
from src.models.styles import StyleManager
from src.view.InteractiveVideoLabel import InteractiveVideoLabel
from PySide6.QtWidgets import QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QWidget
import logging

from PySide6.QtWidgets import QMainWindow
from src.models.cache_model import CacheModel

logger = logging.getLogger(__name__)


class UiMainWindow(QMainWindow):
    def setupUi(self, MainWindow):
        self.cache_model = CacheModel()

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
            border-radius: 11px; 
            padding: 11px;
            font-size: 18px;  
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
        self.device_list_pages.setMinimumWidth(300)

        # Device List Page
        self.page_device_list = QWidget()
        device_list_layout = QVBoxLayout(self.page_device_list)
        device_list_layout.setContentsMargins(10, 10, 10, 10)
        device_list_layout.setSpacing(15)

        # Feature section
        feature_label = QLabel("Feature")
        feature_label.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.fps_label = QLabel("FPS: 0")
        self.fps_label.setStyleSheet("font-size: 20px; font-weight: bold; color: yellow;")  # Agar rata kanan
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
        self.camera_information_button.setMinimumHeight(33)
        self.camera_information_button.setToolTip("Information about camera")
        buttons_layout.addWidget(self.camera_information_button)
        # Feature buttons

        self.identify_camera_button = QPushButton(" View Numbers Show")
        self.identify_camera_button.setStyleSheet(StyleManager.SUCCES_BUTTON_STYLE)
        self.identify_camera_button.setIcon(get_icon("identify_view"))
        self.identify_camera_button.setIconSize(QSize(16, 16))
        self.identify_camera_button.setMinimumHeight(33)
        self.identify_camera_button.hide()
        self.identify_camera_button.setToolTip("Switch Identify")
        buttons_layout.addWidget(self.identify_camera_button)

        self.reset_label_button = QPushButton(" Reset Label Default")
        self.reset_label_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.reset_label_button.setIcon(get_icon("refresh"))
        self.reset_label_button.setIconSize(QSize(16, 16))
        self.reset_label_button.setMinimumHeight(33)
        self.reset_label_button.hide()
        self.reset_label_button.setToolTip("Reset All Label Name")
        buttons_layout.addWidget(self.reset_label_button)

        self.panorama_button = QPushButton(" Panorama Config")
        self.panorama_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.panorama_button.setIcon(get_icon("settings_panorama"))
        self.panorama_button.setIconSize(QSize(16, 16))
        self.panorama_button.setMinimumHeight(33)
        self.panorama_button.hide()
        self.panorama_button.setToolTip("Open Settings Panorama")
        buttons_layout.addWidget(self.panorama_button)


        self.resolution_button = QPushButton(" Resolution Config")
        self.resolution_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.resolution_button.setIcon(get_icon("resolution"))
        self.resolution_button.setIconSize(QSize(16, 16))
        self.resolution_button.setMinimumHeight(33)

        self.resolution_button.setToolTip("Change Resolution")
        buttons_layout.addWidget(self.resolution_button)

        self.window_original_view_button = QPushButton(" Original View Window")
        self.window_original_view_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.window_original_view_button.setIcon(get_icon("original_window"))
        self.window_original_view_button.setIconSize(QSize(16, 16))
        self.window_original_view_button.setMinimumHeight(33)

        self.window_original_view_button.setToolTip("Show Original View Window")
        buttons_layout.addWidget(self.window_original_view_button)

        self.video_list_button = QPushButton(" Recorded Videos")
        self.video_list_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.video_list_button.setIcon(get_icon("recorded"))
        self.video_list_button.setIconSize(QSize(16, 16))
        self.video_list_button.setMinimumHeight(33)

        self.video_list_button.setToolTip("Open Recorded Videos List")
        buttons_layout.addWidget(self.video_list_button)

        self.swapable_button = QPushButton(" Swap Panorama to Anypoint")
        self.swapable_button.setStyleSheet(
            StyleManager.SIDEBAR_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
        )
        self.swapable_button.setIcon(get_icon("swap"))
        self.swapable_button.setIconSize(QSize(16, 16))
        self.swapable_button.setMinimumHeight(33)
        self.swapable_button.setToolTip("Swap Panorama to Anypoint")
        self.swapable_button.hide()
        buttons_layout.addWidget(self.swapable_button)

        # Orientation Feature buttons layout
        orientation_buttons_layout = QHBoxLayout()
        orientation_buttons_layout.setContentsMargins(0, 0, 0, 0)
        orientation_buttons_layout.setSpacing(5)

        # Orientation label
        self.orientation_label = QLabel("Camera Orientation ")
        self.orientation_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        buttons_layout.addWidget(self.orientation_label)

        # Upside button
        self.upside_button = QPushButton("Upside")
        self.upside_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 16px"
        )
        self.upside_button.setIcon(get_icon("up"))  # Ganti dengan icon yang sesuai
        self.upside_button.setIconSize(QSize(16, 16))
        self.upside_button.setMinimumHeight(33)
        self.upside_button.setToolTip("Upside orientation")
        self.upside_button.setEnabled(False)  # Nonaktifkan secara default
        orientation_buttons_layout.addWidget(self.upside_button)

        # Front button
        self.front_button = QPushButton("Front")
        self.front_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 16px"
        )
        self.front_button.setIcon(get_icon("center"))  # Ganti dengan icon yang sesuai
        self.front_button.setIconSize(QSize(16, 16))
        self.front_button.setMinimumHeight(33)

        self.front_button.setToolTip("Front orientation")
        self.front_button.setEnabled(True)  # Aktifkan secara default
        orientation_buttons_layout.addWidget(self.front_button)

        # Downside button
        self.downside_button = QPushButton("Downside")
        self.downside_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 16px"
        )
        self.downside_button.setIcon(get_icon("down"))  # Ganti dengan icon yang sesuai
        self.downside_button.setIconSize(QSize(16, 16))
        self.downside_button.setMinimumHeight(33)

        self.downside_button.setToolTip("Downside orientation")
        self.downside_button.setEnabled(True)  # Aktifkan secara default
        orientation_buttons_layout.addWidget(self.downside_button)

        # Tambahkan layout orientation buttons ke buttons_layout
        buttons_layout.addLayout(orientation_buttons_layout)

        # layout for 3 buttons
        newlayout = QHBoxLayout()
        newlayout.setContentsMargins(0, 0, 0, 0)

        feature_cache_label = QLabel("Cache Feature ")
        feature_cache_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        buttons_layout.addWidget(feature_cache_label)

        self.reset_all_config_button = QPushButton(" Reset")
        self.reset_all_config_button.setStyleSheet(
            StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 16px"
        )
        self.reset_all_config_button.setIcon(get_icon("reset_all"))
        self.reset_all_config_button.setIconSize(QSize(16, 16))
        self.reset_all_config_button.setMinimumHeight(33)

        self.reset_all_config_button.setToolTip("Reset All Configuration")
        newlayout.addWidget(self.reset_all_config_button)

        self.export_button = QPushButton(" Export")
        self.export_button.setStyleSheet(
            StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 16px"
        )
        self.export_button.setIcon(get_icon("export"))
        self.export_button.setIconSize(QSize(16, 16))
        self.export_button.setMinimumHeight(33)

        self.export_button.setToolTip("Export Configuration")
        newlayout.addWidget(self.export_button)

        buttons_layout.addLayout(newlayout)
        device_list_layout.addLayout(buttons_layout)

        self.import_button = QPushButton(" Import")
        self.import_button.setStyleSheet(
            StyleManager.SIDEBAR_SMALL_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 16px"
        )
        self.import_button.setIcon(get_icon("import"))
        self.import_button.setIconSize(QSize(16, 16))
        self.import_button.setMinimumHeight(33)

        self.import_button.setToolTip("Import Configuration")
        newlayout.addWidget(self.import_button)

        # View List section
        self.view_list_label = QLabel("View List")
        self.view_list_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.view_list_label.hide()
        device_list_layout.addWidget(self.view_list_label)

        # Device list scroll area
        self.scroll_area = QScrollArea()
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet(StyleManager.SIDEBAR_CARD_SCROLLBAR_STYLE)
        self.scroll_area.setWidgetResizable(True)

        device_list_layout.addWidget(self.scroll_area, stretch=1)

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

        # Horizontal slider
        self.horizontal_slider = QSlider(Qt.Horizontal)
        self.horizontal_slider.setToolTip("Adjust Video Size")
        self.horizontal_slider.setRange(1, 99)
        self.horizontal_slider.setFixedWidth(1280)
        self.horizontal_slider.setStyleSheet(StyleManager.HORIZONTAL_SLIDER_STYLE + StyleManager.TOOLTIP_STYLE)
        self.horizontal_slider.hide()

        # Vertical slider
        self.vertical_slider = QSlider(Qt.Vertical)
        self.vertical_slider.setToolTip("Adjust Panorama Size")
        self.vertical_slider.setRange(1, 99)
        self.vertical_slider.setFixedHeight(720)
        self.vertical_slider.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Minimum)
        self.vertical_slider.setStyleSheet(StyleManager.VERTICAL_SLIDER_STYLE + StyleManager.TOOLTIP_STYLE)
        self.vertical_slider.hide()

        # playback layout
        self.playback_layout = QHBoxLayout()
        self.playback_layout.setContentsMargins(5, 5, 5, 5)
        self.playback_layout.setSpacing(5)

        self.reverse_button = QPushButton() 
        self.reverse_button.setIcon(get_icon("reverse"))
        self.reverse_button.setIconSize(QSize(24, 24))
        self.reverse_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.reverse_button.setToolTip("Reverse Video")

        self.reverse_button.hide()

        self.reset_video_button = QPushButton()
        self.reset_video_button.setIcon(get_icon("refresh"))
        self.reset_video_button.setIconSize(QSize(24, 24))
        self.reset_video_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.reset_video_button.setToolTip("Reset Video")

        self.reset_video_button.hide()

        self.forward_button = QPushButton()
        self.forward_button.setIcon(get_icon("forward"))
        self.forward_button.setIconSize(QSize(24, 24))
        self.forward_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.forward_button.setToolTip("Forward Video")

        self.forward_button.hide()

        self.fullscreen_button = QPushButton()
        self.fullscreen_button.setIcon(get_icon("fullscreen"))
        self.fullscreen_button.setIconSize(QSize(24, 24))
        self.fullscreen_button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        self.fullscreen_button.setToolTip("Toggle Fullscreen")

        self.fullscreen_button.hide()

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setEnabled(False)
        self.slider.hide()

        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.hide()

        self.playback_layout.addWidget(self.reverse_button)
        self.playback_layout.addWidget(self.reset_video_button)
        self.playback_layout.addWidget(self.forward_button)
        self.playback_layout.addWidget(self.fullscreen_button)
        self.playback_layout.addWidget(self.slider)
        self.playback_layout.addWidget(self.time_label)

        # Build center layout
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
        # self.bottom_bar.setFixedHeight(50)
        bottom_bar_layout = QHBoxLayout(self.bottom_bar)
        bottom_bar_layout.setContentsMargins(10, 10, 10, 10)

        # Set style for tooltips globally
        self.bottom_bar.setStyleSheet(StyleManager.TOOLTIP_STYLE)

        # Start Camera button
        self.btn_start_camera = QPushButton("START CAMERA")
        self.btn_start_camera.setIcon(get_icon("start"))
        self.btn_start_camera.setIconSize(QSize(20, 20))
        self.btn_start_camera.setToolTip("Start/Stop camera streaming")
        self.btn_start_camera.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        bottom_bar_layout.addWidget(self.btn_start_camera)

        # Pause Camera button
        self.btn_pause_camera = QPushButton("PAUSE CAMERA")
        self.btn_pause_camera.setIcon(get_icon("pause"))
        self.btn_pause_camera.setIconSize(QSize(20, 20))
        self.btn_pause_camera.setToolTip("Pause camera streaming temporarily")
        self.btn_pause_camera.setStyleSheet(StyleManager.PLAY_PAUSE_BUTTON_STYLE)
        bottom_bar_layout.addWidget(self.btn_pause_camera)

        # Record button
        self.btn_start_record = QPushButton("START RECORD")
        self.btn_start_record.setIcon(get_icon("record"))
        self.btn_start_record.setIconSize(QSize(20, 20))
        self.btn_start_record.setToolTip("Start/Stop video recording")
        self.btn_start_record.setStyleSheet(StyleManager.ON_BUTTON_STYLE)  # Default ON/OFF style
        bottom_bar_layout.addWidget(self.btn_start_record)

        # Original Mode button
        self.btn_original_mode = QPushButton(" ORIGINAL MODE")
        self.btn_original_mode.setIcon(get_icon("original"))
        self.btn_original_mode.setIconSize(QSize(20, 20))
        self.btn_original_mode.setToolTip("Switch to original camera view")
        self.btn_original_mode.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        bottom_bar_layout.addWidget(self.btn_original_mode)

        # Discussion Mode button
        self.btn_discussion_mode = QPushButton(" DISCUSSION MODE")
        self.btn_discussion_mode.setIcon(get_icon("discussion2"))
        self.btn_discussion_mode.setIconSize(QSize(20, 20))
        self.btn_discussion_mode.setToolTip("Discussion view mode with multiple participants")
        self.btn_discussion_mode.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        bottom_bar_layout.addWidget(self.btn_discussion_mode)

        # Global Mode button
        self.btn_global_mode = QPushButton(" GLOBAL MODE")
        self.btn_global_mode.setIcon(get_icon("global"))
        self.btn_global_mode.setIconSize(QSize(20, 20))
        self.btn_global_mode.setToolTip("Global view mode showing wide angle")
        self.btn_global_mode.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        bottom_bar_layout.addWidget(self.btn_global_mode)

        # Patrol Mode button
        self.btn_patrol_mode = QPushButton(" PATROL MODE")
        self.btn_patrol_mode.setIcon(get_icon("patrol"))
        self.btn_patrol_mode.setIconSize(QSize(20, 20))
        self.btn_patrol_mode.setToolTip("Automatic patrol view mode")
        self.btn_patrol_mode.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)

        bottom_bar_layout.addWidget(self.btn_patrol_mode)

        # Presentation Mode button
        self.btn_presentation = QPushButton(" PRESENTATION")
        self.btn_presentation.setIcon(get_icon("presentation"))
        self.btn_presentation.setIconSize(QSize(20, 20))
        self.btn_presentation.setToolTip("Presentation view mode focusing on speaker")
        self.btn_presentation.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)

        bottom_bar_layout.addWidget(self.btn_presentation)

        self.btn_presentation.hide()
        self.btn_original_mode.hide()
        self.btn_discussion_mode.hide()
        self.btn_global_mode.hide()
        self.btn_patrol_mode.hide()

        # Panorama visibility toggle
        self.remove_panorama_button = QPushButton("Panorama Show")
        self.remove_panorama_button.setIcon(get_icon("visible"))
        self.remove_panorama_button.setIconSize(QSize(20, 20))
        self.remove_panorama_button.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
        self.remove_panorama_button.setToolTip("Toggle panorama visibility")
        bottom_bar_layout.addWidget(self.remove_panorama_button)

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

        self.limit_dropdown.hide()
        bottom_bar_layout.addWidget(self.limit_dropdown)

        # Config button
        self.config_button = QPushButton(" Config")
        self.config_button.setIcon(get_icon("configuration"))
        self.config_button.setIconSize(QSize(20, 20))
        self.config_button.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        self.config_button.setToolTip("Open configuration settings")
        bottom_bar_layout.addWidget(self.config_button)
        self.config_button.hide()

        # AI Tracking button
        self.ai_tracking = QPushButton("AI Tracking (OFF)")
        self.ai_tracking.setIcon(get_icon("ai"))
        self.ai_tracking.setIconSize(QSize(20, 20))
        self.ai_tracking.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
        self.ai_tracking.setToolTip("Toggle AI tracking feature")
        self.ai_tracking.hide()
        bottom_bar_layout.addWidget(self.ai_tracking)

        main_layout.addWidget(self.bottom_bar)

        # Simpan referensinya biar tidak di-GC
        self.sc_fullscreen = QShortcut(QKeySequence(Qt.Key_F11), MainWindow)
        self.sc_fullscreen.setContext(Qt.WindowShortcut)  # atau Qt.ApplicationShortcut jika mau global


        self.sc_escape = QShortcut(QKeySequence(Qt.Key_Escape), MainWindow)
        self.sc_escape.setContext(Qt.WindowShortcut)

        self.btn_pause_camera.hide()
        self.btn_start_record.hide()
        MainWindow.closeEvent = self._on_mainwindow_close

    def _on_mainwindow_close(self, event):
        # Kalau sudah dalam proses menutup, langsung terima saja agar tidak muncul dialog lagi
        if getattr(self, "_closing_in_progress", False):
            event.accept()
            return

        # Tampilkan dialog konfirmasi
        confirm = QMessageBox(self.window_primary)
        confirm.setStyleSheet(StyleManager.ALERT_STYLE)
        confirm.setWindowTitle("Confirmation")
        confirm.setText("Are you sure want to close the application?")
        confirm.setWindowFlags(confirm.windowFlags() | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        confirm.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        confirm.setDefaultButton(QMessageBox.No)

        if confirm.exec() == QMessageBox.No:
            event.ignore()
            return

        # Mulai proses penutupan (set flag)
        self._closing_in_progress = True

        # Cleanup opsional
        try:
            worker = getattr(self, "worker", None)
            if worker and worker.isRunning():
                if getattr(worker, "record_status", None) is not None:
                    worker.stop_recording()
                worker.stop()
                worker.wait()
                worker.deleteLater()
                self.worker = None

            if hasattr(self, "destroy_window_original_view"):
                self.destroy_window_original_view()
            if hasattr(self, "hide_playback_layout"):
                self.hide_playback_layout()
        except Exception as e:
            logger.exception("Cleanup error on close: %s", e)

        # Lanjutkan penutupan
        event.accept()