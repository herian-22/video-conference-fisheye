import sys
import os
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from src.controller.components.mouse_event_frame_controller import MouseEventFrameController
from src.controller.rightbar.anypoint_settings_controller import AnypointSettingsController
from src.controller.rightbar.panorama_setting_controller import PanoramaSettingController
from src.controller.rightbar.perspective_transform_controller import PerspectiveTransformController
from src.view.topbar.tittle_bar_view import CustomTitleBar
from src.view.leftbar.left_menu_bar_view import LeftMenuBar
from src.view.leftbar.camera_orientation_view import CameraOrientationPanel
from src.view.leftbar.camera_view import CameraViewPanel
from src.view.leftbar.modes_view import ModesPanel
from src.view.leftbar.recorded_videos_view import RecordedVideosPanel
from src.view.leftbar.cache_view import CachePanel
from src.view.leftbar.about_view import AboutPanel

from src.view.rightbar.right_menu_bar_view import RightMenuBar
from src.view.rightbar.view_list_view import ViewListPanel
from src.view.rightbar.anypoint_settings_view import AnypointSettingsPanel
from src.view.rightbar.panorama_settings_view import ViewPanoramaSettingPanel
from src.view.rightbar.perspective_transformation_view import ViewTransformSettingPanel
from src.view.rightbar.original_fisheye_view import ViewOriginalImagePanel
from src.view.components.video_playback_view import PlaybackControl
from src.view.components.start_menu_view import StartMenuView
from src.view.components.start_logo_view import WelcomeScreenView
from src.view.components.dialog_loading import LoadingDialog
from src.view.components.record_timer_view import RecordTimerOverlay
from src.view.components.style_view import StyleManager

from src.controller.leftbar.about_menu_controller import AboutMenuController
from src.controller.icons.icon_controller import get_icon
from src.controller.components.camera_controller import CameraController
from src.controller.leftbar.mode_controller import ModeController
from src.controller.leftbar.camera_orientation_controller import CameraOrientationController
from src.controller.leftbar.cache_menu_controller import CacheMenuController
from src.controller.leftbar.recorded_videos_controller import RecordedVideosController
from src.controller.rightbar.view_list_controller import ViewListController
from src.controller.rightbar.original_image_controller import OriginalImageController


