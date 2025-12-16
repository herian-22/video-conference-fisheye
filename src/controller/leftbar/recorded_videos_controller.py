import json
import os
import shutil
import subprocess
import sys

import cv2
from PySide6.QtCore import QObject, Signal, QSize, Qt
from PySide6.QtGui import QPixmap, QImage
import datetime as dt


from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager

from src.view.components.video_player_dialog import VideoPlayerDialog
from src.view.components.confirmation_dialog_view import ConfirmationDialog
from src.models.cache_model import get_record_dir, get_cache_dir
import logging

logger = logging.getLogger(__name__)


class RecordedVideosController(QObject):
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
        self.is_recording = False
        self.trigger_to_run()
        self._connect_signals()

    def _connect_signals(self):
        self.ui.combo_sort.currentIndexChanged.connect(self.on_sort_changed)
        self.ui.btn_refresh.clicked.connect(self.load_sessions)
        self.ui.pin_toggled.connect(self._toggle_pin)
        self.ui.delete_video.connect(self._delete_video)
        self.ui.play_video.connect(self._play_first_media_or_open_dir)
        self.ui.record_toggled.connect(self._handle_record_toggled)
        self.ui.btn_record.clicked.connect(self._on_record_button_clicked)

    def trigger_to_run(self):
        self.load_sessions()
        self.value_sort_combo_default()
        self.sort_combo_default()
        self.on_sort_changed()

    # self.ui.setup_ui()

    def _on_record_button_clicked(self):
        """Handle button click langsung (optional)"""
        # Hanya untuk logging/debugging
        print(f"Record button clicked. Current state: {self.is_recording}")

    def _handle_record_toggled(self, checked):
        """Handle record toggle dari UI"""
        self.is_recording = checked
        print(f"Recording state changed to: {'Recording' if checked else 'Not Recording'}")


    def _delete_video(self, path, name):
        reply = ConfirmationDialog.ask_yes_no(
            self.ui, f"Are you sure you want to delete '{name}'?\nThis action cannot be undone."
            , "Confirm Delete"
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
                ConfirmationDialog.error(self.ui, f"Failed to delete '{name}': {str(e)}", "Error")

    def _toggle_pin(self, video_name, is_pinned):
        """Handle the pin toggle in the controller."""
        if is_pinned:
            print(f"Pinning video: {video_name}")
            # Logic to pin the video (e.g., add to pinned items)
            self.pinned_items.add(video_name)
        else:
            print(f"Unpinning video: {video_name}")
            # Logic to unpin the video (e.g., remove from pinned items)
            self.pinned_items.discard(video_name)

        # After handling the pin/unpin logic, you might want to update the UI

        self.save_config()
        self.load_sessions()

    def on_sort_changed(self):
        selected_text = self.ui.combo_sort.currentText()
        selected_sort = next((key for key, value in self.SORT_TEXTS.items() if value == selected_text), None)

        if selected_sort:
            self.sort_order = selected_sort
            print(f"Sorting by: {self.SORT_TEXTS.get(self.sort_order)}")

            self.load_sessions()

            self.save_config()
            # Log the selected sorting order
            # Implement sorting logic here based on `self.sort_order`
        else:
            print("Unknown sorting option selected.")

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
                self.ui.combo_sort.setCurrentText(sort_text)  # Use setCurrentText to set the combo box value
        except Exception as e:
            print(f"Error loading config: {e}")
            # Fallback to default values in case of error
            self.sort_order = "newest"
            self.pinned_items = set()
            # Optionally, you can also reset the combo box to the default sort option:
            self.ui.combo_sort.setCurrentText(self.SORT_TEXTS["newest"])

    def save_config(self):
        """Save configuration to JSON file"""
        try:
            config = {
                "sort_order": self.sort_order,
                "pinned_items": list(self.pinned_items)
            }

            # Ensure directory exists
            with open(self.video_list_file_json, 'w') as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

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
        except OSError:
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
                "thumb": thumb,  # QPixmap
                "path": folder_path,  # simpan path buat tombol Play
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
        except Exception:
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
        except OSError:
            pass

        # 2) video top-level
        vid_exts = {".mp4", ".mov", ".avi", ".mkv"}
        try:
            for name in os.listdir(dir_path):
                ext = os.path.splitext(name)[1].lower()
                if ext in vid_exts:
                    pm = self._pixmap_from_video_frame(os.path.join(dir_path, name), w, h)
                    if not pm.isNull():
                        return pm
        except OSError:
            pass

        # 3) placeholder
        pm = QPixmap(w, h)
        pm.fill(Qt.darkGray)
        return pm

    # ----------------- Play/Open helpers -----------------
    @staticmethod
    def _open_path(path: str):
        """Membuka path (file atau folder) dengan aplikasi default sistem."""
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                # Gunakan subprocess untuk menghindari pemblokiran
                subprocess.Popen(["open", path])
            else:
                # Linux: xdg-open adalah standar yang lebih baik
                subprocess.Popen(["xdg-open", path])
        except Exception as e:
            print(f"Error opening path with default app: {e}")

    def _play_first_media_or_open_dir(self, folder_path: str):
        video_exts = {".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv"}
        video_file = None
        if not self.video_player_dialog:
            # Create a new dialog instance if it doesn't exist
            self.video_player_dialog = VideoPlayerDialog()
        try:
            for name in sorted(os.listdir(folder_path)):
                ext = os.path.splitext(name)[1].lower()
                if ext in video_exts:
                    video_file = os.path.join(folder_path, name)
                    break
        except OSError as e:
            print(f"Error accessing folder: {e}")
            self._open_path(folder_path)
            return

        if video_file:
            self.video_player_dialog.play_video(video_file)
        else:
            print(f"No video file found in {folder_path}. Opening directory.")
            self._open_path(folder_path)