from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class MediaSourceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Camera")
        self.setFixedSize(400, 300)

        # Main Layout
        self.main_layout = QVBoxLayout(self)

        # Title
        title_label = QLabel("Camera Configuration")
        title_label.setFont(QFont("Poppins", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

        # Camera Parameter Field
        param_layout = QHBoxLayout()
        param_label = QLabel("Camera Parameter:")
        param_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.param_input = QLineEdit(self)
        self.param_input.setPlaceholderText("Enter camera parameter")
        param_layout.addWidget(param_label)
        param_layout.addWidget(self.param_input)
        self.main_layout.addLayout(param_layout)

        # Camera Token Field
        token_layout = QHBoxLayout()
        token_label = QLabel("Camera Token:")
        token_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.token_input = QLineEdit(self)
        self.token_input.setPlaceholderText("Enter camera token here")
        token_layout.addWidget(token_label)
        token_layout.addWidget(self.token_input)
        self.main_layout.addLayout(token_layout)

        # Device Field
        device_layout = QHBoxLayout()
        device_label = QLabel("Device:")
        device_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.device_input = QLineEdit(self)
        self.device_input.setPlaceholderText("Enter device name")
        device_layout.addWidget(device_label)
        device_layout.addWidget(self.device_input)
        self.main_layout.addLayout(device_layout)

        # Buttons
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        self.main_layout.addLayout(button_layout)

    def get_values(self):
        """Return the entered values as a dictionary."""
        return {
            "camera_parameter": self.param_input.text().strip(),
            "camera_token": self.token_input.text().strip(),
            "device": self.device_input.text().strip()
        }
