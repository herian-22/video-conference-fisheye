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

def create_sidebar_button(text: str) -> QPushButton:
    """Buat tombol kecil untuk sidebar kiri."""
    btn = QPushButton(text)
    btn.setFixedSize(24, 24)
    # btn.setStyleSheet(SIDEBAR_BUTTON_STYLE)
    return btn

class LeftModesBar(QWidget):
    """
    Sidebar ikon kecil di kiri.
    Expose:
        self.btn_camera  -> dipakai controller untuk toggle Camera Orientation.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(10)

        # ikon utama – yang penting ada ikon kamera
        self.btn_camera = create_sidebar_button("📷")
        self.btn_camera.setCheckable(True)  # bisa punya state aktif

        btn_grid = create_sidebar_button("▦")
        btn_file = create_sidebar_button("📁")
        btn_sync = create_sidebar_button("🔁")
        btn_info = create_sidebar_button("ⓘ")

        layout.addWidget(self.btn_camera)
        layout.addWidget(btn_grid)
        layout.addWidget(btn_file)
        layout.addWidget(btn_sync)
        layout.addStretch()
        layout.addWidget(btn_info)

        self.setFixedWidth(30)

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
        left_bar = LeftModesBar()
        self.btn_camera = left_bar.btn_camera    # expose ke controller
        content_layout.addWidget(left_bar)

        # Right sidebar
        right_bar = build_sidebar(right=True)


        # Left panel - Camera and History
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel) 
        left_layout.setContentsMargins(42, 42, 42, 42)
        left_layout.setSpacing(20)  
        left_panel.setStyleSheet("""
            background-color: #4B4B4B;
            margin: 0px;
            padding: 0px;
        """)

        # Camera section
        camera_layout = QVBoxLayout()
        camera_layout.setSpacing(5)
        camera_label = QLabel("Camera")
        camera_label.setStyleSheet("color : white; font-size: 16px; font-weight: bold; margin-bottom: 0px; padding-bottom: 0px;")

        media_source = QGroupBox()
        media_source.setStyleSheet("""
            QGroupBox {
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: 1px solid white;
                border-radius: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 3px;
            }
        """)
        media_source_layout = QGridLayout(media_source)
        media_source_layout.setHorizontalSpacing(15)
        media_source_layout.setVerticalSpacing(10)
        media_source_layout.setColumnStretch(0, 1)
        media_source_layout.setColumnStretch(1, 2)

        media_source_label = QLabel("Media Source :")
        device_label = QLabel("Device :")
        camera_param_label = QLabel("Camera Parameter :")

        media_source_combo = QComboBox()
        media_source_combo.setStyleSheet("""
            QComboBox {
                background-color: #6E6E6E;
                color: white;
                font-size: 14px;
                padding: 4px;
                border: none;
                border-radius: 6px;
            }
            QComboBox:hover {
                background-color: #7F7F7F;
            }
        """)
        media_source_combo.addItems(["Camera", "Video File", "RTSP Stream"])
        
        device_layout = QHBoxLayout()
        device_combo = QComboBox()
        device_combo.addItems(["Device 1", "Device 2", "Device 3"])
        device_refresh_btn = QPushButton()
        device_refresh_btn.setIcon(get_icon("refresh"))
        device_refresh_btn.setIconSize(QSize(18, 18))
        device_refresh_btn.setFixedSize(50, 28)
        device_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #0069A8;
                color: white;
                font-size: 14px;
                padding: 6px;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #5A9BD5;
            }
        """)
        device_layout.addWidget(device_combo)
        device_layout.addWidget(device_refresh_btn)
        
        camera_param_combo = QComboBox()
        camera_param_combo.addItems(["Default", "High Quality", "Low Latency"])

        # Tambahkan ke grid
        media_source_layout.addWidget(media_source_label, 0, 0)
        media_source_layout.addWidget(media_source_combo, 0, 1)
        media_source_layout.addWidget(device_label, 1, 0)
        media_source_layout.addLayout(device_layout, 1, 1)
        media_source_layout.addWidget(camera_param_label, 2, 0)
        media_source_layout.addWidget(camera_param_combo, 2, 1)

        # Atur alignment untuk kolom input
        media_source_layout.setColumnMinimumWidth(1, 200)

        start_camera_btn = QPushButton("Start Camera")
        start_camera_btn.setStyleSheet("""
            QPushButton {
                background-color: #0069A8;
                color: white;
                font-size: 16px;
                padding: 8px;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #5A9BD5;
            }
        """)

        camera_layout.addWidget(camera_label)
        camera_layout.addWidget(media_source)
        camera_layout.addWidget(start_camera_btn)

        history_layout = QVBoxLayout()
        history_layout.setSpacing(5)

        history_label = QLabel("History")
        history_label.setStyleSheet("""
            color : white;
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 0px;
            padding-bottom: 0px;
        """)

        history_box = QGroupBox()
        history_box.setStyleSheet("""
                    QGroupBox {
                        color: white;
                        font-size: 14px;
                        font-weight: bold;
                        border: 1px solid white;
                        border-radius: 5px;
                    }
                    """)

        history_box_layout = QVBoxLayout(history_box)
        history_box_layout.setContentsMargins(8, 8, 8, 8)
        history_box_layout.setSpacing(6)

        # ===== CONTOH DATA HISTORY =====
        items = [
            ("Conference Room 1", "Camera: LRCP_ABCD_1"),
            ("Conference Room 2", "Camera: LRCP_ABCD_2"),
            ("Conference Room 3", "Camera: LRCP_ABCD_3"),
            ("Conference Room 4", "Camera: LRCP_ABCD_4"),
        ]

        for title, subtitle in items:
            history_list = HistoryItemLayoutView(title, subtitle)
            history_list.clicked.connect(lambda t=title: print("Clicked history:", t))
            history_box_layout.addWidget(history_list)

        # kalau mau ada spacer di bawah supaya rapi
        history_box_layout.addStretch()

        history_layout.addWidget(history_label)
        history_layout.addWidget(history_box)

        left_layout.addStretch()
        left_layout.addLayout(camera_layout)
        left_layout.addLayout(history_layout)
        left_layout.addStretch()

        # RIGHT PANEL
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        right_panel.setStyleSheet("""
            background-color: #2B2B2B;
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
        title_font = QFont(rampart_family, 58)  # ubah size sesuai selera
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")

        subtitle_label = QLabel("Perseverance Technology")
        subtitle_label.setAlignment(Qt.AlignCenter)
        font = subtitle_label.font()
        font.setPointSize(14)
        subtitle_label.setFont(font)
        subtitle_label.setStyleSheet("color: rgba(255, 255, 255, 0.4);")

        # ===== SUSUN DI LAYOUT (TENGAH VERTIKAL) =====
        right_layout.addStretch()
        right_layout.addWidget(icon_label, alignment=Qt.AlignCenter)
        right_layout.addWidget(title_label, alignment=Qt.AlignCenter)
        right_layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)
        right_layout.addStretch()

        # Tambahkan panel ke content layout dengan stretch factor yang sama
        content_layout.addWidget(left_panel, 1)
        content_layout.addWidget(right_panel, 1)

        content_layout.addWidget(right_bar)

        main_layout.addWidget(content_widget)

        
        self.setCentralWidget(main_widget)
        self.resize(1000, 600)



# Jika ingin menambahkan fungsi build_sidebar (opsional)
def build_sidebar(right: bool = False) -> QWidget:
    """Sidebar kiri/kanan dengan beberapa tombol ikon."""
    sidebar = QWidget()
    sidebar_layout = QVBoxLayout(sidebar)
    sidebar_layout.setContentsMargins(5, 20, 5, 20)
    sidebar_layout.setSpacing(10)

    if not right:
        buttons = ["☰", "■", "⟳", "📁", "💾"]
    else:
        buttons = ["⚙", "👤", "📷", "🔇"]

    for text in buttons:
        sidebar_layout.addWidget(create_sidebar_button(text))

    sidebar_layout.addStretch()
    sidebar.setFixedWidth(60)
    return sidebar