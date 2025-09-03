# view/dialog_video_list.py
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QHBoxLayout,
    QLabel, QWidget, QPushButton, QFrame, QScrollArea
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QIcon


class VideoItemWidget(QWidget):
    """Widget kustom untuk menampilkan satu item video (thumbnail, info, tombol)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        # Main layout horizontal
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 8, 12, 8)
        main_layout.setSpacing(12)

        # === Thumbnail ===
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setFixedSize(160, 90)  # 16:9 aspect ratio
        self.thumbnail_label.setStyleSheet("""
            QLabel {
                background-color: #1E1E1E;
                border: 1px solid #444;
                border-radius: 8px;
            }
        """)
        self.thumbnail_label.setAlignment(Qt.AlignCenter)
        self.thumbnail_label.setText("No Preview")

        # === Info Panel (vertical layout) ===
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)

        # Judul video
        self.title_label = QLabel("video_recording_2024.mp4")
        self.title_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: white;
            }
        """)
        self.title_label.setMaximumWidth(300)

        # Ukuran file
        self.size_label = QLabel("Size: 15.4 MB")
        self.size_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #BBBBBB;
            }
        """)

        # Tanggal/Waktu rekam
        self.time_label = QLabel("Recorded: Oct 1, 2024")
        self.time_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #999999;
            }
        """)

        info_layout.addWidget(self.title_label)
        info_layout.addWidget(self.size_label)
        info_layout.addWidget(self.time_label)
        info_layout.addStretch()

        # === Tombol Play ===
        self.play_button = QPushButton("▶ Play")
        self.play_button.setFixedSize(80, 36)
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: #00BFA5;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #00735C;
            }
        """)

        # Tambahkan ke layout utama
        main_layout.addWidget(self.thumbnail_label)
        main_layout.addLayout(info_layout)
        main_layout.addStretch()
        main_layout.addWidget(self.play_button, alignment=Qt.AlignVCenter)


class VideoListDialog(QDialog):
    """Dialog utama untuk menampilkan daftar video"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Recorded Video List")
        self.resize(700, 800)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # === Header ===
        header = QLabel("Recorded Videos")
        header.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: white;
            padding: 10px 0;
        """)
        header.setAlignment(Qt.AlignLeft)
        layout.addWidget(header)

        # === Garis pemisah ===
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #444;")
        layout.addWidget(line)

        # === List Widget ===
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget {
                background-color: #252526;
                border: none;
                outline: none;
                color: white;
            }
            QListWidget::item {
                height: 100px;
                border-bottom: 1px solid #333;
                padding: 0;
            }
            QListWidget::item:hover {
                background-color: #333;
            }
            QListWidget::item:selected {
                background-color: #0A6E68;
                border-left: 3px solid #00BFA5;
            }
        """)
        self.list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        layout.addWidget(self.list_widget)

        # === Footer Buttons ===
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setFixedSize(100, 35)
        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #555;
            }
        """)

        self.close_button = QPushButton("Close")
        self.close_button.setFixedSize(100, 35)
        self.close_button.setStyleSheet("""
            QPushButton {
                background-color: #00BFA5;
                color: white;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
        """)

        button_layout.addWidget(self.refresh_button)
        button_layout.addWidget(self.close_button)
        layout.addLayout(button_layout)

        # Dummy data (untuk preview UI)
        self.add_dummy_items()

    def add_dummy_items(self):
        """Menambahkan contoh item untuk preview UI"""
        videos = [
            {"name": "meeting_team_25_09_2024.mp4", "size": "24.7 MB", "time": "Sep 25, 2024"},
            {"name": "presentation_q3_2024.avi", "size": "18.2 MB", "time": "Sep 20, 2024"},
            {"name": "daily_standup_18_09_2024.mp4", "size": "12.5 MB", "time": "Sep 18, 2024"},
            {"name": "workshop_ai_intro.mov", "size": "45.1 MB", "time": "Sep 10, 2024"},
            {"name": "workshop_ai_intro.mov", "size": "45.1 MB", "time": "Sep 10, 2024"},
            {"name": "workshop_ai_intro.mov", "size": "45.1 MB", "time": "Sep 10, 2024"},
            {"name": "workshop_ai_intro.mov", "size": "45.1 MB", "time": "Sep 10, 2024"},
            {"name": "workshop_ai_intro.mov", "size": "45.1 MB", "time": "Sep 10, 2024"},
            {"name": "workshop_ai_intro.mov", "size": "45.1 MB", "time": "Sep 10, 2024"},
            {"name": "workshop_ai_intro.mov", "size": "45.1 MB", "time": "Sep 10, 2024"},
        ]

        for video in videos:
            widget = VideoItemWidget()
            widget.title_label.setText(video["name"])
            widget.size_label.setText(f"Size: {video['size']}")
            widget.time_label.setText(f"Recorded: {video['time']}")

            # Simulasi thumbnail (bisa diganti dengan QPixmap asli nanti)
            pixmap = QPixmap(160, 90)
            pixmap.fill(Qt.darkGray)
            widget.thumbnail_label.setPixmap(pixmap)

            # Tambahkan ke list
            item = QListWidgetItem(self.list_widget)
            item.setSizeHint(widget.sizeHint() + QSize(0, 16))
            self.list_widget.addItem(item)
            self.list_widget.setItemWidget(item, widget)