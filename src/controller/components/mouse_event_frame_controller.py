from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QMouseEvent, QWheelEvent

from src.controller.icons.icon_controller import get_icon


class MouseEventFrameController(QLabel):
    doubleClicked = Signal(int, int)
    scrolledUp = Signal(int, int)
    scrolledDown = Signal(int, int)
    dragStarted = Signal(int, int)  # x, y saat mulai drag
    dragDropped = Signal(int, int, int, int)  # x, y saats pres and drop

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # self.setFixedSize(1280, 720)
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
        self._press_pos = None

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
            self._press_pos = event.position().toPoint()  # simpan posisi press  # PySide6 gunakan position()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        if self._dragging and event.button() == Qt.LeftButton:
            self._dragging = False
            release_pos = event.position().toPoint()
            self.dragDropped.emit(self._press_pos.x(), self._press_pos.y(), release_pos.x(), release_pos.y())
        super().mouseReleaseEvent(event)


class ClickableLabelFisheyeOriginal(QLabel):
    clicked = Signal(int, int)
    mouseMoved = Signal(int, int)
    mouseDoubleClick = Signal()
    mouseLeft = Signal()
    dragging = Signal(int, int)
    scrolledUp = Signal(int, int)
    scrolledDown = Signal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self._dragging = False

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            # Emit custom signal for double click
            self.mouseDoubleClick.emit()
            event.accept()  # Prevent propagation to base class
        else:
            super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event):
        pos = event.position().toPoint()
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self.clicked.emit(pos.x(), pos.y())
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        pos = event.position().toPoint()
        self.mouseMoved.emit(pos.x(), pos.y())
        if self._dragging and (event.buttons() & Qt.LeftButton):
            self.dragging.emit(pos.x(), pos.y())
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = False
        super().mouseReleaseEvent(event)

    def leaveEvent(self, event):
        self.mouseLeft.emit()
        super().leaveEvent(event)

    def wheelEvent(self, event):
        pos = event.position().toPoint()
        delta = event.angleDelta().y()
        (self.scrolledUp if delta > 0 else self.scrolledDown).emit(pos.x(), pos.y())
        super().wheelEvent(event)
