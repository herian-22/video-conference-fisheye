
import os
import firebase_admin
from firebase_admin import credentials, db
import json
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout, QGridLayout, QComboBox
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
from config import get_icon


class MediaSourceDialog(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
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
        # param_label = QLabel("Camera Parameter:")
        # param_label.setFont(QFont("Poppins", 10))
        # param_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        # self.param_input = QComboBox(self)
        # self.update_camera_dropdown()
        # input_layout.addWidget(param_label, 0, 0)
        # input_layout.addWidget(self.param_input, 0, 1)

        # Camera Token Field with Reset Button
        # token_label = QLabel("Camera Token:")
        # token_label.setFont(QFont("Poppins", 10))
        # token_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        # self.token_input = QLineEdit(self)
        # self.token_input.setPlaceholderText("Enter camera token here")
        
        # # Set default token from model
        # default_token = self.controller.model.token
        # print(f"Default token in dialog: {default_token}")  # Debug log
        # if default_token:
        #     self.token_input.setText(default_token)
            
        # refresh_button = QPushButton("Refresh", self)
        # refresh_button.clicked.connect(self.on_refresh_clicked)
        # token_layout = QHBoxLayout()
        # token_layout.addWidget(self.token_input)
        # token_layout.addWidget(refresh_button)
        # input_layout.addWidget(token_label, 1, 0)
        # input_layout.addLayout(token_layout, 1, 1)

        # Device Field (Dropdown)
        device_label = QLabel("Device:")
        device_label.setFont(QFont("Poppins", 10))
        device_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.device_input = QComboBox(self)
        self.populate_device_list() 
        input_layout.addWidget(device_label, 0, 0)
        input_layout.addWidget(self.device_input, 0, 1)

        # Add Grid Layout to Main Layout
        self.main_layout.addLayout(input_layout)

        # Buttons Layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.setAlignment(Qt.AlignRight)

        self.ok_button = QPushButton("OK")
        # self.ok_button.setIcon(get_icon("open"))
        self.ok_button.setFixedWidth(80)
        self.ok_button.clicked.connect(self.on_ok_clicked)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(80)
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        self.main_layout.addLayout(button_layout)

    # def on_refresh_clicked(self):
    #     """Handle reset button click."""
    #     token = self.token_input.text().strip()
    #     if not token:
    #         print("Token input is empty.")
    #         return
    #     self.controller.set_token(token)
    #     self.controller.handle_fetch_and_cache()
    #     self.update_camera_dropdown()
    
    def populate_device_list(self):
        """Populate device list with available cameras."""
        available_devices = self.controller.get_available_cameras()
        print(f"Available Devices: {available_devices}")  # Debugging line
        self.device_input.clear()  # Clear any existing items
        if available_devices:
            for index, name in available_devices:
                self.device_input.addItem(name, index)  # Add name for display, index as data
        else:
            self.device_input.addItem("No Camera Found", -1)

        
    # Handle OK button click
    def on_ok_clicked(self):
        """Handle OK button click."""
        selected_index = self.device_input.currentData()  # Get the associated data (index)
        if selected_index is not None:
            # self.selected_camera_parameter = self.param_input.currentText()
            self.selected_device_index = selected_index
            # print(f"Selected Camera Parameter: {self.selected_camera_parameter}")  # Debug log
            print(f"Selected Device Index: {self.selected_device_index}")  # Debug log
            self.accept()
        else:
            print("No valid device selected.")
    
    # def get_values(self):
    #     """Get input values from the dialog."""
    #     return {
    #         "camera_token": self.token_input.text().strip()
    #     }


    def get_selected_values(self):
        """Get selected camera parameter and device index."""
        return {
            # "camera_parameter": self.selected_camera_parameter,
            # "camera_token": self.token_input.text().strip(),
            "device_index": self.selected_device_index,
        }

    def update_camera_dropdown(self):
        """Update the dropdown with camera names."""
        camera_names = self.controller.model.get_camera_names()
        if not camera_names:
            print("No camera parameters available to update dropdown.")
            return

        if camera_names:
            self.param_input.clear()  # Clear existing items
            self.param_input.addItems(camera_names)
        else:
            self.param_input.addItem("No Parameters Found")