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
    # Signal untuk mengontrol recording dan timer
    start_recording = Signal()  # Signal untuk memulai recording
    stop_recording = Signal()   # Signal untuk menghentikan recording
    update_timer = Signal(str)  # Signal untuk update timer text
    
    def __init__(self, view, parent=None):
        super().__init__(parent)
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
        
        # Status recording
        self.is_recording = False
        self.recording_start_time = None
        self.recorded_video_path = None
        
        # Timer untuk recording
        self.recording_timer = QTimer()
        self.recording_timer.timeout.connect(self._update_recording_timer)
        self.recording_duration = 0  # dalam detik
        
        # Signal untuk eksternal
        self.record_status_changed = Signal(bool)  # Status recording berubah
        self.recording_saved = Signal(str)  # Video disimpan dengan path
        
        self.trigger_to_run()
        self._connect_signals()

    def _connect_signals(self):
        self.ui.combo_sort.currentIndexChanged.connect(self.on_sort_changed)
        self.ui.btn_refresh.clicked.connect(self.load_sessions)
        self.ui.pin_toggled.connect(self._toggle_pin)
        self.ui.delete_video.connect(self._delete_video)
        self.ui.play_video.connect(self._play_first_media_or_open_dir)
        self.ui.record_toggled.connect(self._handle_record_toggled)
        
        # Connect untuk timer external
        self.start_recording.connect(self._start_recording_internal)
        self.stop_recording.connect(self._stop_recording_internal)

    def trigger_to_run(self):
        self.load_sessions()
        self.value_sort_combo_default()
        self.sort_combo_default()
        self.on_sort_changed()

    def _on_record_button_clicked(self):
        """Handle button click langsung (optional)"""
        logger.info(f"Record button clicked. Current state: {self.is_recording}")

    def _handle_record_toggled(self, checked):
        """Handle record toggle dari UI"""
        logger.info(f"Recording state changed to: {'Recording' if checked else 'Not Recording'}")
        
        if checked:
            # Memulai recording
            self.start_recording.emit()
        else:
            # Menghentikan recording
            self.stop_recording.emit()

    def _start_recording_internal(self):
        """Internal method untuk memulai recording"""
        if self.is_recording:
            logger.warning("Recording is already in progress")
            return
            
        self.is_recording = True
        self.recording_start_time = time.time()
        self.recording_duration = 0
        
        # Buat folder untuk recording baru
        timestamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        recording_dir = os.path.join(get_record_dir(), f"recording_{timestamp}")
        os.makedirs(recording_dir, exist_ok=True)
        self.recorded_video_path = recording_dir
        
        # Mulai timer
        self.recording_timer.start(1000)  # Update setiap 1 detik
        
        # Update UI timer melalui signal
        self._update_recording_timer()
        
        # Emit signal untuk external
        self.record_status_changed.emit(True)
        
        # Show toast notification
        self.ui.show_toast("Recording started...", 2000)
        
        logger.info(f"Recording started. Saving to: {recording_dir}")

    def _stop_recording_internal(self):
        """Internal method untuk menghentikan recording"""
        if not self.is_recording:
            logger.warning("No recording in progress")
            return
            
        self.is_recording = False
        
        # Hentikan timer
        self.recording_timer.stop()
        
        # Reset timer text
        self.update_timer.emit("")
        
        # Emit signal untuk external
        self.record_status_changed.emit(False)
        
        # Show toast notification
        self.ui.show_toast(f"Recording saved! Duration: {self._format_duration(self.recording_duration)}", 3000)
        
        # Emit signal bahwa video telah disimpan
        if self.recorded_video_path:
            self.recording_saved.emit(self.recorded_video_path)
        
        # Reset values
        self.recording_duration = 0
        self.recording_start_time = None
        
        # Refresh daftar video
        QTimer.singleShot(500, self.load_sessions)  # Delay sedikit sebelum refresh
        
        logger.info("Recording stopped")

    def _update_recording_timer(self):
        """Update durasi recording dan kirim ke UI"""
        if self.is_recording and self.recording_start_time:
            self.recording_duration = int(time.time() - self.recording_start_time)
            timer_text = f"● REC {self._format_duration(self.recording_duration)}"
            self.update_timer.emit(timer_text)

    def _format_duration(self, seconds):
        """Format durasi menjadi HH:MM:SS atau MM:SS"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"

    def get_recording_status(self):
        """Dapatkan status recording saat ini"""
        return self.is_recording

    def get_recording_duration(self):
        """Dapatkan durasi recording saat ini"""
        return self.recording_duration

    def get_recording_path(self):
        """Dapatkan path recording saat ini"""
        return self.recorded_video_path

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

    def set_record_state(self, is_recording):
        """Set state recording dari external (misal dari main controller)"""
        if self.is_recording != is_recording:
            if is_recording:
                self.start_recording.emit()
            else:
                self.stop_recording.emit()