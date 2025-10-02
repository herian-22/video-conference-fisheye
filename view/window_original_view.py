import os
import datetime
import sys
import cv2
from PySide6.QtGui import QCloseEvent, QPixmap, QImage, QTransform, QIntValidator
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFormLayout, QLineEdit, QFrame, \
    QMainWindow, QWidget, QSpacerItem, QSizePolicy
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

        # Create a container for the rotation buttons and input field
        self.rotation_layout = QHBoxLayout()


        # Rotation Left Button
        self.rotation_left_button = QPushButton("Rotate Left", self)
        self.rotation_left_button.setToolTip("Rotate Left by 1 Degree")
        self.rotation_left_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE)
        self.rotation_left_button.clicked.connect(self.rotate_left)

        # Current Rotation Input Field
        self.rotation_input = QLineEdit(self)
        self.rotation_input.setText("0")  # Initial value of rotation
        self.rotation_input.setAlignment(Qt.AlignCenter)
        self.rotation_input.setFixedWidth(100)

        # Apply QIntValidator to allow only integer input
        self.rotation_input.setValidator(QIntValidator(-360, 360))  # Limit input between -360 and 360
        self.rotation_input.setStyleSheet("""
                    QLineEdit {
                        border: 1px solid #CCCCCC;
                        border-radius: 4px;
                        padding: 4px 8px;
                        font-size: 12px;
                        height: 20px;
                    }
                    QLineEdit:focus {
                        border: 1px solid #0078D4;
                        background-color: #F0F8FF;
                    }
                """)
        self.rotation_input.returnPressed.connect(self.apply_rotation)
        self.rotation_input.textChanged.connect(self.enforce_rotation_limit)

        # Rotation Right Button
        self.rotation_right_button = QPushButton("Rotate Right", self)
        self.rotation_right_button.setToolTip("Rotate Right by 1 Degree")
        self.rotation_right_button.setStyleSheet(StyleManager.SIDEBAR_SMALL_BUTTON_STYLE)
        self.rotation_right_button.clicked.connect(self.rotate_right)

        # Add buttons and input field to the rotation layout
        self.rotation_layout.addStretch()
        self.rotation_layout.addWidget(self.rotation_left_button)
        self.rotation_layout.addWidget(self.rotation_input)
        self.rotation_layout.addWidget(self.rotation_right_button)
        self.rotation_layout.addStretch()


        # Center the rotation controls in the layout
        self.rotation_layout.setAlignment(Qt.AlignCenter)

        # Add the rotation controls to the main layout
        layout.addLayout(self.rotation_layout)

        # Initialize worker and connect frame update signal
        self.worker = worker  # Save the worker
        self.pixmap = None  # Store the pixmap
        self.last_window_size = self.size()  # Track the last window size
        self.current_rotation = 0  # Track the current rotation value

        if self.worker:
            self.worker.frame_original.connect(self.update_image)

        self.update_rotation_default()

    def resizeEvent(self, event):
        """Handle window resizing and update the image."""
        # Get the current window size
        current_window_size = self.size()

        # Only update the pixmap when the window size changes
        if current_window_size != self.last_window_size:
            self.last_window_size = current_window_size  # Update the window size
            if self.pixmap:
                self.scale_pixmap_to_window()
    def update_rotation_default(self):
        self.current_rotation = self.worker.rotation_angle_original_frame
        self.rotation_input.setText(str(self.current_rotation))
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

    def rotate_left(self):
        """Rotate the image to the left by 1 degree."""
        current_rotation = int(self.rotation_input.text())  # Get current value from input field
        if current_rotation < 360:
            current_rotation += 1
            self.rotation_input.setText(str(current_rotation))  # Update the input field
            self.apply_rotation()


    def rotate_right(self):
        """Rotate the image to the right by 1 degree."""
        current_rotation = int(self.rotation_input.text())  # Get current value from input field
        if current_rotation > -360:
            current_rotation -= 1
            self.rotation_input.setText(str(current_rotation))  # Update the input field
            self.apply_rotation()


    def apply_rotation(self):
        """Apply the rotation from the input field."""
        try:
            # Get the rotation value from the input field
            rotation = int(self.rotation_input.text())

            # Clamp the value strictly within -360 to 360
            if rotation > 360:
                rotation = 360
            elif rotation < -360:
                rotation = -360

            # Set the corrected value back to the input field (in case user typed manually)
            self.rotation_input.setText(str(rotation))

            # Apply the rotation
            self.current_rotation = rotation
            self.worker.update_json_rotation_angle_original_frame(self.current_rotation)

        except ValueError:
            logger.error("Invalid input for rotation. Please enter a valid number.")

    def enforce_rotation_limit(self, text):
        """Prevent user from entering values beyond -360 to 360."""
        try:
            if text == '-' or text == '':  # Allow typing minus sign or empty field temporarily
                return
            value = int(text)
            if value > 360:
                self.rotation_input.setText("360")
            elif value < -360:
                self.rotation_input.setText("-360")
        except ValueError:
            pass  # Ignore non-integer input, already handled by validator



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
