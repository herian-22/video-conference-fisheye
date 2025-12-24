import os
import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap, QPainter, QPen, QCloseEvent
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, 
    QGroupBox, QLineEdit, QGridLayout, QComboBox
)
from PySide6.QtCore import Qt, QSize, QPoint, QRect
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager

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

        # Hitung offset agar titik digambar pas di atas gambar yang di-center
        x_offset = 0
        y_offset = 0
        pm = self.pixmap()
        if pm is not None:
            x_offset = (self.width() - pm.width()) // 2
            y_offset = (self.height() - pm.height()) // 2

        colors = [Qt.red, Qt.green, Qt.blue, Qt.yellow]
        point_radius = 10

        # Garis putus-putus yang menghubungkan titik
        for i in range(len(self.points)):
            p1 = QPoint(int(self.points[i][0] + x_offset), int(self.points[i][1] + y_offset))
            p2 = QPoint(int(self.points[(i + 1) % len(self.points)][0] + x_offset),
                        int(self.points[(i + 1) % len(self.points)][1] + y_offset))
            pen = QPen(colors[i % len(colors)], 2, Qt.DashLine)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawLine(p1, p2)

        # Titik + angka berurutan
        for i, (x, y) in enumerate(self.points):
            cx, cy = int(x + x_offset), int(y + y_offset)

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

class ViewTransformSettingPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("viewTransformPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(2)
 
        # === Title: Limit View ===
        title_limit = QLabel("Perspective Transformation Settings")
        title_limit.setStyleSheet(StyleManager.LABEL_MENU_STYLE )
        main_layout.addWidget(title_limit)
        main_layout.addSpacing(8)

        # === Dropdown "View Limit 9" berwarna ungu ===
        self.combo_limit_perspective_transform = QComboBox()
        self.combo_limit_perspective_transform.setStyleSheet(StyleManager.generate_combo_purple_style())
        self.combo_limit_perspective_transform.addItems(
            ["View 1", "View 2", "View 3", "View 4", "View 5", "View 6", "View 7", "View 8", "View 9"])
        self.combo_limit_perspective_transform.setToolTip(TooltipManager.VIEW_LIMIT)
        self.combo_limit_perspective_transform.setFixedWidth(320)
        main_layout.addWidget(self.combo_limit_perspective_transform, alignment=Qt.AlignHCenter)
        main_layout.addSpacing(8)

        # =============== ITEM VIDEO STATIS  ===============
        # Container item
        item_widget = QWidget()
        item_layout = QHBoxLayout(item_widget)
        item_layout.setContentsMargins(8, 8, 8, 8)
        item_layout.setSpacing(12)

        # Thumbnail placeholder
        self.thumbnail = PaintableLabel()
        self.thumbnail.setFixedSize(320, 220)
        self.thumbnail.setStyleSheet(
            "background-color: #333; border: 1px solid #555;")
        self.thumbnail.setAlignment(Qt.AlignCenter)
        self.thumbnail.setText("🖼️")

        self.thumbnail.points_changed_callback = self.on_points_changed

        item_layout.addWidget(self.thumbnail)
        main_layout.addWidget(item_widget)
        
        # === Parameter Settings ===
        title_param = QLabel("Preview Result")
        title_param.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_param)

        # =============== ITEM VIDEO STATIS  ===============
        # Container item
        item_widget_result = QWidget()
        item_layout_result = QHBoxLayout(item_widget_result)
        item_layout_result.setContentsMargins(8, 8, 8, 8)
        item_layout_result.setSpacing(12)

        # Thumbnail placeholder
        self.image_result = QLabel()
        self.image_result.setFixedSize(320, 220)
        self.image_result.setStyleSheet(
            "background-color: #333; border: 1px solid #555;")
        self.image_result.setAlignment(Qt.AlignCenter)
        self.image_result.setText("🖼️")
        item_layout_result.addWidget(self.image_result)
        main_layout.addWidget(item_widget_result)

         # === Action View
        title_action_view = QLabel(" Action ")
        title_action_view.setStyleSheet(StyleManager.LABEL_MENU_STYLE)   
        main_layout.addWidget(title_action_view)

        group_action = QGroupBox()
        group_action.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        group_action.setFixedWidth(320)
        mode_action = QHBoxLayout()
        mode_action.setSpacing(8 )

        btn_action = QPushButton("Action")
        btn_action.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        btn_action.setToolTip(TooltipManager.PT_ACTION)
        btn_action.setChecked(True)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
        )
        btn_cancel.setToolTip(TooltipManager.PT_CANCEL)
        btn_reset = QPushButton("Reset")
        btn_reset.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DANGER_STYLE
        )
        btn_reset.setToolTip(TooltipManager.PT_RESET)
        btn_reset.clicked.connect(self.reset_points)

        mode_action.addWidget(btn_action)
        mode_action.addWidget(btn_cancel)
        mode_action.addWidget(btn_reset) 
        group_action.setLayout(mode_action)
        main_layout.addWidget(group_action, alignment=Qt.AlignHCenter)

        main_layout.addStretch()

        self.current_points = []

        self.load_demo_images()

    def load_demo_images(self):
        """
        Memuat gambar sementara test.png ke dalam kedua thumbnail.
        """
        current_dir = os.path.dirname(__file__)
        image_path = os.path.join(current_dir, "test.png")
        
        # Muat gambar menggunakan QPixmap
        pixmap = QPixmap(image_path)
        if pixmap.isNull():
            print(f"⚠️ Gagal memuat gambar dari: {image_path}")
            return
        
        print(f"✅ Gambar berhasil dimuat: {image_path} ({pixmap.width()}x{pixmap.height()})")
        
        # 1. Atur gambar ke thumbnail (PaintableLabel)
        scaled_pixmap = pixmap.scaled(
            320, 220, 
            Qt.AspectRatioMode.KeepAspectRatio, 
            Qt.TransformationMode.SmoothTransformation
        )
        self.thumbnail.setPixmap(scaled_pixmap)
        # self.thumbnail.setScaledContents(True)  # Hapus ini agar rasio aspek terjaga & offset benar
        
        # 2. Atur gambar ke image_result (QLabel biasa)
        self.image_result.setPixmap(scaled_pixmap)
        # self.image_result.setScaledContents(True)
        
        # 3. Set titik awal di keempat area gambar (20px dari tepi)
        self.current_points = [
            (40, 40),           # Titik 1: kiri atas
            (280, 40),          # Titik 2: kanan atas
            (280, 180),         # Titik 3: kanan bawah
            (40, 180)           # Titik 4: kiri bawah
        ]
        
        # Terapkan titik ke PaintableLabel
        self.thumbnail.set_points(self.current_points)
        
        # 4. Tampilkan hasil transformasi awal
        self.update_transformed_image()

    def on_points_changed(self, new_points):
        """
        Callback ketika titik di thumbnail berubah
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
        original_pixmap = self.thumbnail.pixmap()
        if original_pixmap is None or original_pixmap.isNull():
            print("⚠️ Tidak ada gambar asli untuk ditransformasi")
            return
            
        # Konversi QPixmap ke QImage lalu ke numpy array (untuk OpenCV)
        qimage = original_pixmap.toImage()
        qimage = qimage.convertToFormat(QImage.Format_RGBA8888) # Pastikan format pixel benar
        
        # Konversi QImage ke format yang bisa dibaca OpenCV
        import numpy as np
        import cv2
        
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
                self.image_result.setPixmap(result_pixmap)
                self.image_result.setScaledContents(True)
                
        except Exception as e:
            print(f"❌ Error dalam transformasi: {e}")
            
    def perspective_transform(self, points, image, original_width, original_height):
        """
        Melakukan transformasi perspektif pada gambar
        """
        import numpy as np
        import cv2
        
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
        
    # [Opsional] Tambahkan fungsi untuk tombol Reset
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
        self.thumbnail.set_points(self.current_points)
        self.update_transformed_image()