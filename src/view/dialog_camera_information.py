import os
import sys
import platform
from PySide6.QtGui import QCloseEvent, QDesktopServices
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFormLayout, QFrame, QMessageBox, \
    QProgressDialog, QFileDialog
from PySide6.QtCore import Qt, QUrl
from src.config import get_icon
from src.controller.download_worker import QtDownloader
import subprocess
import logging
logger = logging.getLogger(__name__)


import requests

def get_latest_tag_from_github(owner="perseverance-tech-tw", repo="video-conference-app-release"):
    url = f"https://api.github.com/repos/{owner}/{repo}/tags"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        tags = response.json()

        if not tags:
            return None  # No tags found

        # API GitHub biasanya mengembalikan newest → oldest
        latest_tag = tags[0]["name"]
        return latest_tag
    except requests.RequestException as e:
        logger.error(f"Error fetching tags: {e}")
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


def open_older_archive():
    url = QUrl("https://github.com/perseverance-tech-tw/video-conference-using-fisheye/releases")
    QDesktopServices.openUrl(url)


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
        title_label.setStyleSheet("font-size: 20px; font-weight: bold;")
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

        # Button layout
        button_layout = QHBoxLayout()

        # checkupdate button
        self.check_update_button = QPushButton("Download new version")
        self.check_update_button.setStyleSheet("""
                            QPushButton {
                                background-color: #00473E;
                                color: white;
                                font-size: 14px;
                                padding: 9px 18px;
                                border-radius: 5px;
                                border: none;
                            }
                            QPushButton:hover {
                                background-color: #008E76;
                            }
                            QPushButton:pressed {
                                background-color: #00735C;
                            }
                        """)
        self.check_update_button.clicked.connect(self.check_for_updates)
        button_layout.addWidget(self.check_update_button)

        # Older Archive Button
        self.older_archive_button = QPushButton("Older Archive")
        self.older_archive_button.setStyleSheet("""
                            QPushButton {
                                background-color: #00473E;
                                color: white;
                                font-size: 14px;
                                padding: 9px 18px;
                                border-radius: 5px;
                                border: none;
                            }
                            QPushButton:hover {
                                background-color: #008E76;
                            }
                            QPushButton:pressed {
                                background-color: #00735C;
                            }
                        """)
        self.older_archive_button.clicked.connect(open_older_archive)
        button_layout.addWidget(self.older_archive_button)

        # Get camera information
        open_time_str = self.start_time.strftime("%Y-%m-%d %H:%M:%S")
        current_user = os.getlogin()

        latest_tag = get_latest_tag_from_github()

        if getattr(sys, 'frozen', False):
            # Berjalan sebagai bundled app (.exe)
            base_path = sys._MEIPASS
            version_file_path = os.path.join(base_path, 'version.txt')
            with open(version_file_path, 'r') as f:
                tag = f.read().strip()
            if tag == latest_tag:
                version_tag = tag
                self.check_update_button.hide()
            else:
                version_tag = f"{tag} (Version {latest_tag} is ready)"
                self.check_update_button.show()
        elif latest_tag == None:
            version_tag = f"You are in development mode."
            self.check_update_button.hide()
        else:
            tag = app_version
            if tag == latest_tag:
                version_tag = tag
                self.check_update_button.hide()
            else:
                version_tag = f"{tag} (Version {latest_tag} is ready)"
                self.check_update_button.show()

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
            label.setStyleSheet("font-size: 16px; font-weight: bold; color: #DDDDDD;")

            value = QLabel(str(value_text))
            value.setStyleSheet("font-size: 16px; color: white;")
            value.setWordWrap(True)  # Allows text to wrap if it's too long

            form_layout.addRow(label, value)

        main_layout.addWidget(info_frame)
        main_layout.addStretch()  # Add stretch to push button to the bottom

        # close button
        close_button = QPushButton("Close")
        close_button.setStyleSheet("""
                    QPushButton {
                        background-color: #8A0000;
                        color: white;
                        font-size: 16px;
                        font-weight: normal;
                        padding: 9px 18px;  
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
        close_button.clicked.connect(self.accept)

        button_layout.addStretch()
        button_layout.addWidget(close_button)
        main_layout.addLayout(button_layout)

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        self.reject()
        event.accept()

    def check_for_updates(self):
        owner = "perseverance-tech-tw"
        repo = "video-conference-app-release"

        latest_tag = get_latest_tag_from_github(owner, repo)
        if not latest_tag:
            QMessageBox.warning(self, "Update", "Unable to fetch latest tags from GitHub.")
            return

        if platform.system() == "Windows":
            filename = f"FisheyeVideoConferenceSystem{latest_tag}.exe"
        elif platform.system() == "Linux":
            filename = f"FisheyeVideoConferenceSystem-{latest_tag}-linux.7z"
        download_url = f"https://github.com/{owner}/{repo}/releases/download/{latest_tag}/{filename}"

        suggested_dir = os.path.expanduser("~/Downloads")
        suggested_path = os.path.join(suggested_dir, filename)
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Installer", suggested_path, "Executable (*.exe);;All Files (*)"
        )
        if not save_path:
            return

        # Progress dialog (non-blocking; tetap di main thread)
        progress = QProgressDialog("Preparing for download...", "Cancel", 0, 0, self)
        progress.setWindowTitle("Downloading")
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)

        # Ambil tombol Cancel dan beri style seperti close_button
        cancel_button = progress.findChild(QPushButton)
        if cancel_button:
            cancel_button.setStyleSheet("""
                QPushButton {
                    background-color: #8A0000;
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

        # Simpan sebagai atribut agar tidak di-GC
        self._downloader = QtDownloader(self)

        def on_meta(total: int):
            if total > 0:
                progress.setRange(0, 100)
                progress.setValue(0)
                progress.setLabelText(f"Size: {total // (1024 * 1024)} MB")
            else:
                progress.setRange(0, 0)

        def on_status(text: str):
            progress.setLabelText(text)

        def on_progress(pct: int):
            if progress.maximum() == 0:
                progress.setRange(0, 100)
            progress.setValue(pct)

        def on_finished(path: str):
            progress.close()
            msg = QMessageBox(self)
            msg.setWindowTitle("Finish")
            msg.setText(f"Download complete:\n{path}")
            msg.setIcon(QMessageBox.Information)

            ok_button = msg.addButton(QMessageBox.Ok)
            ok_button.setStyleSheet("""
                QPushButton {
                    background-color: #8A0000;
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

            msg.exec()

        def on_failed(msg: str):
            progress.close()
            QMessageBox.critical(self, "Fail", msg)

        def on_cancelled():
            progress.close()
            msg = QMessageBox(self)
            msg.setWindowTitle("Canceled")
            msg.setText("Download canceled.")
            msg.setIcon(QMessageBox.Warning)

            ok_button = msg.addButton(QMessageBox.Ok)
            ok_button.setStyleSheet("""
                QPushButton {
                    background-color: #8A0000;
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

            msg.exec()

        # connect signals
        self._downloader.meta.connect(on_meta)
        self._downloader.status.connect(on_status)
        self._downloader.progress.connect(on_progress)
        self._downloader.finished.connect(on_finished)
        self._downloader.failed.connect(on_failed)
        self._downloader.cancelled.connect(on_cancelled)

        progress.canceled.connect(self._downloader.cancel)

        # Start (asynchronous, tidak nge-freeze)
        self._downloader.start(download_url, save_path)
