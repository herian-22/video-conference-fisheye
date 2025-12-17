import os
import platform
import subprocess
import sys
import requests
from PySide6.QtCore import QObject, QUrl
import logging
from PySide6.QtGui import QDesktopServices, Qt
from PySide6.QtWidgets import QMessageBox, QFileDialog, QProgressDialog, QPushButton, QLabel
from src.controller.leftbar.download_controller import DownloadController
from src.view.components.style_view import StyleManager

logger = logging.getLogger(__name__)


class AboutMenuController(QObject):
    def __init__(self, view, parent=None):
        super().__init__(parent)
        self.ui = view
        self._connect_signals()

    def _connect_signals(self):
        self.ui.btn_archive.clicked.connect(self.open_older_archive)
        self.ui.btn_download.clicked.connect(self.check_for_updates)

    def open_older_archive(self):
        url = QUrl("https://github.com/perseverance-tech-tw/video-conference-app-release/releases")
        QDesktopServices.openUrl(url)

    def get_latest_tag_from_github(self, owner="perseverance-tech-tw", repo="video-conference-app-release"):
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

    def get_tag(self):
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

    def get_app_version(self):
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
                version = self.get_tag()
                return version

        except FileNotFoundError:
            return "Unknown"
        except Exception as e:
            logger.error(f"Error reading version file: {e}")
            return "error"

    def check_for_updates(self):
        owner = "perseverance-tech-tw"
        repo = "video-conference-app-release"

        latest_tag = self.get_latest_tag_from_github(owner, repo)
        if not latest_tag:
            QMessageBox.warning(self.ui, "Update", "Unable to fetch latest tags from GitHub.")
            return

        if platform.system() == "Windows":
            filename = f"FisheyeVideoConferenceSystem{latest_tag}.exe"
        elif platform.system() == "Linux":
            filename = f"FisheyeVideoConferenceSystem-{latest_tag}-linux.7z"
        download_url = f"https://github.com/{owner}/{repo}/releases/download/{latest_tag}/{filename}"

        suggested_dir = os.path.expanduser("~/Downloads")
        suggested_path = os.path.join(suggested_dir, filename)
        save_path, _ = QFileDialog.getSaveFileName(
            self.ui, "Save Installer", suggested_path, "Executable (*.exe);;All Files (*)"
        )
        if not save_path:
            return

        # Progress dialog (non-blocking; tetap di main thread)
        progress = QProgressDialog("Preparing for download...", "Cancel", 0, 0, self.ui)
        progress.setStyleSheet(StyleManager.LOADER_STYLE)
        progress.setWindowTitle("Downloading")
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)

        cancel_button = progress.findChild(QPushButton)
        if cancel_button:
            cancel_button.setStyleSheet(
            StyleManager.BUTTON_SMALL_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DANGER_STYLE
        )

        self._downloader = DownloadController(self)

        def on_meta(total: int):
            if total > 0:
                progress.setRange(0, 100)
                progress.setValue(0)
                size_text = f"Size: {total // (1024 * 1024)} MB"
                progress.setLabelText(size_text)
                label = progress.findChild(QLabel)
                if label:
                    label.setStyleSheet("font-size: 18px; font-weight: bold;")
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
            msg = QMessageBox(self.ui)
            msg.setWindowTitle("Finish")
            msg.setText(f"Download complete:\n{path}")
            msg.setIcon(QMessageBox.Information)
            ok_button = msg.addButton(QMessageBox.Ok)
            ok_button.setStyleSheet(StyleManager.QMESSAGEBOX_STYLESHEET)
            msg.exec()

        def on_failed(msg: str):
            progress.close()
            QMessageBox.critical(self.ui, "Fail", msg)

        def on_cancelled():
            progress.close()
            msg = QMessageBox(self.ui)
            msg.setWindowTitle("Canceled")
            msg.setText("Download canceled.")
            msg.setIcon(QMessageBox.Warning)
            ok_button = msg.addButton(QMessageBox.Ok)
            ok_button.setStyleSheet(StyleManager.QMESSAGEBOX_STYLESHEET)
            msg.exec()

        # connect signals
        self._downloader.meta.connect(on_meta)
        self._downloader.status.connect(on_status)
        self._downloader.progress.connect(on_progress)
        self._downloader.finished.connect(on_finished)
        self._downloader.failed.connect(on_failed)
        self._downloader.cancelled.connect(on_cancelled)
        progress.canceled.connect(self._downloader.cancel)
        self._downloader.start(download_url, save_path)

