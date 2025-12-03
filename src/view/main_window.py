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
from src.view.topbar.tittle_bar_view import CustomTitleBar
from src.controller.icons.icon_controller import get_icon
from src.view.leftbar.left_menu_bar_view import LeftMenuBar
from src.view.rightbar.right_menu_bar_view import RightMenuBar
from src.view.components.start_menu_view import StartMenuView

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setWindowTitle("Moil Meet")
        self.drag_position = None

        # Buat custom title bar
        self.title_bar = CustomTitleBar(self)
        self.title_bar.setFixedHeight(40)

        # Main container
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)  
        main_layout.setSpacing(0)  

        # Tambahkan title bar
        main_layout.addWidget(self.title_bar)

        # Content area
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)  
        content_layout.setSpacing(0)  

        # Left sidebar
        left_bar = LeftMenuBar()
        content_layout.addWidget(left_bar)

        # Right sidebar
        right_bar = RightMenuBar()

        # left panel
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel) 
        left_layout.setContentsMargins(42, 42, 42, 42)
        left_layout.setSpacing(20)  
        left_panel.setStyleSheet("""
            background-color: #4B4B4B;
            margin: 0px;
            padding: 0px;
        """)

        start_menu = StartMenuView()
        left_layout.addWidget(start_menu)

        
        # center/main panel
        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        center_panel.setStyleSheet("""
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
        rampart_id = font_db.addApplicationFont(resource_path("assets/fonts/RampartOne-Regular.ttf"))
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

        #  right panel
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        right_panel.setStyleSheet("""
            background-color: #2B2B2B;
            margin: 0px;
            padding: 0px;
        """)

        # add panels to content layout
        content_layout.addWidget(left_bar)
        content_layout.addWidget(left_panel)
        content_layout.addWidget(center_panel, 1)
        content_layout.addWidget(right_panel)
        content_layout.addWidget(right_bar)

        main_layout.addWidget(content_widget)

        
        self.setCentralWidget(main_widget)
        self.resize(1000, 600)