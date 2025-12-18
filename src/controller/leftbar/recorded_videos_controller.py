import json
import os
import shutil
import subprocess
import sys

import cv2
from PySide6.QtCore import QObject, Signal, QSize, Qt, QTimer
from PySide6.QtGui import QPixmap, QImage
import datetime as dt
import time

from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.video_player_dialog import VideoPlayerDialog
from src.view.components.confirmation_dialog_view import ConfirmationDialog
from src.models.cache_model import get_record_dir, get_cache_dir
import logging

logger = logging.getLogger(__name__)


class RecordedVideosController(QObject):

    status_recording_changed = Signal(str)

    def __init__(self, view, parent=None):
        super().__init__(parent)
        self.status_recording = None
        self.video_player_dialog = None
        self.SORT_TEXTS = {
            "newest": "Sort : Newest First",
            "oldest": "Sort : Oldest First",
            "largest": "Sort : Largest First",
            "smallest": "Sort : Smallest First"
        }
        self.video_list_file_json = os.path.join(get_cache_dir(), "cache/video_list_config.json")
        self.sort_order = "newest"
        self.pinned_items = set()
        self.ui = view
        
        self.trigger_to_run()
        self._connect_signals()

    def _connect_signals(self):
        self.ui.combo_sort.currentIndexChanged.connect(self.on_sort_changed)
        self.ui.btn_refresh.clicked.connect(self.load_sessions)
        self.ui.pin_toggled.connect(self._toggle_pin)
        self.ui.delete_video.connect(self._delete_video)
        self.ui.play_video.connect(self._play_first_media_or_open_dir)
        self.ui.toast_timer.timeout.connect(self.hide_toast)

        self.ui.btn_record.clicked.connect(lambda: self.on_button_click(self.ui.btn_record))
        self.ui.btn_pause.clicked.connect(lambda: self.on_button_click(self.ui.btn_pause))

    def trigger_to_run(self):
        self.load_sessions()
        self.value_sort_combo_default()
        self.sort_combo_default()
        self.on_sort_changed()

    def on_button_click(self, button):
        # Dapatkan teks dari tombol yang diklik
        button_text = button.text().strip()

        # Tentukan aksi berdasarkan teks tombol
        if button_text == "Start Record":
            self.status_recording = "record"
        elif button_text == "Stop Record":
            self.status_recording = "stop"
            self.load_sessions()
        elif button_text == "Pause Record":
            self.status_recording = "pause"
        elif button_text == "Resume Record":
            self.status_recording = "resume"

        self.on_status_recording_trigger(self.status_recording)

    def on_status_recording_trigger(self, value):
        self.set_status_recording(value)
        self.set_show_toast_record(value)
        self.status_recording_changed.emit(value)

    def show_toast(self, message, duration=3000):
        """Tampilkan toast dengan pesan tertentu selama durasi (ms)"""
        self.ui.toast_label.setText(message)
        self.ui.toast_label.show()

        # Start timer untuk auto-hide
        self.ui.toast_timer.start(duration)

    def hide_toast(self):
        """Sembunyikan toast"""
        self.ui.toast_label.hide()

    def set_show_toast_record(self, status):
        if status == "record":
            self.show_toast("Recording has started.", 3000)
        elif status == "pause":
            self.show_toast("Recording has been paused.", 3000)
        elif status == "stop":
            self.show_toast("Recording has been stopped and saved.",
                            3000)
        elif status == "resume":
            self.show_toast("Recording has resumed.", 3000)

    def set_status_recording(self, status):
        self.status_recording = status
        if status is None or status == "stop":
            self.ui.btn_record.setText("Start Record")
            self.ui.btn_record.setIcon(get_icon("record"))
            self.ui.btn_record.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
                StyleManager.BUTTON_TEXT_CENTER
            )
            self.ui.btn_pause.setText("Pause Record")
            self.ui.btn_pause.setIcon(get_icon("pause"))
            self.ui.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DEFAULT_STYLE +
                StyleManager.BUTTON_TEXT_CENTER
            )
            self.ui.btn_pause.hide()
        elif status == "record" or status == "resume":
            self.ui.btn_record.setText("Stop Record")
            self.ui.btn_record.setIcon(get_icon("stop"))
            self.ui.btn_record.setStyleSheet(
                StyleManager.STOP_RECORD_BUTTON_STYLE +
                StyleManager.BUTTON_TEXT_CENTER
            )
            self.ui.btn_pause.show()
            self.ui.btn_pause.setText("Pause Record")
            self.ui.btn_pause.setIcon(get_icon("pause"))
            self.ui.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DEFAULT_STYLE +
                StyleManager.BUTTON_TEXT_CENTER
            )
        elif status == "pause":
            self.ui.btn_record.setText("Stop Record")
            self.ui.btn_record.setIcon(get_icon("stop"))
            self.ui.btn_record.setStyleSheet(
                StyleManager.STOP_RECORD_BUTTON_STYLE +
                StyleManager.BUTTON_TEXT_CENTER
            )

            self.ui.btn_pause.setText("Resume Record")
            self.ui.btn_pause.setIcon(get_icon("start"))
            self.ui.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
                StyleManager.BUTTON_TEXT_CENTER
            )

    def _delete_video(self, path, name):
        reply = ConfirmationDialog.ask_yes_no(
            self.ui, f"Are you sure you want to delete '{name}'?\nThis action cannot be undone.",
            "Confirm Delete"
        )

        if reply:
            try:
                # Remove from pinned items if it was pinned
                if name in self.pinned_items:
                    self.pinned_items.remove(name)
                    # Save configuration after removing pinned item
                    self.save_config()

                # Delete the folder and all its contents
                shutil.rmtree(path)
                self.load_sessions()  # Refresh the list
                ConfirmationDialog.success(self.ui, f"'{name}' has been successfully deleted.", "Success")
            except Exception as e:
                logger.error(f"Failed to delete '{name}': {str(e)}")
                ConfirmationDialog.error(self.ui, f"Failed to delete '{name}': {str(e)}", "Error")

    def _toggle_pin(self, video_name, is_pinned):
        """Handle the pin toggle in the controller."""
        if is_pinned:
            logger.info(f"Pinning video: {video_name}")
            self.pinned_items.add(video_name)
        else:
            logger.info(f"Unpinning video: {video_name}")
            self.pinned_items.discard(video_name)

        self.save_config()
        self.load_sessions()

    def on_sort_changed(self):
        selected_text = self.ui.combo_sort.currentText()
        selected_sort = next((key for key, value in self.SORT_TEXTS.items() if value == selected_text), None)

        if selected_sort:
            self.sort_order = selected_sort
            logger.info(f"Sorting by: {self.SORT_TEXTS.get(self.sort_order)}")
            self.load_sessions()
            self.save_config()
        else:
            logger.warning("Unknown sorting option selected.")

    def value_sort_combo_default(self):
        self.ui.combo_sort.clear()
        self.ui.combo_sort.addItems(self.SORT_TEXTS.values())

    def sort_combo_default(self):
        """Load saved configuration and set default sort order."""
        try:
            # Load the config file if it exists
            if os.path.exists(self.video_list_file_json):
                with open(self.video_list_file_json, 'r') as f:
                    config = json.load(f)

                # Load the sort order from the config file
                if "sort_order" in config:
                    self.sort_order = config.get("sort_order", "newest")

                # Load pinned items from the config file
                if "pinned_items" in config:
                    self.pinned_items = set(config.get("pinned_items", []))

                # Set the combo box to the appropriate sort option
                sort_text = self.SORT_TEXTS.get(self.sort_order, "Sort : Newest First")
                self.ui.combo_sort.setCurrentText(sort_text)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            self.sort_order = "newest"
            self.pinned_items = set()
            self.ui.combo_sort.setCurrentText(self.SORT_TEXTS["newest"])

    def save_config(self):
        """Save configuration to JSON file"""
        try:
            config = {
                "sort_order": self.sort_order,
                "pinned_items": list(self.pinned_items)
            }

            # Ensure directory exists
            os.makedirs(os.path.dirname(self.video_list_file_json), exist_ok=True)
            with open(self.video_list_file_json, 'w') as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            logger.error(f"Error saving config: {e}")

    def load_sessions(self):
        # Clear existing items before adding new ones
        for i in reversed(range(self.ui.item_layout.count())):
            widget = self.ui.item_layout.itemAt(i).widget()
            if widget is not None:
                widget.deleteLater()

        session_dir = get_record_dir()

        if not session_dir or not os.path.isdir(session_dir):
            # Create directory if it doesn't exist
            os.makedirs(session_dir, exist_ok=True)
            return

        # ambil folder top-level
        dirs = []
        try:
            with os.scandir(session_dir) as it:
                for e in it:
                    if e.is_dir():
                        dirs.append(e.path)
        except OSError as e:
            logger.error(f"Error scanning directory: {e}")
            return

        # urutkan berdasarkan pilihan sort
        if self.sort_order == "newest":
            dirs.sort(key=self._folder_created_ts, reverse=True)
        elif self.sort_order == "oldest":
            dirs.sort(key=self._folder_created_ts)
        elif self.sort_order == "largest":
            dirs.sort(key=self._dir_size, reverse=True)
        elif self.sort_order == "smallest":
            dirs.sort(key=self._dir_size)

        # Pinned items should appear first regardless of sort order
        pinned_dirs = []
        regular_dirs = []

        for folder_path in dirs:
            name = os.path.basename(folder_path)
            if name in self.pinned_items:
                pinned_dirs.append(folder_path)
            else:
                regular_dirs.append(folder_path)

        dirs = pinned_dirs + regular_dirs

        videos = []
        for folder_path in dirs:
            name = os.path.basename(folder_path)
            size_bytes = self._dir_size(folder_path)
            size_str = self._human_size(size_bytes)
            ts = self._folder_created_ts(folder_path)
            time_str = dt.datetime.fromtimestamp(ts).strftime("%b %d, %Y")

            thumb = self._thumbnail_for_dir(folder_path, 266, 150)
            videos.append({
                "name": name,
                "size": size_str,
                "size_bytes": size_bytes,
                "time": time_str,
                "timestamp": ts,
                "thumb": thumb,
                "path": folder_path,
                "pinned": name in self.pinned_items
            })

        self.ui.add_item_list(videos)

    @staticmethod
    def _human_size(num_bytes: int) -> str:
        if num_bytes == 0:
            return "0 B"

        units = ["B", "KB", "MB", "GB", "TB", "PB"]
        size = float(num_bytes)
        for u in units:
            if size < 1024 or u == units[-1]:
                return f"{size:.1f} {u}" if u != "B" else f"{int(size)} {u}"
            size /= 1024
        return f"{num_bytes} B"

    @staticmethod
    def _dir_size(dir_path: str) -> int:
        total = 0
        try:
            for root, _, files in os.walk(dir_path):
                for f in files:
                    fp = os.path.join(root, f)
                    try:
                        total += os.path.getsize(fp)
                    except OSError:
                        pass
        except OSError:
            pass
        return total

    @staticmethod
    def _folder_created_ts(dir_path: str) -> float:
        """
        Windows: creation time (st_ctime).
        Unix/macOS: pakai waktu paling awal dari isi; fallback ke mtime folder.
        """
        try:
            st = os.stat(dir_path)
        except OSError:
            return 0.0

        if sys.platform.startswith("win"):
            return st.st_ctime

        earliest = st.st_mtime
        try:
            for root, dirs, files in os.walk(dir_path):
                for name in dirs + files:
                    fp = os.path.join(root, name)
                    try:
                        t = os.stat(fp).st_mtime
                        if t < earliest:
                            earliest = t
                    except OSError:
                        pass
        except OSError:
            pass
        return earliest

    @staticmethod
    def _pixmap_from_video_frame(video_path: str, w: int, h: int):
        if cv2 is None:
            return QPixmap()
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return QPixmap()

            ok, frame = cap.read()
            cap.release()
            if not ok or frame is None:
                return QPixmap()

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            hh, ww, _ = frame.shape
            qimg = QImage(frame.data, ww, hh, 3 * ww, QImage.Format_RGB888)
            pm = QPixmap.fromImage(qimg)
            return pm.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        except Exception as e:
            logger.error(f"Error extracting frame from video: {e}")
            return QPixmap()

    def _thumbnail_for_dir(self, dir_path: str, w: int = 160, h: int = 90) -> QPixmap:
        # 1) gambar top-level
        img_exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
        try:
            for name in os.listdir(dir_path):
                ext = os.path.splitext(name)[1].lower()
                if ext in img_exts:
                    pm = QPixmap(os.path.join(dir_path, name))
                    if not pm.isNull():
                        return pm.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        except OSError as e:
            logger.error(f"Error accessing images in directory: {e}")

        # 2) video top-level
        vid_exts = {".mp4", ".mov", ".avi", ".mkv"}
        try:
            for name in os.listdir(dir_path):
                ext = os.path.splitext(name)[1].lower()
                if ext in vid_exts:
                    pm = self._pixmap_from_video_frame(os.path.join(dir_path, name), w, h)
                    if not pm.isNull():
                        return pm
        except OSError as e:
            logger.error(f"Error accessing videos in directory: {e}")

        # 3) placeholder
        pm = QPixmap(w, h)
        pm.fill(Qt.darkGray)
        return pm

    def _play_first_media_or_open_dir(self, folder_path: str):
        video_exts = {".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv"}
        video_file = None
        
        if not self.video_player_dialog:
            self.video_player_dialog = VideoPlayerDialog()
        
        try:
            for name in sorted(os.listdir(folder_path)):
                ext = os.path.splitext(name)[1].lower()
                if ext in video_exts:
                    video_file = os.path.join(folder_path, name)
                    break
        except OSError as e:
            logger.error(f"Error accessing folder: {e}")
            self._open_path(folder_path)
            return

        if video_file:
            self.video_player_dialog.play_video(video_file)
            self.video_player_dialog.show()
        else:
            logger.info(f"No video file found in {folder_path}. Opening directory.")
            self._open_path(folder_path)

    @staticmethod
    def _open_path(path: str):
        """Membuka path (file atau folder) dengan aplikasi default sistem."""
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as e:
            logger.error(f"Error opening path with default app: {e}")
