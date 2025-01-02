import cv2
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout, QGridLayout, QComboBox
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
from config import get_icon


class MediaSourceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Camera")
        self.setWindowIcon(get_icon("open"))
        self.setFixedSize(400, 300)

        # Main Layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        # Title
        title_label = QLabel("Camera Configuration")
        title_label.setFont(QFont("Poppins", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

        # Input Fields Layout
        input_layout = QGridLayout()
        input_layout.setHorizontalSpacing(10)
        input_layout.setVerticalSpacing(15)

        # Camera Parameter Field (Dropdown)
        param_label = QLabel("Camera Parameter:")
        param_label.setFont(QFont("Poppins", 10))
        param_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.param_input = QComboBox(self)
        self.param_input.addItems([str(i) for i in range(0, 11)])  # Default "0", options "2" to "10"
        input_layout.addWidget(param_label, 0, 0)
        input_layout.addWidget(self.param_input, 0, 1)

        # Camera Token Field with Reset Button
        token_label = QLabel("Camera Token:")
        token_label.setFont(QFont("Poppins", 10))
        token_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.token_input = QLineEdit(self)
        self.token_input.setPlaceholderText("Enter camera token here")
        reset_button = QPushButton("Reset", self)
        # reset_button.clicked.connect(self.reset_token_field)
        token_layout = QHBoxLayout()
        token_layout.addWidget(self.token_input)
        token_layout.addWidget(reset_button)
        input_layout.addWidget(token_label, 1, 0)
        input_layout.addLayout(token_layout, 1, 1)

        # Device Field (Dropdown)
        device_label = QLabel("Device:")
        device_label.setFont(QFont("Poppins", 10))
        device_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.device_input = QComboBox(self)
        self.populate_device_dropdown()
        input_layout.addWidget(device_label, 2, 0)
        input_layout.addWidget(self.device_input, 2, 1)

        # Add Grid Layout to Main Layout
        self.main_layout.addLayout(input_layout)

        # Buttons Layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.setAlignment(Qt.AlignRight)

        self.ok_button = QPushButton("OK")
        # self.ok_button.setIcon(get_icon("open"))
        self.ok_button.setFixedWidth(80)
        self.ok_button.clicked.connect(self.accept)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(80)
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        self.main_layout.addLayout(button_layout)

    def get_values(self):
        """Return the entered values as a dictionary."""
        return {
            "camera_parameter": self.param_input.currentText().strip(),
            "camera_token": self.token_input.text().strip(),
            "device": self.device_input.currentText().strip()
        }

    def populate_device_dropdown(self):
        """Detect available webcams and populate the dropdown."""
        available_devices = []
        for index in range(10):  # Check the first 10 devices
            cap = cv2.VideoCapture(index)
            if cap.isOpened():
                available_devices.append(f"{index}")
                cap.release()
        if not available_devices:
            available_devices.append("No Cameras Found")
        self.device_input.addItems(available_devices)