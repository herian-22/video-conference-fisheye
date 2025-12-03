import random

from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QFrame, QWidget, QLabel, QVBoxLayout, QHBoxLayout


class HistoryItemLayoutView(QFrame):
    clicked = Signal()

    def __init__(self, title: str, subtitle: str, parent: QWidget = None):
        super().__init__(parent)
        self.title = title
        self.subtitle = subtitle

        self.setObjectName("HistoryItem")
        self.setCursor(Qt.PointingHandCursor)
        self.setFrameShape(QFrame.NoFrame)

        self.setStyleSheet("""
            QFrame#HistoryItem {
                border-radius: 6px;
                background-color: transparent;
            }
            QFrame#HistoryItem:hover {
                background-color: rgba(255, 255, 255, 0.08);
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # === Kiri: kotak initial ===
        initials = self.get_initials(title)
        icon_label = QLabel(initials)
        icon_label.setFixedSize(40, 40)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(f"""
            QLabel {{
                {self.random_gradient_style()}
                color: white;
                font-weight: bold;
                font-size: 16px;
                border-radius: 8px;
            }}
        """)

        # === Kanan: 2 baris teks ===
        text_container = QWidget()
        text_layout = QVBoxLayout(text_container)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: white;
            font-size: 13px;
            font-weight: 600;
        """)
        title_label.setWordWrap(True)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("""
            color: #66FFFFFF;   /* putih 40% */
            font-size: 11px;
        """)
        subtitle_label.setWordWrap(True)

        text_layout.addWidget(title_label)
        text_layout.addWidget(subtitle_label)

        layout.addWidget(icon_label)
        layout.addWidget(text_container)

    def get_initials(self, title: str) -> str:
        """
        Ambil 2 huruf:
        - Kalau 2 kata atau lebih → huruf pertama dari 2 kata pertama
        - Kalau 1 kata → 2 huruf pertama kata tsb
        """
        if not title:
            return "??"

        words = title.strip().split()
        if len(words) >= 2:
            return (words[0][0] + words[1][0]).upper()
        else:
            w = words[0]
            if len(w) >= 2:
                return (w[0] + w[1]).upper()
            return w[0].upper()

    def random_gradient_style(self) -> str:
        """
        Bikin style background gradien acak (linear gradient).
        """
        # bisa pakai palette warna yang kamu suka
        colors = [
            ("#FF6B6B", "#F06595"),
            ("#845EF7", "#5C7CFA"),
            ("#339AF0", "#22B8CF"),
            ("#51CF66", "#94D82D"),
            ("#FCC419", "#FF922B"),
        ]
        c1, c2 = random.choice(colors)

        return f"""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {c1},
                stop:1 {c2}
            );
        """

    def random_gradient_style(self) -> str:
        """
        Bikin style background gradien acak (linear gradient).
        """
        # bisa pakai palette warna yang kamu suka
        colors = [
            ("#FF6B6B", "#F06595"),
            ("#845EF7", "#5C7CFA"),
            ("#339AF0", "#22B8CF"),
            ("#51CF66", "#94D82D"),
            ("#FCC419", "#FF922B"),
        ]
        c1, c2 = random.choice(colors)

        return f"""
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {c1},
                stop:1 {c2}
            );
        """

    def create_history_item(self, title: str, subtitle: str) -> QWidget:
        item = QWidget()
        layout = QHBoxLayout(item)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        # ==== KIRI: ICON / INITIAL BOX ====
        initials = self.get_initials(title)
        icon_label = QLabel(initials)
        icon_label.setFixedSize(40, 40)  # ukuran kotak
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(f"""
            QLabel {{
                {self.random_gradient_style()}
                color: white;
                font-weight: bold;
                font-size: 16px;
                border-radius: 8px;
            }}
        """)

        # ==== KANAN: TEKS (2 BARIS) ====
        text_container = QWidget()
        text_layout = QVBoxLayout(text_container)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            color: white;
            font-size: 13px;
            font-weight: 600;
        """)
        title_label.setWordWrap(True)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("""
            color: #66FFFFFF;      /* putih 40% */
            font-size: 11px;
        """)
        subtitle_label.setWordWrap(True)

        text_layout.addWidget(title_label)
        text_layout.addWidget(subtitle_label)

        layout.addWidget(icon_label)
        layout.addWidget(text_container)

        return item

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)
