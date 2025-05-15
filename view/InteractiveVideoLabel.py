from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QMouseEvent, QWheelEvent

from config import get_icon


class InteractiveVideoLabel(QLabel):
    doubleClicked = Signal(int, int)
    scrolledUp = Signal(int, int)
    scrolledDown = Signal(int, int)
    dragStarted = Signal(int, int)  # x, y saat mulai drag
    dragDropped = Signal(int, int)  # x, y saat drop

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setFixedSize(1280, 720)
        self.setPixmap(get_icon("moil").pixmap(200, 200))
        self.setStyleSheet("""
            color: white;
            font-size: 18px;
            margin: 0;
            padding: 0;
        """)
        self.setAlignment(Qt.AlignCenter)
        self.setContextMenuPolicy(Qt.CustomContextMenu)

        self._dragging = False

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        pos = event.position().toPoint()
        self.doubleClicked.emit(pos.x(), pos.y())
        super().mouseDoubleClickEvent(event)

    def wheelEvent(self, event: QWheelEvent):
        pos = event.position().toPoint()
        delta = event.angleDelta().y()
        if delta > 0:
            self.scrolledUp.emit(pos.x(), pos.y())
        elif delta < 0:
            self.scrolledDown.emit(pos.x(), pos.y())
        super().wheelEvent(event)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            pos = event.position().toPoint()  # PySide6 gunakan position()
            self.dragStarted.emit(pos.x(), pos.y())
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._dragging and event.button() == Qt.LeftButton:
            self._dragging = False
            pos = event.position().toPoint()
            self.dragDropped.emit(pos.x(), pos.y())
        super().mouseReleaseEvent(event)
