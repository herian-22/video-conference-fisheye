import json
import os
import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap, QPainter, QPen, QCloseEvent
from PySide6.QtWidgets import (
    QVBoxLayout, QDialog, QLabel, QPushButton, QHBoxLayout, QMessageBox
)
from PySide6.QtCore import Qt, QPoint, QRect

from src.models.util.moilutils import MoilUtils
from src.models.styles import StyleManager
from src.models.config import get_icon
from src.models.process_frame_model import ProcessFrameModel
import logging
logger = logging.getLogger(__name__)

class PaintableLabel(QLabel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.points = []
        self.dragging_point_index = None
        self.drag_radius = 10

    def set_points(self, points):
        """Method untuk mengupdate titik-titik yang akan digambar"""
        self.points = points.copy() if points else []
        self.update()  # Trigger paintEvent

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.points:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        colors = [Qt.red, Qt.green, Qt.blue, Qt.yellow]
        point_radius = 10

        # Garis putus-putus yang menghubungkan titik
        for i in range(len(self.points)):
            p1 = QPoint(int(self.points[i][0]), int(self.points[i][1]))
            p2 = QPoint(int(self.points[(i + 1) % len(self.points)][0]),
                        int(self.points[(i + 1) % len(self.points)][1]))
            pen = QPen(colors[i % len(colors)], 2, Qt.DashLine)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawLine(p1, p2)

        # Titik + angka berurutan
        for i, (x, y) in enumerate(self.points):
            cx, cy = int(x), int(y)

            # lingkaran berwarna
            painter.setPen(Qt.NoPen)
            painter.setBrush(colors[i % len(colors)])
            painter.drawEllipse(QPoint(cx, cy), point_radius, point_radius)

            # outline putih tipis biar angka/tepi terlihat di warna gelap
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(Qt.white, 1))
            painter.drawEllipse(QPoint(cx, cy), point_radius, point_radius)

            # angka di tengah
            rect = QRect(cx - point_radius, cy - point_radius,
                         point_radius * 2, point_radius * 2)
            font = painter.font()
            font.setBold(True)
            font.setPointSize(9)  # sesuaikan bila perlu
            painter.setFont(font)
            painter.setPen(Qt.black)  # ganti ke Qt.white jika latar gelap
            painter.drawText(rect, Qt.AlignCenter, str(i + 1))

        painter.end()

    def mousePressEvent(self, event):
        # Tangani klik kiri untuk drag
        if event.button() == Qt.LeftButton:
            # Dapatkan posisi mouse relatif terhadap widget
            pos = event.position()
            x, y = int(pos.x()), int(pos.y())
            
            # Dapatkan informasi pixmap yang sedang ditampilkan
            pm = self.pixmap()
            if pm is not None:
                # Hitung perbedaan antara ukuran label dan ukuran pixmap
                label_width = self.width()
                label_height = self.height()
                pixmap_width = pm.width()
                pixmap_height = pm.height()
                
                # Hitung offset karena gambar mungkin tidak mengisi seluruh label
                x_offset = (label_width - pixmap_width) // 2
                y_offset = (label_height - pixmap_height) // 2
                
                # Sesuaikan koordinat mouse dengan offset
                x_adj = x - x_offset
                y_adj = y - y_offset
                
                # Pastikan koordinat berada dalam area pixmap
                if 0 <= x_adj < pixmap_width and 0 <= y_adj < pixmap_height:
                    # Cari titik terdekat dalam radius drag
                    for i, (px, py) in enumerate(self.points):
                        # Hitung jarak dengan titik yang ada
                        distance_squared = (px - x_adj)**2 + (py - y_adj)**2
                        if distance_squared <= self.drag_radius**2:
                            self.dragging_point_index = i
                            break
                    
            event.accept()  # Terima event klik
            return
            
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        # Tangani drag dengan klik kiri
        if self.dragging_point_index is not None and (event.buttons() & Qt.LeftButton):
            pos = event.position()
            x, y = int(pos.x()), int(pos.y())
            
            # Dapatkan informasi pixmap untuk penyesuaian koordinat
            pm = self.pixmap()
            if pm is not None:
                label_width = self.width()
                label_height = self.height()
                pixmap_width = pm.width()
                pixmap_height = pm.height()
                
                x_offset = (label_width - pixmap_width) // 2
                y_offset = (label_height - pixmap_height) // 2
                
                x_adj = x - x_offset
                y_adj = y - y_offset
                
                if 0 <= x_adj < pixmap_width and 0 <= y_adj < pixmap_height:
                    self.points[self.dragging_point_index] = (x_adj, y_adj)
                    self.update()

                    if hasattr(self, "points_changed_callback"):
                        self.points_changed_callback(self.points)

            event.accept()  # Terima event move saat dragging
            return
            
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        # Tangani lepas klik kiri
        if event.button() == Qt.LeftButton:
            self.dragging_point_index = None
            event.accept()  # Terima event release
            return
            
        super().mouseReleaseEvent(event)


