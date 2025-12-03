import random
import sys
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
from src.view.topbar.custom_tittle_bar import CustomTitleBar
from src.controller.icons.icon_controller import get_icon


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
        media_source_layout.setHorizontalSpacing(15)
        media_source_layout.setVerticalSpacing(10)
        media_source_layout.setColumnStretch(0, 1)
        media_source_layout.setColumnStretch(1, 2)

        media_source_label = QLabel("Media Source :")
        device_label = QLabel("Device :")
        camera_param_label = QLabel("Camera Parameter :")

        media_source_combo = QComboBox()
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
            history_box_layout.addWidget(self.create_history_item(title, subtitle))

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

    def get_initials(self, title: str) -> str:
        """
        Ambil 2 huruf:
        - Kalau 2 kata atau lebih → huruf pertama dari 2 kata pertama
        - Kalau 1 kata → 2 huruf pertama kata tsb
        """
        if not title:
            return "??"

        words = title.strip().split()
        if len(words) >= 2:
            return (words[0][0] + words[1][0]).upper()
        else:
            w = words[0]
            if len(w) >= 2:
                return (w[0] + w[1]).upper()
            return w[0].upper()

    def random_gradient_style(self) -> str:
        """
        Bikin style background gradien acak (linear gradient).
        """
        # bisa pakai palette warna yang kamu suka
        colors = [
            ("#FF6B6B", "#F06595"),
            ("#845EF7", "#5C7CFA"),
            ("#339AF0", "#22B8CF"),
            ("#51CF66", "#94D82D"),
            ("#FCC419", "#FF922B"),
        ]
        c1, c2 = random.choice(colors)

        return f"""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {c1},
                stop:1 {c2}
            );
        """

    def random_gradient_style(self) -> str:
        """
        Bikin style background gradien acak (linear gradient).
        """
        # bisa pakai palette warna yang kamu suka
        colors = [
            ("#FF6B6B", "#F06595"),
            ("#845EF7", "#5C7CFA"),
            ("#339AF0", "#22B8CF"),
            ("#51CF66", "#94D82D"),
            ("#FCC419", "#FF922B"),
        ]
        c1, c2 = random.choice(colors)

        return f"""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {c1},
                stop:1 {c2}
            );
        """

    def create_history_item(self, title: str, subtitle: str) -> QWidget:
        item = QWidget()
        layout = QHBoxLayout(item)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # ==== KIRI: ICON / INITIAL BOX ====
        initials = self.get_initials(title)
        icon_label = QLabel(initials)
        icon_label.setFixedSize(40, 40)  # ukuran kotak
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(f"""
            QLabel {{
                {self.random_gradient_style()}
                color: white;
                font-weight: bold;
                font-size: 16px;
                border-radius: 8px;
            }}
        """)

        # ==== KANAN: TEKS (2 BARIS) ====
        text_container = QWidget()
        text_layout = QVBoxLayout(text_container)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: white;
            font-size: 13px;
            font-weight: 600;
        """)
        title_label.setWordWrap(True)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("""
            color: #66FFFFFF;      /* putih 40% */
            font-size: 11px;
        """)
        subtitle_label.setWordWrap(True)

        text_layout.addWidget(title_label)
        text_layout.addWidget(subtitle_label)

        layout.addWidget(icon_label)
        layout.addWidget(text_container)

        return item



