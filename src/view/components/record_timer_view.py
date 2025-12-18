from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt, QTimer, QDateTime

class RecordTimerOverlay(QLabel):
    """Overlay timer untuk menampilkan durasi recording yang berjalan"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("recordTimerOverlay")
        self.hide()  # Awalnya tersembunyi
        self.setup_ui()

    def setup_ui(self):
        """Setup tampilan overlay timer"""
        # Atur properti widget
        self.setFixedSize(140, 40)  # Diperbesar sedikit untuk menampung waktu yang lebih panjang
        self.setAlignment(Qt.AlignCenter)

        # Set style untuk timer
        self.setStyleSheet("""
            QLabel#recordTimerOverlay {
                background-color: rgba(232, 65, 24, 0.85);
                border-radius: 8px;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border: 2px solid rgba(255, 255, 255, 0.3);
                padding: 4px;
            }
        """)

        # Atur z-index tinggi agar selalu di atas
        self.raise_()


