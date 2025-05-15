import cv2
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QVBoxLayout, QPushButton, QDialog, QLabel, QSizePolicy
)
from PySide6.QtCore import Qt

class CameraSetting(QDialog):
    def __init__(self, parent=None, index=None, worker=None):
        super().__init__(parent)
        self.worker = worker
        self.index = index
        self.maps = None
        self.current_frame = None

        self.setWindowTitle(f"View {self.index + 1} Settings")
        self.setMinimumSize(700, 550)

        # Layout utama
        self.layout = QVBoxLayout(self)

        # QLabel hanya satu untuk tampilkan frame (misal anypoint)
        self.label_frame = QLabel("Anypoint View")
        self.label_frame.setAlignment(Qt.AlignCenter)
        self.label_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Label judul
        self.title_label = QLabel(f"View {self.index + 1} Settings")
        self.title_label.setAlignment(Qt.AlignCenter)
        font = self.title_label.font()
        font.setPointSize(16)
        font.setBold(True)
        self.title_label.setFont(font)

        self.layout.addWidget(self.title_label)
        self.layout.addWidget(self.label_frame)

        # Connect signals dari worker
        self.worker.maps_anypoint.connect(self.update_maps_anypoint)
        self.worker.frame_original.connect(self.update_frame)

    def update_maps_anypoint(self, maps_data):
        self.maps = maps_data

    def update_frame(self, frame):
        if self.maps is None or len(self.maps) <= self.index:
            print("Maps belum tersedia atau index di luar batas")
            return

        if frame is None:
            print("Frame belum tersedia")
            return

        map_x_data, map_y_data = self.maps[self.index]

        processed_frame = cv2.remap(frame, map_x_data, map_y_data, interpolation=cv2.INTER_LINEAR)

        # Resize sesuai label_frame size
        label_size = self.label_frame.size()
        resized_frame = cv2.resize(processed_frame, (label_size.width(), label_size.height()), interpolation=cv2.INTER_LINEAR)

        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * label_size.width()
        qimage = QImage(rgb_frame.data, label_size.width(), label_size.height(), bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.label_frame.setPixmap(pixmap)
