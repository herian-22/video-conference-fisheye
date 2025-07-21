import os
import datetime
import sys
import cv2
from PySide6.QtGui import QCloseEvent, QPixmap, QImage
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFormLayout, QFrame, QMainWindow, QWidget
from PySide6.QtCore import Qt
from config import get_icon
from styles import StyleManager
import subprocess
import logging

logger = logging.getLogger(__name__)

class OriginalViewWindow(QMainWindow):
    def __init__(self, parent=None, worker=None):
        super().__init__(parent)
        self.setWindowTitle("Original View Window")
        self.resize(800, 600)  # Make sure this is the starting size

        # Allow the window to be resized
        self.setMinimumSize(400, 300)

        # Set window to always stay on top
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Create layout
        layout = QVBoxLayout(central_widget)

        # Create label to show the image
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignCenter)  # Ensure image is centered
        layout.addWidget(self.label)

        # Initialize worker and connect frame update signal
        self.worker = worker  # Save the worker
        self.pixmap = None  # Store the pixmap
        self.last_window_size = self.size()  # Track the last window size
        if self.worker:
            self.worker.frame_original.connect(self.update_image)

    def resizeEvent(self, event):
        """Handle window resizing and update the image."""
        # Get the current window size
        current_window_size = self.size()

        # Only update the pixmap when the window size changes
        if current_window_size != self.last_window_size:
            self.last_window_size = current_window_size  # Update the window size
            if self.pixmap:
                self.scale_pixmap_to_window()

    def update_image(self, frame):
        """Process the frame and update the image."""
        # Convert the frame from BGR to RGB format
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Get the frame dimensions
        frame_height, frame_width = rgb_frame.shape[:2]

        # Create a QImage from the frame
        bytes_per_line = 3 * frame_width
        qimage = QImage(rgb_frame.data, frame_width, frame_height, bytes_per_line, QImage.Format_RGB888)

        # Create a QPixmap from the QImage
        self.pixmap = QPixmap.fromImage(qimage)

        # Call the scaling function (it will scale only if necessary)
        self.scale_pixmap_to_window()

    def scale_pixmap_to_window(self):
        """Scale the pixmap to the window size and update QLabel."""
        if self.pixmap:
            # Get the current window size
            window_width = self.size().width()
            window_height = self.size().height()

            # Get the current pixmap size
            pixmap_width = self.pixmap.width()
            pixmap_height = self.pixmap.height()

            # Check if the pixmap already fits the window size
            if pixmap_width == window_width and pixmap_height == window_height:
                return  # Do nothing if the sizes are already the same

            # Calculate the aspect ratio of the pixmap
            aspect_ratio = pixmap_width / pixmap_height

            # First, adjust the height to fit the window
            new_height = window_height
            new_width = int(new_height * aspect_ratio)

            # If the new width is larger than the window width, adjust the width first
            if new_width > window_width:
                new_width = window_width
                new_height = int(new_width / aspect_ratio)

            # Scale the pixmap to fit the window size while maintaining the aspect ratio
            scaled_pixmap = self.pixmap.scaled(new_width, new_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)

            # Set the scaled pixmap on the QLabel
            self.label.setPixmap(scaled_pixmap)

    def update_worker(self, new_worker):
        """Update worker and reconnect signal"""

        self.worker = new_worker

        if self.worker:
            self.worker.frame_original.connect(self.update_image)


    def closeEvent(self, event: QCloseEvent):
        """Handle window close event."""
        event.accept()


def show_window_original_view(parent, worker):
    """Show a new window with original view"""
    window = OriginalViewWindow(parent, worker)
    window.show()
    return window
