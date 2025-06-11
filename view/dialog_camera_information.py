from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt
from config import get_icon


class CameraInformationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Information")
        self.setWindowIcon(get_icon("identify"))
        self.setStyleSheet("background-color: #222831; color: white;")
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title_label = QLabel("Connected Camera Information")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        # Informasi kamera (contoh statis - bisa diganti dengan info dinamis)
        info_text = self.get_camera_info_text()
        self.info_box = QTextEdit()
        self.info_box.setPlainText(info_text)
        self.info_box.setStyleSheet("""
            background-color: #2A3240; 
            color: white; 
            font-family: monospace; 
            font-size: 13px;
            padding: 10px;
            border: none;
        """)
        self.info_box.setReadOnly(True)
        layout.addWidget(self.info_box)

        # Tombol Tutup
        button_layout = QHBoxLayout()
        close_button = QPushButton("Close")
        close_button.setStyleSheet("""
            background-color: #FF1744; color: white; font-size: 14px;
            padding: 8px; border-radius: 5px;
        """)
        close_button.clicked.connect(self.accept)
        button_layout.addStretch()
        button_layout.addWidget(close_button)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def get_camera_info_text(self):
        # Ganti dengan info nyata dari kamera jika tersedia
        return """Camera Model      : USB Camera
Vendor ID         : 0x1234
Product ID        : 0x5678
Serial Number     : CAM-USB-987654321
Driver Version    : v1.2.3
Firmware Version  : FW-2024-v2.1
Resolution        : 1920x1080
Frame Rate        : 30 fps
Connection Type   : USB 3.0
Status            : Connected"""