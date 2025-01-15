from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPainter, QPen, QColor
from PySide6.QtWidgets import QApplication, QWidget


class CircularLoader(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Circular Loader")
        self.setFixedSize(200, 200)
        self.angle = 0  # Sudut rotasi animasi
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(30)  # Update setiap 30 ms

    def update_animation(self):
        self.angle -= 5  # Membalik arah rotasi (searah jarum jam)
        if self.angle <= -360:
            self.angle = 0
        self.update()  # Meminta penggambaran ulang

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        self.draw_circular_loader(painter)

    def draw_circular_loader(self, painter):
        # Atur ukuran dan posisi lingkaran
        center = self.rect().center()
        radius = 70  # Radius lingkaran
        thickness = 15  # Ketebalan garis

        # Atur pena untuk menggambar lingkaran
        pen = QPen()
        pen.setWidth(thickness)
        pen.setCapStyle(Qt.RoundCap)

        # Gambar loader dengan gradasi warna
        num_segments = 36  # Jumlah segmen
        overlap = 2  # Tumpang tindih antar segmen
        for i in range(num_segments):
            current_angle = (self.angle + i * (360 / num_segments)) % 360
            alpha = max(0, int(255 * (1 - i / num_segments)))  # Transparansi bergradasi
            pen.setColor(QColor(0, 0, 255, alpha))  # Warna biru dengan transparansi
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
