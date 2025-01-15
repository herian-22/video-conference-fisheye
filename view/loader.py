from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPainter, QPen, QColor
from PySide6.QtWidgets import QApplication, QWidget


class CircularLoader(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Circular Loader")
        self.setFixedSize(100, 100)
        self.angle = 0  # Sudut rotasi animasi
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(30)  # Update setiap 30 ms

        # Set window attribute for transparency
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)

    def update_animation(self):
        self.angle -= 5  # Membalik arah rotasi (searah jarum jam)
        if self.angle <= -360:
            self.angle = 0
        self.update()  # Meminta penggambaran ulang

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Gambar latar belakang persegi dengan ujung tumpul
        rect = self.rect().adjusted(5, 5, -5, -5)  # Kurangi margin
        painter.setBrush(QColor(128, 128, 128, 150))  # Warna abu-abu dengan transparansi
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(rect, 20, 20)  # Radius 20px untuk sudut tumpul

        # Gambar loader
        self.draw_circular_loader(painter)

    def draw_circular_loader(self, painter):
        # Atur ukuran dan posisi lingkaran
        center = self.rect().center()
        radius = 30  # Radius lingkaran
        thickness = 10  # Ketebalan garis

        # Atur pena untuk menggambar lingkaran
        pen = QPen()
        pen.setWidth(thickness)
        pen.setCapStyle(Qt.RoundCap)

        # Gambar loader dengan gradasi warna
        num_segments = 100  # Jumlah segmen
        overlap = 2  # Tumpang tindih antar segmen
        for i in range(num_segments):
            current_angle = (self.angle + i * (360 / num_segments)) % 360
            alpha = max(0, int(255 * (1 - i / num_segments)))  # Transparansi bergradasi
            pen.setColor(QColor(0, 191, 165, alpha))
            painter.setPen(pen)

            # Hitung posisi segmen
            start_angle = current_angle * 16  # Dalam satuan 1/16 derajat
            span_angle = (360 / num_segments + overlap) * 16  # Panjang segmen dengan tumpang tindih

            # Gambar segmen loader
            painter.drawArc(
                center.x() - radius,
                center.y() - radius,
                radius * 2,
                radius * 2,
                start_angle,
                span_angle,
            )


if __name__ == "__main__":
    app = QApplication([])
    loader = CircularLoader()
    loader.show()
    app.exec()
