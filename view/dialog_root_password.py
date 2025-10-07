import os
import cv2
import json
import platform
import sys
import subprocess
from styles import StyleManager
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel, QDialog, QFormLayout, QMessageBox
from PySide6.QtCore import Qt
from models.dialog_media_model import DialogMediaModel

class RootPasswordDialog(QDialog):
    def __init__(self, parent=None):
        if not QApplication.instance():
            os.environ["QT_QPA_PLATFORM"] = "xcb"
            self._app = QApplication([])
        else:
            self._app = None
        super().__init__(parent)
        
        self.setWindowTitle("Enter Root Password")
        self.resize(300, 100)
        # Set window flags to ensure it stays on top and is modal
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Dialog | 
            Qt.WindowType.CustomizeWindowHint | 
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.WindowCloseButtonHint
        )
        
        # Make it application modal to force focus
        self.setModal(True)
        
        # Layout for the input form
        self.layout = QFormLayout()

        # Label to provide instructions to the user
        self.label = QLabel("Enter root password:")
        self.layout.addRow(self.label)

        # Input for the password (QLineEdit with echoMode Password)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.layout.addRow(self.password_input)

        # Button to submit the password
        self.submit_button = QPushButton("Submit")
        self.submit_button.setStyleSheet(StyleManager.OK_BUTTON_STYLE)
        self.submit_button.clicked.connect(self.submit_password)
        self.layout.addRow(self.submit_button)

        self.result_label = QLabel("")  # Label to display the status
        self.layout.addRow(self.result_label)

        # Set the layout and display the dialog
        self.setLayout(self.layout)
        self.password_validated = False

        # Ensure dialog appears in front of all windows
        self.setWindowModality(Qt.ApplicationModal)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, False)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFocus()
        self.raise_()
        self.activateWindow()
        self.password_input.setFocus()

    def showEvent(self, event):
        super().showEvent(event)
        print("[DEBUG] RootPasswordDialog shown")

        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self.raise_)

        self.activateWindow()
        self.setFocus()
        self.password_input.setFocus()


    def exec(self):
        """Override exec to ensure proper positioning"""
        self.activateWindow()
        self.raise_()
        return super().exec()

    def open(self):
        """Override open to ensure proper positioning"""
        self.activateWindow()
        self.raise_()
        super().open()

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
            self.password_input.clear()
            self.password_input.setFocus()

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