class UiMainWindow(object):
    """Class untuk setup UI, tidak mengandung logic bisnis."""

    def setup_ui(self, main_window):
        """Setup UI untuk main window."""
        self.main_window = main_window
        main_window.setObjectName("MainWindow")
        main_window.resize(1920, 1080)
        main_window.setWindowIcon(get_icon("moil"))
        main_window.setWindowTitle(
            "Fisheye Video Conference System - Moil Meet")
        main_window.setWindowFlags(Qt.FramelessWindowHint)

        # Custom title bar
        self.title_bar = CustomTitleBar(main_window)
        self.title_bar.setFixedHeight(40)

        # Main container
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Add title bar to main layout
        main_layout.addWidget(self.title_bar)

        # Content area
        content_widget = QWidget()
        self.content_layout = QHBoxLayout(content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)
        content_widget.setStyleSheet("background-color: #2B2B2B;")

        # Left sidebar
        self.left_bar = LeftMenuBar()
        self.left_bar.hide()
        self.left_bar.setObjectName("LeftMenuBar")
        self.left_bar.setStyleSheet("""
            #LeftMenuBar {
                background-color: #4B4B4B;
            }
        """)

        # Right sidebar
        self.right_bar = RightMenuBar()
        self.right_bar.hide()

        # Left panel (berisi start menu)
        self.left_panel = QWidget()
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(20)
        self.left_panel.setStyleSheet("""
            background-color: #4B4B4B;
            margin: 0px;
            padding: 0px;
        """)

        # leftbar menus panel
        # Camera Orientation Menu
        self.camera_orientation_menu = CameraOrientationPanel()
        self.camera_orientation_menu_controller = CameraOrientationController(self.camera_orientation_menu)
        left_layout.addWidget(self.camera_orientation_menu)
        self.camera_orientation_menu.hide()

        # Camera View Menu
        self.camera_view_menu = CameraViewPanel()
        self.camera_view_menu_controller = CameraController(self.camera_view_menu)
        left_layout.addWidget(self.camera_view_menu)
        self.camera_view_menu.hide()

        # Modes Menu
        self.modes_view_menu = ModesPanel()
        self.modes_view_menu_controller = ModeController(self.modes_view_menu)
        left_layout.addWidget(self.modes_view_menu)
        self.modes_view_menu.hide()

        # Recorded Videos Menu
        self.record_view_menu = RecordedVideosPanel()
        self.record_view_menu_controller = RecordedVideosController(self.record_view_menu)
        left_layout.addWidget(self.record_view_menu)
        self.record_view_menu.hide()

        # Cache Menu
        self.cache_view_menu = CachePanel()
        self.cache_view_menu_controller = CacheMenuController(self.cache_view_menu)
        left_layout.addWidget(self.cache_view_menu)
        self.cache_view_menu.hide()

        # About Layout
        self.about_view_menu = AboutPanel()
        self.about_view_menu_controller = AboutMenuController(self.about_view_menu)
        left_layout.addWidget(self.about_view_menu)
        self.about_view_menu.hide()

        self.start_panel = QWidget()
        start_layout = QVBoxLayout(self.start_panel)
        start_layout.setContentsMargins(42, 42, 42, 42)
        start_layout.setSpacing(20)
        self.start_panel.setStyleSheet("""
            background-color: #4B4B4B;
            margin: 0px;
            padding: 0px;
        """)
        # Start menu view
        self.start_menu_view = StartMenuView()
        self.start_menu_controller = CameraController(self.start_menu_view)
        start_layout.addWidget(self.start_menu_view)

        # Center/main panel
        self.center_panel = QWidget()
        center_layout = QVBoxLayout(self.center_panel)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        self.center_panel.setStyleSheet("""
            background-color: #333333;
            margin: 0px;
            padding: 0px;
        """)

        # Welcome screen
        self.welcome_screen = WelcomeScreenView()
        center_layout.addWidget(self.welcome_screen, alignment=Qt.AlignCenter)
        self.welcome_screen.show()

        # Video container dengan playback
        self.video_playback_container = QWidget()
        video_playback_layout = QVBoxLayout(self.video_playback_container)
        video_playback_layout.setContentsMargins(0, 12, 0, 0)
        video_playback_layout.setSpacing(0)

        # Video container untuk menampilkan video
        self.video_display_container = QWidget()
        video_display_layout = QVBoxLayout(self.video_display_container)
        video_display_layout.setContentsMargins(0, 0, 0, 0)
        video_display_layout.setSpacing(0)
        video_display_layout.setAlignment(Qt.AlignCenter)

        self.video_container = MouseEventFrameController("Waiting for video...")
        self.dialog_loading = LoadingDialog()
        video_display_layout.addWidget(self.dialog_loading, alignment=Qt.AlignCenter)
        video_display_layout.addWidget(self.video_container, alignment=Qt.AlignCenter)
        self.dialog_loading.hide()
        self.video_container.hide()

        video_playback_layout.addWidget(self.video_display_container, 1)  # Stretch factor 1
        self.video_playback_container.hide()

        # Playback control container (akan berada di bawah video)
        self.playback_container = QWidget()
        playback_container_layout = QHBoxLayout(self.playback_container)
        playback_container_layout.setContentsMargins(10, 5, 10, 10)
        playback_container_layout.setSpacing(5)

        self.playback_control = PlaybackControl()
        self.playback_control.hide()

        playback_container_layout.addWidget(self.playback_control)

        video_playback_layout.addWidget(self.playback_container)

        self.record_timer_overlay = RecordTimerOverlay(self.video_container)

        center_layout.addWidget(self.video_playback_container)

        # Right panel
        self.right_panel = QWidget()
        self.right_layout = QVBoxLayout(self.right_panel)
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(0)
        self.right_panel.setStyleSheet("""
            background-color: #4B4B4B;
            margin: 0px;
            padding: 0px;
        """)

        # view
        self.view_list_menu = ViewListPanel()
        self.view_list_menu_controller = ViewListController(self.view_list_menu)
        self.right_layout.addWidget(self.view_list_menu)
        self.view_list_menu.hide()

        # Anypoint Settings Panel
        self.anypoint_view_menu = AnypointSettingsPanel()
        self.anypoint_view_controller = AnypointSettingsController(self.anypoint_view_menu)
        self.right_layout.addWidget(self.anypoint_view_menu)
        self.anypoint_view_menu.hide()

        # Panorama Settings Panel
        self.panorama_setting_menu = ViewPanoramaSettingPanel()
        self.panorama_setting_controller = PanoramaSettingController(self.panorama_setting_menu)
        self.right_layout.addWidget(self.panorama_setting_menu)
        self.panorama_setting_menu.hide()

        # Transform Settings Panel
        self.transform_seting_menu = ViewTransformSettingPanel()
        self.trasform_setting_controller = PerspectiveTransformController(self.transform_seting_menu)
        self.right_layout.addWidget(self.transform_seting_menu)
        self.transform_seting_menu.hide()
        
        # Transform Settings Panel
        self.original_view_menu = ViewOriginalImagePanel()
        self.original_image_controller = OriginalImageController(self.original_view_menu)
        self.right_layout.addWidget(self.original_view_menu)
        self.original_view_menu.hide()

        # Add panels to content layout
        self.content_layout.addWidget(self.left_bar)
        self.content_layout.addWidget(self.left_panel)
        self.content_layout.addWidget(self.start_panel)
        self.content_layout.addWidget(self.center_panel, 1)  # Stretch factor 1
        self.content_layout.addWidget(self.right_panel)
        self.content_layout.addWidget(self.right_bar)

        main_layout.addWidget(content_widget)
        main_window.setCentralWidget(main_widget)

