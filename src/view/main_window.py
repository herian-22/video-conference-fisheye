from src.view.components.start_logo_view import WelcomeScreenView
from src.controller.icons.icon_controller import get_icon
import random
import sys
import os
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QLabel, QPushButton, QComboBox,
                               QGroupBox, QScrollArea, QFrame, QSpacerItem,
                               QSizePolicy, QMessageBox)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QIcon, QPixmap, QPainter, QColor, QLinearGradient, QFontDatabase

from src.models.icons.icon_models import resource_path
from src.models.styles import StyleManager

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QSpacerItem, QSizePolicy, QFrame, QGroupBox, QGridLayout, QComboBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QMouseEvent, QPainter, QColor, QPen

from src.view.components.history_item_layout_view import HistoryItemLayoutView
from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout
from PySide6.QtCore import Qt
from src.view.topbar.tittle_bar_view import CustomTitleBar
from src.view.leftbar.left_menu_bar_view import LeftMenuBar
from src.view.rightbar.right_menu_bar_view import RightMenuBar
from src.view.components.start_menu_view import StartMenuView
from src.view.components.style_view import StyleManager


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setWindowTitle("Moil Meet")
        self.drag_position = None

        # Buat custom title bar
        self.title_bar = CustomTitleBar(self)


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
        main_window.showMaximized()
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
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        self.content_layout = QHBoxLayout(content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)

        # Left sidebar
        self.left_bar = LeftMenuBar()
        self.left_bar.hide()

        # Right sidebar
        self.right_bar = RightMenuBar()
        self.right_bar.hide()

        # left panel
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        # Left panel (berisi start menu)
        self.left_panel = QWidget()
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(42, 42, 42, 42)
        left_layout.setSpacing(20)
        left_panel.setStyleSheet(StyleManager.LEFT_LAYOUT_START_APP_STYLE)
        left_layout.setSpacing(20)
        self.left_panel.setStyleSheet("""
            background-color: #4B4B4B;
            margin: 0px;
            padding: 0px;
        """)

        start_menu = StartMenuView()
        left_layout.addWidget(start_menu)

        # center/main panel
        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        # Start menu view
        self.start_menu = StartMenuView()
        left_layout.addWidget(self.start_menu)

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

        icon_label = QLabel()
        icon = get_icon("moil", select="icon")  # QIcon

        if not icon.isNull():
            pixmap = icon.pixmap(200, 200)
            icon_label.setPixmap(pixmap)

        icon_label.setAlignment(Qt.AlignCenter)

        font_db = QFontDatabase()
        rampart_id = font_db.addApplicationFont(
            resource_path("assets/fonts/RampartOne-Regular.ttf"))
        if rampart_id != -1:
            rampart_family = font_db.applicationFontFamilies(rampart_id)[0]
        else:
            rampart_family = "Arial"

        title_label = QLabel("MOIL MEET")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont(rampart_family, 58)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")

        subtitle_label = QLabel("Perseverance Technology")
        subtitle_label.setAlignment(Qt.AlignCenter)
        font = subtitle_label.font()
        font.setPointSize(14)
        subtitle_label.setFont(font)
        subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")

        center_layout.addStretch()
        center_layout.addWidget(icon_label, alignment=Qt.AlignCenter)
        center_layout.addWidget(title_label, alignment=Qt.AlignCenter)
        center_layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)
        center_layout.addStretch()
        # Welcome screen
        self.welcome_screen = WelcomeScreenView()
        center_layout.addWidget(self.welcome_screen, alignment=Qt.AlignCenter)

        # Right panel
        self.right_panel = QWidget()
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        self.right_panel.setStyleSheet("""
            background-color: #2B2B2B;
            margin: 0px;
            padding: 0px;
        """)

        # Add panels to content layout
        self.content_layout.addWidget(self.left_bar)
        self.content_layout.addWidget(self.left_panel)
        self.content_layout.addWidget(self.center_panel, 1)  # Stretch factor 1
        self.content_layout.addWidget(self.right_panel)
        self.content_layout.addWidget(self.right_bar)

        main_layout.addWidget(content_widget)

        self.setCentralWidget(main_widget)
        self.resize(1000, 600)

        main_window.setCentralWidget(main_widget)
