from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, Property
from PySide6.QtGui import QFont, QFontDatabase, QIcon, QPixmap
from src.controller.icons.icon_controller import get_icon
import os
import sys
from typing import Optional

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, Property
from PySide6.QtGui import QFont, QFontDatabase, QIcon, QPixmap
from typing import Optional
import os
import sys


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


class WelcomeScreenView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Layout utama
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Layout tengah untuk konten
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(20, 20, 20, 20)
        center_layout.setSpacing(15)
        
        # Icon
        icon_label = QLabel()
        icon = get_icon("moil", select="icon")  # QIcon

        if not icon.isNull():
            pixmap = icon.pixmap(200, 200)
            icon_label.setPixmap(pixmap)
            icon_label.setAlignment(Qt.AlignCenter)

        # Font setup
        font_db = QFontDatabase()
        rampart_id = font_db.addApplicationFont(resource_path("assets/fonts/RampartOne-Regular.ttf"))
        if rampart_id != -1:
            rampart_family = font_db.applicationFontFamilies(rampart_id)[0]
        else:
            rampart_family = "Arial"

        # Title
        title_label = QLabel("MOIL MEET")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont(rampart_family, 58) 
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")

        # Subtitle
        subtitle_label = QLabel("Perseverance Technology")
        subtitle_label.setAlignment(Qt.AlignCenter)
        font = subtitle_label.font()
        font.setPointSize(14)
        subtitle_label.setFont(font)
        subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")

        # Add widgets to layout
        center_layout.addStretch()
        center_layout.addWidget(icon_label, alignment=Qt.AlignCenter)
        center_layout.addWidget(title_label, alignment=Qt.AlignCenter)
        center_layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)
        center_layout.addStretch()
        
        # Add center widget to main layout
        main_layout.addWidget(center_widget)