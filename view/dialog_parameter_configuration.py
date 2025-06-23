import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QGridLayout, QLineEdit, QWidget, QSpacerItem, QSizePolicy, QComboBox
)
from PySide6.QtGui import QFont, QCloseEvent
from PySide6.QtCore import Qt
from config import get_icon
import logging

logger = logging.getLogger(__name__)


class ParameterConfigurationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Parameter Configuration")
        self.setWindowIcon(get_icon("moil"))
        
        # Main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 15, 20, 15)
        self.main_layout.setSpacing(15)

        # Title
        self._add_title()

        # Add vertical spacer
        self.main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # Parameter dropdown
        self._add_parameter_dropdown()

        # Parameters grid
        self._add_parameters_grid()

        # Add stretch before buttons
        self.main_layout.addStretch()

        # Add buttons
        self._add_buttons()

    def _add_title(self):
        title_label = QLabel("Camera Parameter Configuration")
        title_label.setFont(QFont("Poppins", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

    def _add_parameter_dropdown(self):
        # Horizontal layout for parameter selection
        param_layout = QHBoxLayout()
        
        param_label = QLabel("Parameters:")
        self.param_combo = QComboBox()
        self.param_combo.addItems(["axis_m304@p", "Custom 1", "Custom 2"])  # Example parameters
        self.param_combo.setFixedWidth(200)
        
        param_layout.addWidget(param_label)
        param_layout.addWidget(self.param_combo)
        param_layout.addStretch()
        
        self.main_layout.addLayout(param_layout)

    def _add_parameters_grid(self):
        # Create a container widget with grid layout
        container = QWidget()
        self.grid_layout = QGridLayout(container)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        self.grid_layout.setHorizontalSpacing(15)
        self.grid_layout.setVerticalSpacing(10)

        # Add parameter fields (8 rows, 2 columns)
        self._add_parameter_field(0, 0, "Camera Name", "axis_m304@p")
        self._add_parameter_field(0, 1, "image Width", "2800")
        self._add_parameter_field(1, 0, "Camera FoV", "185")
        self._add_parameter_field(1, 1, "image Height", "2880")
        self._add_parameter_field(2, 0, "Sensor Width", "1")
        self._add_parameter_field(2, 1, "Parameter 0", "0")
        self._add_parameter_field(3, 0, "Sensor Height", "1")
        self._add_parameter_field(3, 1, "Parameter 1", "0")
        self._add_parameter_field(4, 0, "Center X", "1440")
        self._add_parameter_field(4, 1, "Parameter 2", "-8.5773")
        self._add_parameter_field(5, 0, "Center Y", "1440")
        self._add_parameter_field(5, 1, "Parameter 3", "-16.531")
        self._add_parameter_field(6, 0, "Ratio", "1")
        self._add_parameter_field(6, 1, "Parameter 4", "-4.9915")
        self._add_parameter_field(7, 0, "CaliD Ratio", "6")
        self._add_parameter_field(7, 1, "Parameter 5", "147.64")

        # Add container to main layout
        self.main_layout.addWidget(container)

    def _add_parameter_field(self, row, col, label_text, placeholder=""):
        label = QLabel(label_text + ":")
        label.setAlignment(Qt.AlignRight)
        
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(placeholder)
        line_edit.setStyleSheet("""
            QLineEdit {
                background-color: #2A3240;
                color: white;
                font-size: 12px;
                padding: 6px;
                border-radius: 5px;
                border: 1px solid #444;
            }
        """)
        
        self.grid_layout.addWidget(label, row, col*2)
        self.grid_layout.addWidget(line_edit, row, col*2+1)

    def _add_buttons(self):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        button_layout.setAlignment(Qt.AlignRight)

        self.save_button = QPushButton("Apply")
        self.save_button.setFixedWidth(100)
        self.save_button.clicked.connect(self.on_apply_clicked)

        # self.cancel_button = QPushButton("Cancel")
        # self.cancel_button.setFixedWidth(100)
        # self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.save_button)
        # button_layout.addWidget(self.cancel_button)

        self.main_layout.addLayout(button_layout)

    def on_apply_clicked(self):
        # Here you would implement the save functionality
        logger.info("Saving parameter configuration")
        self.accept()

    def closeEvent(self, event: QCloseEvent):
        self.reject()
        event.accept()