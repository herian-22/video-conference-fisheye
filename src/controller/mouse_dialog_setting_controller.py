from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Signal, Qt

class ClickableLabel(QLabel):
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