class DialogTransformation(QDialog):
    def __init__(self, parent=None, index=None, worker=None):
        super().__init__(parent)
        self.views_config = None
        self.worker = worker
        self.index = index
        self.maps = None
        self.current_frame = None

        self.setWindowTitle(f"Dialog Perspective Transformation View {self.index + 1}")
        # self.setMinimumSize(700, 550)
        self.setFixedSize(self.sizeHint())
        self.setWindowFlags(self.windowFlags() | Qt.WindowCloseButtonHint | Qt.MSWindowsFixedSizeDialogHint)
    

        # Layout utama
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(15)

        self.fixed_width = 640
        self.fixed_height = 480

        # Layout vertikal untuk label_frame + judulnya
        frame1_layout = QVBoxLayout()
        title1_label = QLabel("Anypoint View")
        title1_label.setAlignment(Qt.AlignCenter)
        frame1_layout.addWidget(title1_label)

        self.label_frame = PaintableLabel()
        self.label_frame.setAlignment(Qt.AlignCenter)
        self.label_frame.setStyleSheet("background-color: black;")
        self.label_frame.setFixedSize(self.fixed_width, self.fixed_height)
        frame1_layout.addWidget(self.label_frame)
        
        self.label_frame.points_changed_callback = self.on_points_changed

        # Layout vertikal untuk label_transformed + judulnya
        frame2_layout = QVBoxLayout()
        title2_label = QLabel("Transformed View")
        title2_label.setAlignment(Qt.AlignCenter)
        frame2_layout.addWidget(title2_label)

        self.label_transformed = QLabel()
        self.label_transformed.setAlignment(Qt.AlignCenter)
        self.label_transformed.setStyleSheet("background-color: black;")
        self.label_transformed.setFixedSize(self.fixed_width, self.fixed_height)
        frame2_layout.addWidget(self.label_transformed)

        # Layout horizontal untuk menaruh kedua layout vertikal tadi berdampingan
        frame_layout = QHBoxLayout()
        frame_layout.addLayout(frame1_layout)
        frame_layout.addLayout(frame2_layout)

        self.layout.addLayout(frame_layout)
        self.temp_points = []
        # Pasang event mouse click di label_frame
        # self.label_frame.mousePressEvent = self.label_frame_clicked

        # Tambahkan layout horizontal untuk tombol
        button_layout = QHBoxLayout()

        self.reset_button = QPushButton("Reset")
        self.reset_button.setStyleSheet("background-color: #00473E; color: white; font-size: 14px; font-weight: bold; padding: 12px; border-radius: 10px;")
        self.reset_button.clicked.connect(self.reset_points)
        button_layout.addWidget(self.reset_button)

        self.save_button = QPushButton("Save")
        self.save_button.setStyleSheet("background-color: #00473E; color: white; font-size: 14px; font-weight: bold; padding: 12px; border-radius: 10px;")
        self.save_button.clicked.connect(self.save_points)
        button_layout.addWidget(self.save_button)
        
        self.layout.addLayout(button_layout)
        self.load_initial_values()
        # Connect signals dari worker
        if self.worker:
            self.update_maps_anypoint()
            self.update_frame(self.worker.current_frame)
        cache_dir = self.worker.get_cache_dir_for_frame()
        self.cache_path = os.path.join(cache_dir, "views_config.json")

    def update_maps_anypoint(self):
        self.maps = self.worker.maps

    def update_frame(self, frame):
        if self.maps is None or len(self.maps) <= self.index:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return

        if frame is None:
            logger.error("Frame belum tersedia")
            return

        map_x_data, map_y_data = self.maps[self.index]

        view_config = self.worker.views_config[self.index + 1]
        pause_view = view_config["pause_view"]
        rotation_angle = view_config["rotation_angle"]
        horizontal_flip,  vertical_flip = view_config["horizontal_flip"], view_config["vertical_flip"]

        if pause_view:
            frame = self.worker.get_saved_original_pause_view(self.index + 1)

        if rotation_angle != 0:
            frame = MoilUtils.rotate_image(frame.copy(), rotation_angle)

        processed_frame = cv2.remap(frame, map_x_data, map_y_data, interpolation=cv2.INTER_LINEAR)

        if view_config.get("horizontal_flip", False):
            processed_frame = cv2.flip(processed_frame, 1)  # Flip horizontally
        if view_config.get("vertical_flip", False):
            processed_frame = cv2.flip(processed_frame, 0)  # Flip vertically

        self.current_frame = processed_frame  # Simpan frame sekarang

        # Panggil fungsi fitting dengan aspect ratio dan simpan hasilnya
        fitted_frame = self.worker.place_with_aspect_ratio(processed_frame, 640, 480)

        rgb_frame = cv2.cvtColor(fitted_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * 640
        qimage = QImage(rgb_frame.data, 640, 480, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.label_frame.setPixmap(pixmap)
        temp_points = self.temp_points  # list of tuples
        # Ubah ke numpy array agar bisa dimanipulasi
        temp_points_np = np.array(temp_points, dtype=np.float32)

        if horizontal_flip:
            # Refleksi horizontal
            temp_points_np[:, 0] = 640 - temp_points_np[:, 0]

        if vertical_flip:
            # Refleksi vertikal
            temp_points_np[:, 1] = 480 - temp_points_np[:, 1]

        # Kembalikan ke list of tuples
        temp_points = [tuple(pt) for pt in temp_points_np.tolist()]
        # Update ulang garis bantu jika ada
        self.label_frame.set_points(temp_points)
        if len(self.temp_points) == 4:
            warped = ProcessFrameModel.perspective_transform(self.temp_points, self.current_frame, horizontal_flip, vertical_flip)
            self.show_transformed_image(warped)
        else:
            self.label_transformed.setPixmap(get_icon("moil").pixmap(200, 200))


    def reset_points(self):
        # Buat message box terpisah agar bisa di-style
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Confirm Reset")
        msg_box.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint)
        msg_box.setText("Are you sure you want to reset the transformation points?\nThis action will be saved and the dialog will be closed.")
        msg_box.setStyleSheet(StyleManager.ALERT_STYLE)
        msg_box.setWindowIcon(get_icon("moil"))
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)
        
        
        # Akses tombol Yes dan No
        yes_button = msg_box.button(QMessageBox.Yes)
        no_button = msg_box.button(QMessageBox.No)
        
        # Style untuk tombol Yes
        yes_button.setStyleSheet("""
            QPushButton {
                background-color: #00473E;
                color: white;
                border-radius: 4px;
                padding: 7px 14px;
                min-width: 80px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #008E76;
            }
        """)
        
        # Style untuk tombol No
        no_button.setStyleSheet("""
            QPushButton {
                background-color: #8A0000;
                color: white;
                border-radius: 4px;
                padding: 7px 14px;
                min-width: 80px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #FF4C4C;
            }
            QPushButton:pressed {
                background-color:#CC0000;
            }
        """)
        
        reply = msg_box.exec()

        if reply == QMessageBox.Yes:
            # Reset ke posisi default
            self.temp_points = [
                (self.fixed_width // 4, self.fixed_height // 4),
                (3 * self.fixed_width // 4, self.fixed_height // 4),
                (3 * self.fixed_width // 4, 3 * self.fixed_height // 4),
                (self.fixed_width // 4, 3 * self.fixed_height // 4)
            ]
            self.label_frame.set_points(self.temp_points)
            self.delete_cache_when_reset()
            self.close_dialog()
            logger.info("Titik koordinat direset ke posisi default.")

    def delete_cache_when_reset(self):
        """Delete the selected_point_transformation and save it to the cache file."""

        # Read the existing data from the cache
        try:
            with open(self.cache_path, 'r') as file:
                data = json.load(file)

            placement_camera = data["placement_camera"]
            # Update resolution_maps
            data[placement_camera]["views_config"][self.index + 1]["selected_point_transformation"] = None

            # Save the updated resolution_maps back to the cache file
            with open(self.cache_path, 'w') as file:
                json.dump(data, file, indent=4)

            # Call generate_maps() in VirtualCameraWorker after updating the resolution
            if self.worker.isRunning():
                self.worker.reload_views_config()
        except IOError as e:
            logger.error(f"Error saving when delete to cache: {e}")

    def update_cache(self):
        """Update the selected_point_transformation and save it to the cache file."""

        # Read the existing data from the cache
        try:
            with open(self.cache_path, 'r') as file:
                data = json.load(file)

            placement_camera = data["placement_camera"]

            horizontal_flip, vertical_flip = data[placement_camera]["views_config"][self.index + 1]["horizontal_flip"], data[placement_camera]["views_config"][self.index + 1]["vertical_flip"]
            # Saat akan menyimpan
            temp_points = self.temp_points  # list of tuples hasil setelah flip
            temp_points_np = np.array(temp_points, dtype=np.float32)

            # ==== Reverse flip (kembalikan ke posisi asli sebelum dibalik) ====
            if horizontal_flip:
                temp_points_np[:, 0] = 640 - temp_points_np[:, 0]

            if vertical_flip:
                temp_points_np[:, 1] = 480 - temp_points_np[:, 1]
            # ================================================================
            # Kembalikan ke list of tuples sebelum disimpan
            reversed_points = [tuple(pt) for pt in temp_points_np.tolist()]

            # Update resolution_maps
            data[placement_camera]["views_config"][self.index + 1]["selected_point_transformation"] = reversed_points

            # Save the updated resolution_maps back to the cache file
            with open(self.cache_path, 'w') as file:
                json.dump(data, file, indent=4)

            # Call generate_maps() in VirtualCameraWorker after updating the resolution
            if self.worker.isRunning():
                self.worker.reload_views_config()
        except IOError as e:
            logger.error(f"Error saving updated selected_point_transformation to cache: {e}")

    def save_points(self):
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Confirm Save")
        msg_box.setText("Are you sure you want to save the transformation point?\nThis action will be saved and the dialog will be closed.")
        msg_box.setWindowFlags(msg_box.windowFlags() | Qt.FramelessWindowHint | Qt.WindowCloseButtonHint)
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)
        msg_box.setWindowIcon(get_icon('moil'))
        msg_box.setStyleSheet(StyleManager.ALERT_STYLE)

        
        reply = msg_box.exec()

        if reply == QMessageBox.Yes:
            self.update_cache()
            self.close_dialog()
            logger.info("Titik transformasi berhasil disimpan.")

    def perform_perspective_transform(self):
        if len(self.temp_points) != 4:
            logger.error("Error: Harus ada tepat 4 titik untuk melakukan transformasi perspektif.")
            return

        label_size = self.label_frame.size()
        w_label, h_label = label_size.width(), label_size.height()

        frame_h, frame_w = self.current_frame.shape[:2]

        # Scale selected points from label coordinates to original frame coordinates
        scale_x = frame_w / w_label
        scale_y = frame_h / h_label
        src_points = np.array([[x * scale_x, y * scale_y] for x, y in self.temp_points], dtype=np.float32)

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

        # Define the size for the mini-map (let's say a quarter of the original size)
        mini_map_width = target_width // 4  # You can adjust this to your preference
        mini_map_height = target_height // 4  # Adjust this to fit the mini-map

        # Resize the current frame to fit the mini-map size
        mini_map = cv2.resize(self.current_frame, (mini_map_width, mini_map_height))

        # Place the mini-map in the top-right corner of the fitted image
        fitted_image[0:mini_map_height, target_width - mini_map_width:target_width] = mini_map

        # Konversi fitted_image (BGR) ke RGB dan ke QPixmap
        rgb_image = cv2.cvtColor(fitted_image, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qimage = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.label_transformed.setPixmap(pixmap)
    
    def on_points_changed(self, new_points):
        self.temp_points = new_points.copy()
        if len(self.temp_points) == 4:
            view_config = self.worker.views_config[self.index + 1]
            horizontal_flip, vertical_flip = view_config["horizontal_flip"], view_config["vertical_flip"]
            warped = ProcessFrameModel.perspective_transform(self.temp_points, self.current_frame,horizontal_flip, vertical_flip, flip_point=False)
            self.show_transformed_image(warped)

    def load_initial_values(self):
        config = self.worker.views_config[self.index + 1]
        if config and "selected_point_transformation" in config and config["selected_point_transformation"]:
            points = config["selected_point_transformation"]
            # Validasi titik dan konversi ke tuple
            self.temp_points = [tuple(pt) for pt in points
                            if isinstance(pt, (list, tuple)) and len(pt) == 2
                            and all(isinstance(x, (int, float)) for x in pt)]
        else:
            # Reset ke posisi default
            self.temp_points = [
                (self.fixed_width//4, self.fixed_height//4),
                (3*self.fixed_width//4, self.fixed_height//4),
                (3*self.fixed_width//4, 3*self.fixed_height//4),
                (self.fixed_width//4, 3*self.fixed_height//4)
            ]

        # Update titik ke label
        self.label_frame.set_points(self.temp_points)

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        self.accept()

    def close_dialog(self):
        """Close the dialog when the user confirms the save or reset action."""
        self.accept()  # This will close the dialog and signal it as accepted (normal closure)

