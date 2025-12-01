import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLabel, QPushButton, QComboBox, 
                               QGroupBox, QScrollArea, QFrame, QSpacerItem, 
                               QSizePolicy, QMessageBox)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QIcon, QPixmap, QPainter, QColor, QLinearGradient
from models.styles import StyleManager

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QSpacerItem, QSizePolicy, QFrame, QGroupBox, QGridLayout, QComboBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QMouseEvent, QPainter, QColor, QPen


class CustomTitleBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setFixedHeight(40)
        

        self.setFrameStyle(QFrame.NoFrame)
        self.setStyleSheet("""
            CustomTitleBar {
                background-color: white;
                border-bottom: 1px solid #cccccc;
            }
        """)
        
        # Pastikan properti ini diatur
        self.setAttribute(Qt.WA_StyledBackground, True)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 0, 10, 0)
        main_layout.setSpacing(8)

        # Container untuk tombol kiri
        left_container = QWidget()
        left_layout = QHBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        self.btn_close = self.create_window_button("#FF5F57")
        self.btn_minimize = self.create_window_button("#FEBC2E")
        self.btn_maximize = self.create_window_button("#2EC748")
        
        left_layout.addWidget(self.btn_close)
        left_layout.addWidget(self.btn_minimize)
        left_layout.addWidget(self.btn_maximize)
        left_layout.addStretch()

        # Container untuk judul
        title_container = QFrame()
        title_container.setStyleSheet("background: white;")
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        
        self.title_label = QLabel("Moil Meet")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("""
            color: #333333; 
            font-weight: bold;
            font-size: 14px;
        """)
        title_layout.addWidget(self.title_label)

        # Tambahkan ke main layout
        main_layout.addWidget(left_container)
        main_layout.addWidget(title_container, 1)  # Faktor 1 agar mengisi ruang
        main_layout.addStretch()

        # Connect signals
        self.btn_close.clicked.connect(self.parent.close)
        self.btn_minimize.clicked.connect(self.parent.showMinimized)
        self.btn_maximize.clicked.connect(self.toggle_maximize)

    def create_window_button(self, color):
        btn = QPushButton()
        btn.setFixedSize(16, 16)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border-radius: 8px;
                color: white;
                font-size: 10px;
                font-weight: bold;
                padding: 0;
                margin: 0;
            }}
            QPushButton:hover {{
                opacity: 0.9;
            }}
        """)
        return btn

    def toggle_maximize(self):
        if self.parent.isMaximized():
            self.parent.showNormal()
        else:
            self.parent.showMaximized()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.parent.drag_position = event.globalPosition().toPoint() - self.parent.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() & Qt.LeftButton:
            self.parent.move(event.globalPosition().toPoint() - self.parent.drag_position)
            event.accept()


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
        main_layout.setContentsMargins(0, 0, 0, 0)  # HAPUS margin utama
        main_layout.setSpacing(0)  # HAPUS spacing utama

        # Tambahkan title bar
        main_layout.addWidget(self.title_bar)

        # Content area
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)  # HAPUS margin content
        content_layout.setSpacing(0)  # HAPUS spacing content

        # Left panel - Camera and History
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)  
        left_layout.setContentsMargins(20,20,20,20)
        left_layout.setSpacing(20)  
        left_panel.setStyleSheet("""
            background-color: #4B4B4B;
            margin: 0px;
            padding: 0px;
        """)

        camera_layout = QVBoxLayout()
        camera_layout.setSpacing(5)
        camera_label = QLabel("Camera")
        camera_label.setStyleSheet("color : white;""font-size: 16px; font-weight: bold; margin-bottom: 0px; padding-bottom: 0px;")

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
        media_source_layout.setHorizontalSpacing(15)  # Atur spacing horizontal
        media_source_layout.setVerticalSpacing(10)    # Atur spacing vertikal
        media_source_layout.setColumnStretch(0, 1)    # Kolom 0 (label) stretch factor 1
        media_source_layout.setColumnStretch(1, 2)    # Kolom 1 (input) stretch factor 2

        media_source_label = QLabel("Media Source :")
        device_label = QLabel("Device :")
        camera_param_label = QLabel("Camera Parameter :")

        media_source_combo = QComboBox()
        media_source_combo.addItems(["Camera", "Video File", "RTSP Stream"])
        device_layout = QHBoxLayout()
        device_combo = QComboBox()
        device_combo.addItems(["Device 1", "Device 2", "Device 3"])
        device_refresh_btn = QPushButton("Refresh")
        device_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #4682B4;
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
                background-color: #2E8B57;
                color: white;
                font-size: 16px;
                padding: 8px;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #3CB371;
            }
        """)

        camera_layout.addWidget(camera_label)
        camera_layout.addWidget(media_source)
        camera_layout.addWidget(start_camera_btn)


        history_layout = QVBoxLayout()
        history_layout.setSpacing(5)

        history_label = QLabel("History")
        history_label.setStyleSheet("color : white;""font-size: 16px; font-weight: bold; margin-bottom: 0px; padding-bottom: 0px;")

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
        history_box_layout.addWidget(QLabel("History Item 1"))
        history_box_layout.addWidget(QLabel("History Item 2"))

        history_layout.addWidget(history_label)
        history_layout.addWidget(history_box)

        # Contoh konten
        left_layout.addLayout(camera_layout)
        left_layout.addLayout(history_layout)
        left_layout.addStretch()

        # Right panel (contoh)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)  # HAPUS margin kanan
        right_layout.setSpacing(0)  # HAPUS spacing kanan
        right_panel.setStyleSheet("""
            background-color: #2B2B2B;
            margin: 0px;
            padding: 0px;
        """)
        right_layout.addWidget(QLabel("Main Video Area"))

        # Tambahkan panel ke content layout dengan stretch factor yang sama
        content_layout.addWidget(left_panel, 1)  # Stretch factor 1
        content_layout.addWidget(right_panel, 1)  # Stretch factor 1

        main_layout.addWidget(content_widget)
        self.setCentralWidget(main_widget)
        self.resize(1000, 600)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and not self.title_bar.underMouse():
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() & Qt.LeftButton and self.drag_position is not None:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()


