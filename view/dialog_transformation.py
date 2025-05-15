import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap, QMouseEvent, QPainter, QPen
from PySide6.QtWidgets import (
    QVBoxLayout, QDialog, QLabel, QSizePolicy, QPushButton, QHBoxLayout
)
from PySide6.QtCore import Qt, QPoint


class PaintableLabel(QLabel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.points = []  # titik untuk digambar garis bantu

    def set_points(self, points):
        self.points = points
        self.update()  # trigger paintEvent

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.points:
            return

        painter = QPainter(self)
        pen = QPen(Qt.yellow, 2)
        pen.setStyle(Qt.DashLine)  # Garis putus-putus
        painter.setPen(pen)

        for i in range(len(self.points)):
            start_point = QPoint(self.points[i][0], self.points[i][1])
            end_point = QPoint(self.points[(i + 1) % len(self.points)][0], self.points[(i + 1) % len(self.points)][1])
            painter.drawLine(start_point, end_point)

        painter.setBrush(Qt.yellow)
        for pt in self.points:
            painter.drawEllipse(QPoint(pt[0], pt[1]), 6, 6)

        painter.end()


class CameraSetting(QDialog):
    def __init__(self, parent=None, index=None, worker=None):
        super().__init__(parent)
        self.worker = worker
        self.index = index
        self.maps = None
        self.current_frame = None

        self.setWindowTitle(f"View {self.index + 1} Settings")
        # self.setMinimumSize(700, 550)
        self.setFixedSize(self.sizeHint())


        # Layout utama
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(15) 
        
        fixed_width = 640
        fixed_height = 480

        # QLabel untuk tampilkan frame, ganti dengan PaintableLabel
        self.label_frame = PaintableLabel("Anypoint View")
        self.label_frame.setAlignment(Qt.AlignCenter)
        self.label_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.label_frame.setStyleSheet("background-color: black;")
        self.layout.addWidget(self.label_frame)
        self.label_frame.setFixedSize(fixed_width, fixed_height)

        # Label judul
        self.title_label = QLabel(f"View {self.index + 1} Settings")
        self.title_label.setAlignment(Qt.AlignCenter)
        font = self.title_label.font()
        font.setPointSize(16)
        font.setBold(True)
        self.title_label.setFont(font)
        self.layout.insertWidget(0, self.title_label)

        # Untuk simpan titik yang di klik sementara
        self.temp_points = []
        # Gantilah bagian layout frame:
        frame_layout = QHBoxLayout()
        self.label_transformed = QLabel("Transformed View")
        self.label_transformed.setAlignment(Qt.AlignCenter)
        self.label_transformed.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.label_transformed.setStyleSheet("background-color: black;")
        self.label_transformed.setFixedSize(fixed_width, fixed_height)
        frame_layout.addWidget(self.label_frame)
        frame_layout.addWidget(self.label_transformed)
        self.layout.addLayout(frame_layout)
        # Pasang event mouse click di label_frame
        self.label_frame.mousePressEvent = self.label_frame_clicked

        # Tambahkan layout horizontal untuk tombol
        button_layout = QHBoxLayout()

        # self.apply_button = QPushButton("Apply")
        # self.apply_button.clicked.connect(self.apply_points)
        # button_layout.addWidget(self.apply_button)

        self.reset_button = QPushButton("Reset")
        self.reset_button.clicked.connect(self.reset_points)
        button_layout.addWidget(self.reset_button)

        self.layout.addLayout(button_layout)

        # Connect signals dari worker
        if self.worker:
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

        self.current_frame = processed_frame  # Simpan frame sekarang

        # Panggil fungsi fitting dengan aspect ratio dan simpan hasilnya
        fitted_frame = self.worker.place_with_aspect_ratio(processed_frame, 640, 480)

        rgb_frame = cv2.cvtColor(fitted_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * 640
        qimage = QImage(rgb_frame.data, 640, 480, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.label_frame.setPixmap(pixmap)

        # Update ulang garis bantu jika ada
        self.label_frame.set_points(self.temp_points)

    def label_frame_clicked(self, event: QMouseEvent):
        if self.current_frame is None:
            return

        click_pos = event.position()
        x = int(click_pos.x())
        y = int(click_pos.y())

        print(f"Titik dipilih: {(x, y)}")

        if len(self.temp_points) < 4:
            self.temp_points.append((x, y))
            self.label_frame.set_points(self.temp_points)


            if len(self.temp_points) == 4:
                self.selected_points = self.temp_points.copy()
                self.perform_perspective_transform()
                # self.temp_points = []
                # self.label_frame.set_points([])
                self.label_frame.set_points(self.selected_points)
        else:
            self.temp_points = [(x, y)]
            self.label_frame.set_points(self.temp_points)


    # def apply_points(self):
    #     if len(self.temp_points) != 4:
    #         print("Harus memilih tepat 4 titik sebelum apply!")
    #         return

    #     self.selected_points = self.temp_points.copy()
    #     self.perform_perspective_transform()

    #     self.temp_points = []
    #     self.label_frame.set_points([])

    def reset_points(self):
        self.temp_points = []
        self.label_frame.set_points([])
        print("Titik koordinat direset.")

    def perform_perspective_transform(self):
        if not hasattr(self, 'selected_points') or len(self.selected_points) != 4:
            print("Error: Harus memilih tepat 4 titik sebelum melakukan transformasi perspektif.")
            return

        label_size = self.label_frame.size()
        w_label, h_label = label_size.width(), label_size.height()

        frame_h, frame_w = self.current_frame.shape[:2]

        # Scale selected points from label coordinates to original frame coordinates
        scale_x = frame_w / w_label
        scale_y = frame_h / h_label
        src_points = np.array([[x * scale_x, y * scale_y] for x, y in self.selected_points], dtype=np.float32)

        # Hitung panjang sisi antara titik sumber untuk mempertahankan rasio aspek
        width_top = np.linalg.norm(src_points[0] - src_points[1])
        width_bottom = np.linalg.norm(src_points[3] - src_points[2])
        max_width = max(int(width_top), int(width_bottom))

        height_left = np.linalg.norm(src_points[0] - src_points[3])
        height_right = np.linalg.norm(src_points[1] - src_points[2])
        max_height = max(int(height_left), int(height_right))

        # Tentukan dst_points berdasarkan ukuran output dengan rasio yang sesuai
        dst_points = np.array([
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1]
        ], dtype=np.float32)

        # Hitung matriks transformasi perspektif
        matrix = cv2.getPerspectiveTransform(src_points, dst_points)

        # Warp perspektif dengan ukuran output yang sudah disesuaikan
        warped = cv2.warpPerspective(self.current_frame, matrix, (max_width, max_height), borderValue=(0, 0, 0))

        # Tampilkan gambar hasil transformasi
        self.show_transformed_image(warped)

    def show_transformed_image(self, image):
        label_size = self.label_transformed.size()
        target_width = label_size.width()
        target_height = label_size.height()

        # Gunakan place_with_aspect_ratio untuk fitting image numpy ke ukuran label
        fitted_image = self.worker.place_with_aspect_ratio(image, target_width, target_height)

        # Konversi fitted_image (BGR) ke RGB dan ke QPixmap
        rgb_image = cv2.cvtColor(fitted_image, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qimage = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.label_transformed.setPixmap(pixmap)