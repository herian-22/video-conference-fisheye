import os
import cv2
import json
import platform
import sys
import subprocess
from styles import StyleManager
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel, QDialog, QFormLayout, QMessageBox

from models.dialog_media_model import DialogMediaModel

class RootPasswordDialog(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Enter Root Password")
        
        # Layout for the input form
        self.layout = QFormLayout()

        # Label to provide instructions to the user
        self.label = QLabel("Enter root password:")
        self.layout.addWidget(self.label)

        # Input for the password (QLineEdit with echoMode Password)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.layout.addWidget(self.password_input)

        # Button to submit the password
        self.submit_button = QPushButton("Submit")
        self.submit_button.setStyleSheet(StyleManager.OK_BUTTON_STYLE)
        self.submit_button.clicked.connect(self.submit_password)
        self.layout.addWidget(self.submit_button)

        self.result_label = QLabel("")  # Label to display the status
        self.layout.addWidget(self.result_label)

        # Set the layout and display the dialog
        self.setLayout(self.layout)
        self.password_validated = False
    def submit_password(self):
        """Validate the entered password to run the sudo command"""
        password = self.password_input.text()
        
        if self.validate_password(password):
            self.result_label.setText("Password accepted! Running command with sudo...")
            self.accept()  # Close the dialog
            DialogMediaModel().update_password_linux_cache_from_json(password)
            self.setup_v4l2loopback(password)
        else:
            self.result_label.setText("Incorrect password. Please try again.")

    def validate_password(self, password):
        """Validate the password using sudo"""
        try:
            # Use subprocess to run the sudo command with the password
            result = subprocess.run(
                ['sudo', '-S', 'echo', 'Password accepted'],
                input=f'{password}\n',
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # If the command runs successfully without error, the password is valid
            if result.returncode == 0:
                self.password_validated = True
                return True
            else:
                return False
        except Exception as e:
            print(f"Password validation error: {e}")
            return False

    import subprocess

    def setup_v4l2loopback(self, password):
        """Set up v4l2loopback with root access"""
        try:
            result = subprocess.run(
                ["sudo", "modprobe", "-r", "v4l2loopback"],
                check=True,
                input=f"{password}\n",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            print("[INFO] Unload v4l2loopback:")
            print("stdout:", result.stdout.strip())
            print("stderr:", result.stderr.strip())
        except subprocess.CalledProcessError as e:
            print("[WARN] Failed to unload v4l2loopback (maybe not loaded).")
            print("stderr:", e.stderr.strip())

        # Reload the module with parameters
        result = subprocess.run(
            [
                "sudo", "modprobe", "v4l2loopback",
                "devices=1", "video_nr=0",
                'card_label="Moil Virtual Camera"', "exclusive_caps=1"
            ],
            check=True,
            input=f"{password}\n",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print("[INFO] Load v4l2loopback:")
        print("stdout:", result.stdout.strip())
        print("stderr:", result.stderr.strip())
