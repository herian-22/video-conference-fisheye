from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton, QGridLayout, QWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


class ConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Parameter Config")
        self.setFixedSize(600, 500)

        # Main Layout
        main_layout = QVBoxLayout()

        # Title
        title_label = QLabel("Camera Parameter Config")
        title_font = QFont("Poppins", 16, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Grid Layout for Parameters
        grid_layout = QGridLayout()

        # Token
        grid_layout.addWidget(QLabel("Token"), 0, 0)
        self.token_line = QLineEdit()
        grid_layout.addWidget(self.token_line, 0, 1)
        self.refresh_button = QPushButton("⟳")
        self.refresh_button.setFixedWidth(40)
        grid_layout.addWidget(self.refresh_button, 0, 2)

        # Parameter Dropdown
        grid_layout.addWidget(QLabel("Parameter"), 1, 0)
        self.parameter_combo = QComboBox()
        self.parameter_combo.addItems(["Default", "Custom"])
        grid_layout.addWidget(self.parameter_combo, 1, 1)

        # Camera Details
        labels = [
            "Camera Name", "Camera FoV", "Sensor Width", "Sensor Height", "Center X",
            "Center Y", "Ratio", "Calib Ratio"
        ]
        right_labels = [
            "Image Width", "Image Height", "Parameter 0", "Parameter 1", "Parameter 2",
            "Parameter 3", "Parameter 4", "Parameter 5"
        ]
        self.left_fields = []
        self.right_fields = []

        for i, (left, right) in enumerate(zip(labels, right_labels)):
            grid_layout.addWidget(QLabel(left), i + 2, 0)
            left_input = QLineEdit()
            self.left_fields.append(left_input)
            grid_layout.addWidget(left_input, i + 2, 1)

            grid_layout.addWidget(QLabel(right), i + 2, 2)
            right_input = QLineEdit()
            self.right_fields.append(right_input)
            grid_layout.addWidget(right_input, i + 2, 3)

        # Buttons
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Save")
        self.clean_button = QPushButton("Clean All")
        self.delete_button = QPushButton("Delete")
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.clean_button)
        button_layout.addWidget(self.delete_button)

        # Add layouts to main layout
        main_layout.addLayout(grid_layout)
        main_layout.addLayout(button_layout)

        # Set main layout
        self.setLayout(main_layout)
