from __future__ import annotations
import logging
import os
import cv2
import numpy as np
from PySide6.QtCore import QObject, Qt
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import QComboBox
from src.models.rightbar.perspective_transform_model import PerspectiveTransformModel
from src.models.util.moilutils import MoilUtils

logger = logging.getLogger(__name__)


class PerspectiveTransformController(QObject):
    def __init__(self, ui, perspective_transform_model: PerspectiveTransformModel | None = None):
        super().__init__()
        self.view_config = None
        self.maps_perspective_view = None
        self.frame = None
        self.ui = ui
        self.current_points = []
        self.view_id = None
        self.settings = perspective_transform_model or PerspectiveTransformModel()
        self.settings_key = "perspective_transform/last_view_id"
        self.setup_combo_items_with_id()
        self.restore_combo_state()
        self.connect_signals()

    def connect_signals(self):
        cb: QComboBox = self.ui.combo_limit_perspective_transform
        cb.currentIndexChanged.connect(self.on_combo_changed)
        self.ui.btn_reset_perspective.clicked.connect(self.reset_points)

    def load_perspective_view(self, frame, maps_perspective_view, view_config: dict):
        self.frame = frame
        self.maps_perspective_view = maps_perspective_view
        self.view_config = view_config
        idx = int(self.view_id) - 1
        print(idx)

        if self.frame is None:
            logger.error("Frame belum tersedia")
            return

        if self.maps_perspective_view is None or len(self.maps_perspective_view) <= idx:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return

        if self.view_config is None or len(self.view_config) <= idx:
            logger.warning("view_config belum tersedia atau index di luar batas")
            return

        if self.view_id is None:
            self.view_id = 1

        self.ui.thumbnail_perspective.points_changed_callback = self.on_points_changed

        map_x_data, map_y_data = maps_perspective_view[idx]
        cfg = view_config[idx]

        rotation_angle = cfg.get("rotation_angle", 0)
        if rotation_angle != 0:
            frame = MoilUtils.rotate_image(frame.copy(), rotation_angle)

        processed_frame = cv2.remap(frame, map_x_data, map_y_data, interpolation=cv2.INTER_LINEAR)

        if cfg.get("horizontal_flip", False):
            processed_frame = cv2.flip(processed_frame, 1)
        if cfg.get("vertical_flip", False):
            processed_frame = cv2.flip(processed_frame, 0)

        pixmap = self._cv_bgr_to_qpixmap(processed_frame)
        if pixmap.isNull():
            logger.warning("⚠️ Gagal membuat QPixmap dari frame")
            return

        scaled_pixmap = pixmap.scaled(
            320, 220,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.ui.thumbnail_perspective.setPixmap(scaled_pixmap)
        self.ui.image_result_perspective.setPixmap(scaled_pixmap)

        # default points
        self.current_points = [(40, 40), (280, 40), (280, 180), (40, 180)]
        self.ui.thumbnail_perspective.set_points(self.current_points)

        self.update_transformed_image()

    def _cv_bgr_to_qpixmap(self, bgr: np.ndarray) -> QPixmap:
        """Convert OpenCV BGR numpy image to QPixmap (safe copy)."""
        if bgr is None:
            return QPixmap()

        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        bytes_per_line = ch * w

        qimg = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
        return QPixmap.fromImage(qimg)

    def setup_combo_items_with_id(self):
        cb: QComboBox = self.ui.combo_limit_perspective_transform
        cb.blockSignals(True)
        cb.clear()
        for view_id in range(1, 10):
            cb.addItem(f"View {view_id}", view_id)
        cb.blockSignals(False)

    def restore_combo_state(self):
        cb: QComboBox = self.ui.combo_limit_perspective_transform
        saved_id = self.settings.get_value(self.settings_key, 1)
        try:
            saved_id = int(saved_id)
        except Exception:
            saved_id = 1
        self.view_id = saved_id
        idx = self.find_index_by_id(cb, saved_id)
        if idx < 0:
            idx = 0
        cb.blockSignals(True)
        cb.setCurrentIndex(idx)
        cb.blockSignals(False)

    def on_combo_changed(self, index: int):
        cb: QComboBox = self.ui.combo_limit_perspective_transform
        view_id = cb.itemData(index)
        if view_id is None:
            return
        self.view_id = view_id
        self.settings.set_value(self.settings_key, int(view_id))
        self.load_perspective_view(self.frame, self.maps_perspective_view, self.view_config)

    def find_index_by_id(self, cb: QComboBox, target_id: int) -> int:
        for i in range(cb.count()):
            if cb.itemData(i) == target_id:
                return i
        return -1

    def on_points_changed(self, new_points):
        """
        Callback ketika titik di ui.thumbnail_perspective berubah
        """
        self.current_points = new_points.copy()
        print(f"🔄 Titik berubah: {self.current_points}")

        # Update gambar hasil transformasi
        self.update_transformed_image()

    def update_transformed_image(self):
        """
        Memperbarui gambar hasil transformasi berdasarkan titik saat ini
        """
        if len(self.current_points) != 4:
            print("⚠️ Jumlah titik harus tepat 4 untuk transformasi")
            return

        # Dapatkan gambar asli dari thumbnail
        original_pixmap = self.ui.thumbnail_perspective.pixmap()
        if original_pixmap is None or original_pixmap.isNull():
            print("⚠️ Tidak ada gambar asli untuk ditransformasi")
            return

        # Konversi QPixmap ke QImage lalu ke numpy array (untuk OpenCV)
        qimage = original_pixmap.toImage()
        qimage = qimage.convertToFormat(QImage.Format_RGBA8888)  # Pastikan format pixel benar

        # Konversi QImage ke numpy array
        width = qimage.width()
        height = qimage.height()

        # Dapatkan data gambar dalam format RGB
        ptr = qimage.bits()
        # ptr.setsize(qimage.sizeInBytes()) # Hapus baris ini (penyebab crash di PySide6)
        arr = np.array(ptr).reshape(height, width, 4)  # RGBA
        image_rgba = arr.copy()

        # Konversi RGBA ke BGR (format OpenCV)
        image_bgr = cv2.cvtColor(image_rgba, cv2.COLOR_RGBA2BGR)

        try:
            # Lakukan transformasi perspektif
            transformed_image = self.perspective_transform(
                self.current_points,
                image_bgr,
                width,
                height
            )

            # Konversi kembali ke QPixmap untuk ditampilkan
            if transformed_image is not None:
                # Konversi BGR ke RGB
                transformed_rgb = cv2.cvtColor(transformed_image, cv2.COLOR_BGR2RGB)

                # Buat QImage dari numpy array
                h, w, ch = transformed_rgb.shape
                bytes_per_line = ch * w
                qimg = QImage(transformed_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)

                # Buat QPixmap dan tampilkan
                result_pixmap = QPixmap.fromImage(qimg)
                self.ui.image_result_perspective.setPixmap(result_pixmap)
                self.ui.image_result_perspective.setScaledContents(True)

        except Exception as e:
            print(f"❌ Error dalam transformasi: {e}")

    def perspective_transform(self, points, image, original_width, original_height):
        """
        Melakukan transformasi perspektif pada gambar
        """
        # 4 POINTS
        if len(points) != 4:
            return None

        # CONVERT POINTS TO NUMPY ARRAY
        src_points = np.array(points, dtype=np.float32)

        # DESTINATION POINTS
        # COUNT max width and height
        width_top = np.linalg.norm(src_points[0] - src_points[1])
        width_bottom = np.linalg.norm(src_points[3] - src_points[2])
        max_width = max(int(width_top), int(width_bottom))

        height_left = np.linalg.norm(src_points[0] - src_points[3])
        height_right = np.linalg.norm(src_points[1] - src_points[2])
        max_height = max(int(height_left), int(height_right))

        # Tentukan titik tujuan
        dst_points = np.array([
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1]
        ], dtype=np.float32)

        # Dapatkan matriks transformasi
        matrix = cv2.getPerspectiveTransform(src_points, dst_points)

        # Terapkan transformasi
        warped = cv2.warpPerspective(
            image,
            matrix,
            (max_width, max_height),
            borderValue=(0, 0, 0)
        )

        return warped

    def reset_points(self):
        """
        Reset titik ke posisi default
        """
        self.current_points = [
            (40, 40),
            (280, 40),
            (280, 180),
            (40, 180)
        ]
        self.ui.thumbnail_perspective.set_points(self.current_points)
        self.update_transformed_image()

    def update_limit_views(self, limit: int):

        cb: QComboBox = self.ui.combo_limit_perspective_transform
        current_id = self.view_id
        
        # Simpan data untuk semua view (1-9)
        all_items_data = []
        for i in range(1, 10):
            all_items_data.append((f"View {i}", i))
        
        # Tampilkan hanya view sesuai limit
        cb.blockSignals(True)
        cb.clear()
        
        # Tambahkan item sesuai limit
        for i in range(1, limit + 1):
            cb.addItem(f"View {i}", i)
        
        # Jika view_id saat ini masih dalam range, pertahankan
        if current_id is not None and 1 <= current_id <= limit:
            idx = self.find_index_by_id(cb, current_id)
            if idx >= 0:
                cb.setCurrentIndex(idx)
        else:
            # Jika view_id di luar range, set ke view pertama
            cb.setCurrentIndex(0)
            if cb.count() > 0:
                self.view_id = cb.itemData(0)
        
        cb.blockSignals(False)