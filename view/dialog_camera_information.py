import os
import datetime
import sys

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFormLayout, QFrame, QMessageBox
from PySide6.QtCore import Qt
from config import get_icon
from styles import StyleManager
import subprocess
import logging
logger = logging.getLogger(__name__)


def get_latest_tag():
    try:
        # Pertama, ambil hash commit dari tag terbaru
        latest_commit = subprocess.check_output(
            ["git", "rev-list", "--tags", "--max-count=1"]
        ).decode().strip()

        # Kemudian, gunakan hash tersebut dengan perintah git describe
        result = subprocess.check_output(
            ["git", "describe", "--tags", latest_commit],
            stderr=subprocess.STDOUT
        ).decode().strip()

        return result
    except subprocess.CalledProcessError as e:
        logger.error("Error: %s", e.output.decode())
        return None

def get_tag():
    try:
        # Mengambil tag yang mengarah ke commit saat ini
        result = subprocess.check_output(
            ["git", "tag", "--points-at", "HEAD"],
            stderr=subprocess.STDOUT
        ).decode().strip()

        if result:
            tags = result.splitlines()
            # Jika ada lebih dari satu tag, ambil yang terakhir (berdasarkan urutan output)
            latest_tag = tags[-1]
            return latest_tag
        else:
            # Jika tidak ada tag di commit ini, ambil tag terakhir sebelum commit ini
            result = subprocess.check_output(
                ["git", "describe", "--tags", "--abbrev=0"],
                stderr=subprocess.STDOUT
            ).decode().strip()

            if result:
                return result  # Tag terakhir sebelum commit ini
            else:
                return None  # Tidak ada tag yang ditemukan di repositori
    except subprocess.CalledProcessError as e:
        logger.error("Error: %s", e.output.decode())
        return None

def get_app_version():
    """
    Membaca versi dari file version.txt.
    Menangani path baik dalam mode development maupun saat sudah menjadi .exe.
    """
    try:
        # Menentukan path dasar. Jika dijalankan sebagai .exe dari PyInstaller,
        # sys._MEIPASS akan berisi path ke direktori sementara.
        if getattr(sys, 'frozen', False):
            # Berjalan sebagai bundled app (.exe)
            base_path = sys._MEIPASS
            version_file_path = os.path.join(base_path, 'version.txt')
            with open(version_file_path, 'r') as f:
                version = f.read().strip()
                return version
        else:
            # Berjalan sebagai skrip biasa
            version = get_tag()
            return version

    except FileNotFoundError:
        return "Unknown"  # Versi default jika file tidak ditemukan
    except Exception as e:
        logger.error(f"Error reading version file: {e}")
        return "error"


