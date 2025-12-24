from PySide6.QtCore import Qt, QPoint, QRect
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QLabel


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
                        distance_squared = (px - x_adj) ** 2 + (py - y_adj) ** 2
                        if distance_squared <= self.drag_radius ** 2:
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
