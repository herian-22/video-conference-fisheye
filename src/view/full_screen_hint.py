from PySide6.QtCore import Qt, QRect, QTimer
from PySide6.QtWidgets import QVBoxLayout, QLabel, QHBoxLayout, QWidget


class FullscreenHintOverlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.ToolTip)

        # panel transparan tipis
        self.setFixedSize(400, 60)
        self.setStyleSheet("""
            QWidget { background-color: rgba(0, 0, 0, 40); border-radius: 12px; }
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setAlignment(Qt.AlignCenter)

        row = QHBoxLayout()
        row.setSpacing(8)
        row.setAlignment(Qt.AlignCenter)

        # label teks biasa
        lbl_text1 = QLabel("To exit full screen, press")
        lbl_text1.setAlignment(Qt.AlignCenter)
        lbl_text1.setStyleSheet("color: white; font-size: 15px;")
        row.addWidget(lbl_text1)

        # label keycap ESC
        key_esc = QLabel("ESC")
        key_esc.setAlignment(Qt.AlignCenter)
        key_esc.setFixedHeight(28)
        key_esc.setMinimumWidth(48)
        key_esc.setStyleSheet("""
            QLabel {
                color: white;
                border: 1px solid rgba(255,255,255,140);
                background: rgba(0,0,0,160);
                border-radius: 6px;
                padding: 2px 8px;
                font-weight: 600;
            }
        """)
        row.addWidget(key_esc)

        # label "or"
        lbl_or = QLabel("or")
        lbl_or.setAlignment(Qt.AlignCenter)
        lbl_or.setStyleSheet("color: white; font-size: 15px;")
        row.addWidget(lbl_or)

        # label keycap F11
        key_f11 = QLabel("F11")
        key_f11.setAlignment(Qt.AlignCenter)
        key_f11.setFixedHeight(28)
        key_f11.setMinimumWidth(48)
        key_f11.setStyleSheet("""
            QLabel {
                color: white;
                border: 1px solid rgba(255,255,255,140);
                background: rgba(0,0,0,160);
                border-radius: 6px;
                padding: 2px 8px;
                font-weight: 600;
            }
        """)
        row.addWidget(key_f11)

        outer.addLayout(row)

    def show_for(self, ms=4000, y_ratio_from_top=0.05):
        """Posisi di tengah horizontal, dan y pada persentase dari atas parent."""
        rect = QRect(0, 0, 1920, 1080)

        x = rect.x() + (rect.width() - self.width()) // 2
        y = rect.y() + int(rect.height() * y_ratio_from_top)
        self.move(x, y)

        self.raise_()
        self.show()
        QTimer.singleShot(ms, self.hide)
        return True