class CameraInformationDialog(QDialog):
    def __init__(self, camera_name, start_time, worker, parent=None):
        super().__init__(parent)
        app_version = get_app_version()
        self.camera_name = camera_name
        self.worker = worker
        self.moildev = worker.moildev
        self.start_time = start_time

        self.setWindowTitle("Camera Information")
        self.setWindowIcon(get_icon("information.svg"))
        self.setStyleSheet("background-color: #222831; color: white;")
        self.setMinimumSize(500, 400)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        title_label = QLabel("Connected Camera Information")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Use a QFrame for the background and border of the info section
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #2A3240;
                border-radius: 8px;
            }
        """)

        # QFormLayout for perfectly aligned label-value pairs
        form_layout = QFormLayout(info_frame)
        form_layout.setContentsMargins(15, 15, 15, 15)
        form_layout.setSpacing(10)
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form_layout.setLabelAlignment(Qt.AlignLeft)

        # Get camera information
        open_time_str = self.start_time.strftime("%Y-%m-%d %H:%M:%S")
        current_user = os.getlogin()

        if getattr(sys, 'frozen', False):
            # Berjalan sebagai bundled app (.exe)
            base_path = sys._MEIPASS
            version_file_path = os.path.join(base_path, 'version.txt')
            with open(version_file_path, 'r') as f:
                version_tag = f.read().strip()
        else:
            tag = app_version
            latest_tag = get_latest_tag()
            if tag == latest_tag:
                version_tag = tag
            else:
                version_tag = f"{tag} (Version {latest_tag} is ready)"

        info_data = [
            ("Camera Model", self.camera_name),
            ("Camera Parameters", self.moildev.camera_name),
            ("Camera FoV", f"{self.moildev.camera_fov}°"),
            ("Resolution", f"{self.moildev.image_width} x {self.moildev.image_height}"),
            ("Open Time", open_time_str),
            ("User", current_user),
            ("Version", version_tag)
        ]

        # Add data to the form layout
        for label_text, value_text in info_data:
            label = QLabel(f"{label_text}:")
            label.setStyleSheet("font-size: 13px; font-weight: bold; color: #DDDDDD;")

            value = QLabel(str(value_text))
            value.setStyleSheet("font-size: 13px; color: white;")
            value.setWordWrap(True)  # Allows text to wrap if it's too long

            form_layout.addRow(label, value)

        main_layout.addWidget(info_frame)
        main_layout.addStretch()  # Add stretch to push button to the bottom

        # Button layout
        button_layout = QHBoxLayout()

        # checkupdate button
        # check_update_button = QPushButton("Check for Updates")
        # check_update_button.setStyleSheet("""
        #             QPushButton {
        #                 background-color: #00ADB5;
        #                 color: white;
        #                 font-size: 14px;
        #                 padding: 8px 16px;
        #                 border-radius: 5px;
        #                 border: none;
        #             }
        #             QPushButton:hover {
        #                 background-color: #00B2B8;
        #             }
        #             QPushButton:pressed {
        #                 background-color: #008C8F;
        #             }
        #         """)
        # check_update_button.clicked.connect(self.check_for_updates)
        # button_layout.addWidget(check_update_button)


        # close button
        close_button = QPushButton("Close")
        close_button.setStyleSheet("""
                    QPushButton {
                        background-color: red;
                        color: white;
                        font-size: 14px;
                        font-weight: normal;
                        padding: 8px 16px;  
                        border-radius: 5px;
                        border: none;
                    }
                    QPushButton:hover {
                        background-color: #FF4C4C;
                    }
                    QPushButton:pressed {
                        background-color: #CC0000;
                    }
                """)
        close_button.setCursor(Qt.PointingHandCursor)
        close_button.setObjectName("CloseButton")
        #close_button.setStyleSheet(CLOSE_BUTTON_STYLE)
        close_button.clicked.connect(self.accept)

        button_layout.addStretch()
        button_layout.addWidget(close_button)
        main_layout.addLayout(button_layout)

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()

    # def check_for_updates(self):
    #     """Check for updates and show a message box with the result."""
    #     try:
    #         latest_version = get_latest_tag()
    #         app_version = get_app_version()
    #         if latest_version != app_version:
    #             message = f"Latest version: {latest_version}\n\nYou are running version: {app_version}"
    #         else:
    #             message = "No updates found."
    #     except Exception as e:
    #         logger.error(f"Error checking for updates: {e}")
    #         message = "Error checking for updates."
    #
    #     # Create and style the message box
    #     msg_box = QMessageBox(self)
    #     msg_box.setText(message)
    #
    #     # Apply custom styling
    #     msg_box.setStyleSheet("""
    #         QMessageBox {
    #             background-color: #222831;
    #             color: #EEEEEE;
    #             font-size: 14px;
    #         }
    #
    #         QMessageBox QLabel {
    #             color: #EEEEEE;
    #         }
    #
    #         QMessageBox QPushButton {
    #             background-color: #00ADB5;
    #             color: white;
    #             border: none;
    #             padding: 8px 16px;
    #             border-radius: 4px;
    #             font-size: 14px;
    #             min-width: 80px;
    #         }
    #
    #         QMessageBox QPushButton:hover {
    #             background-color: #00B2B8;
    #         }
    #
    #         QMessageBox QPushButton:pressed {
    #             background-color: #008C8F;
    #         }
    #     """)
    #
    #     # Add standard button
    #     msg_box.setStandardButtons(QMessageBox.Ok)
    #
    #     # Execute the message box
    #     msg_box.exec()


