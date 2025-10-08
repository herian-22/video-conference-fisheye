from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Signal

class ClickableLabel(QLabel):
    clicked = Signal(int, int)  # Signal to send coordinates (x, y) on click
    mouseMoved = Signal(int, int)  # Signal for mouse movement (x, y)
    mouseLeft = Signal()  # Signal when the mouse leaves the label
    dragging = Signal(int, int)  # Signal for dragging (x, y)
    scrolledUp = Signal(int, int)
    scrolledDown = Signal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)  # Enable mouse tracking without clicking
        self.is_dragging = False  # Track if the mouse is being dragged

    def mousePressEvent(self, event):
        # Start dragging when the mouse is pressed
        self.is_dragging = True
        self.clicked.emit(event.x(), event.y())  # Emit coordinates on click
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        # Only emit dragging signal if dragging is true (mouse is pressed)
        self.mouseMoved.emit(event.x(), event.y())
        if self.is_dragging:
            self.dragging.emit(event.x(), event.y())  # Emit the dragging coordinates
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        # Stop dragging when the mouse button is released
        self.is_dragging = False
        super().mouseReleaseEvent(event)

    def leaveEvent(self, event):
        # Signal when the mouse leaves the label
        self.mouseLeft.emit()
        super().leaveEvent(event)

    def wheelEvent(self, event: QWheelEvent):
        pos = event.position().toPoint()
        delta = event.angleDelta().y()
        if delta > 0:
            self.scrolledUp.emit(pos.x(), pos.y())
        elif delta < 0:
            self.scrolledDown.emit(pos.x(), pos.y())
        super().wheelEvent(event)
