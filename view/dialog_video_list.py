# view/dialog_video_list.py
import os
import sys

import cv2
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QHBoxLayout,
    QLabel, QWidget, QPushButton, QFrame, QScrollArea
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QIcon, QImage, QCloseEvent
import models.cache_model as cache_model
import datetime as dt


class VideoItemWidget(QWidget):
    """Widget kustom untuk menampilkan satu item video (thumbnail, info, tombol)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        # Main layout horizontal
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 8, 12, 8)
        main_layout.setSpacing(12)

        # === Thumbnail ===
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setFixedSize(160, 90)  # 16:9 aspect ratio
        self.thumbnail_label.setStyleSheet("""
            QLabel {
                background-color: #1E1E1E;
                border: 1px solid #444;
                border-radius: 8px;
            }
        """)
        self.thumbnail_label.setAlignment(Qt.AlignCenter)
        self.thumbnail_label.setText("No Preview")

        # === Info Panel (vertical layout) ===
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)

        # Judul video
        self.title_label = QLabel("video_recording_2024.mp4")
        self.title_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: white;
                background-color: transparent;
            }
        """)
        self.title_label.setMaximumWidth(300)

        # Ukuran file
        self.size_label = QLabel("Size: 15.4 MB")
        self.size_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #BBBBBB;
                background-color: transparent;
            }
        """)

        # Tanggal/Waktu rekam
        self.time_label = QLabel("Recorded: Oct 1, 2024")
        self.time_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #999999;
                background-color: transparent;
            }
        """)

        info_layout.addWidget(self.title_label)
        info_layout.addWidget(self.size_label)
        info_layout.addWidget(self.time_label)
        info_layout.addStretch()

        # === Play ===
        self.play_button = QPushButton("▶ Play")
        self.play_button.setFixedSize(80, 36)
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: #00BFA5;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #00735C;
            }
        """)

        # === Play Original Video ===
        self.play_original_button = QPushButton("▶ Play Original Video")
        self.play_original_button.setFixedSize(160, 36)
        self.play_original_button.setStyleSheet("""
            QPushButton {
                background-color: #00BFA5;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #00735C;
            }
        """)

        # Tambahkan ke layout utama
        main_layout.addWidget(self.thumbnail_label)
        main_layout.addLayout(info_layout)
        main_layout.addStretch()
        main_layout.addWidget(self.play_original_button, alignment=Qt.AlignVCenter)
        main_layout.addWidget(self.play_button, alignment=Qt.AlignVCenter)


class VideoListDialog(QDialog):
    """Dialog utama untuk menampilkan daftar video"""
    def __init__(self, parent=None, worker=None):
        super().__init__(parent)
        self.setWindowTitle("Recorded Video List")
        self.resize(800, 850)
        self.setup_ui()
        self.worker = worker

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # === Header ===
        header = QLabel("Recorded Videos")
        header.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: white;
            padding: 10px 0;
        """)
        header.setAlignment(Qt.AlignLeft)
        layout.addWidget(header)

        # === Garis pemisah ===
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #444;")
        layout.addWidget(line)

        # === List Widget ===
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
                color: white;
            }
            QListWidget::item {
                height: 100px;
                border-bottom: 1px solid #333;
                padding: 0;
            }
            QListWidget::item:hover {
                background-color: #333;
            }
            QListWidget::item:selected {
                background-color: #0A6E68;
                border-left: 3px solid #00BFA5;
            }
        """)
        self.list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        layout.addWidget(self.list_widget)

        # === Footer Buttons ===
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setFixedSize(100, 35)
        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #555;
            }
        """)
        self.refresh_button.clicked.connect(lambda: self.load_sessions())

        self.close_button = QPushButton("Close")
        self.close_button.setFixedSize(100, 35)
        self.close_button.setStyleSheet("""
            QPushButton {
                background-color: #00BFA5;
                color: white;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
        """)
        self.close_button.clicked.connect(lambda: self.reject())
        button_layout.addWidget(self.refresh_button)
        button_layout.addWidget(self.close_button)
        layout.addLayout(button_layout)

        # Dummy data (untuk preview UI)
        self.load_sessions()

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()
    def load_sessions(self):
        session_dir = cache_model.get_record_dir()
        self.list_widget.clear()

        if not session_dir or not os.path.isdir(session_dir):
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

        # urutkan terbaru dulu
        dirs.sort(key=self._folder_created_ts, reverse=True)
        videos = []
        for folder_path in dirs:
            name = os.path.basename(folder_path)
            size_str = self._human_size(self._dir_size(folder_path))
            ts = self._folder_created_ts(folder_path)
            time_str = dt.datetime.fromtimestamp(ts).strftime("%b %d, %Y")

            thumb = self._thumbnail_for_dir(folder_path, 160, 90)
            videos.append({
                "name": name,
                "size": size_str,
                "time": time_str,
                "thumb": thumb,  # QPixmap
                "path": folder_path  # simpan path buat tombol Play
            })

        for video in videos:
            if video['size'] != "0 B":
                widget = VideoItemWidget()
                widget.title_label.setText(video["name"])
                widget.size_label.setText(f"Size: {video['size']}")
                widget.time_label.setText(f"Recorded: {video['time']}")

                # Simulasi thumbnail (bisa diganti dengan QPixmap asli nanti)
                pixmap = QPixmap(160, 90)
                pixmap.fill(Qt.darkGray)
                widget.thumbnail_label.setPixmap(video["thumb"])
                # tombol Play: buka media pertama di folder (atau foldernya)
                widget.play_button.clicked.connect(
                    lambda _=False, p=video["path"]: self._play_first_media_or_open_dir(p)
                )
                # Tambahkan ke list
                item = QListWidgetItem(self.list_widget)
                item.setSizeHint(widget.sizeHint() + QSize(0, 16))
                self.list_widget.addItem(item)
                self.list_widget.setItemWidget(item, widget)

    @staticmethod
    def _human_size(num_bytes: int) -> str:
        units = ["B", "KB", "MB", "GB", "TB", "PB"]
        size = float(num_bytes)
        for u in units:
            if size < 1024 or u == units[-1]:
                return f"{size:.1f} {u}" if u != "B" else f"{int(size)} {u}"
            size /= 1024

    @staticmethod
    def _dir_size(dir_path: str) -> int:
        total = 0
        for root, _, files in os.walk(dir_path):
            for f in files:
                fp = os.path.join(root, f)
                try:
                    total += os.path.getsize(fp)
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
        for root, dirs, files in os.walk(dir_path):
            for name in dirs + files:
                fp = os.path.join(root, name)
                try:
                    t = os.stat(fp).st_mtime
                    if t < earliest:
                        earliest = t
                except OSError:
                    pass
        return earliest

    @staticmethod
    def _pixmap_from_video_frame(video_path: str, w: int, h: int):
        if cv2 is None:
            return None
        cap = cv2.VideoCapture(video_path)
        ok, frame = cap.read()
        cap.release()
        if not ok or frame is None:
            return None
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hh, ww, _ = frame.shape
        qimg = QImage(frame.data, ww, hh, 3 * ww, QImage.Format_RGB888).copy()
        pm = QPixmap.fromImage(qimg)
        return pm.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)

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
                    if pm:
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
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.system(f'open "{path}"')
            else:
                os.system(f'xdg-open "{path}"')
        except Exception:
            pass

    def _play_first_media_or_open_dir(self, folder_path: str):
        media_exts = {".mp4", ".mov", ".avi", ".mkv", ".mp3", ".wav", ".m4a"}
        chosen = None
        try:
            for name in sorted(os.listdir(folder_path)):
                ext = os.path.splitext(name)[1].lower()
                if ext in media_exts:
                    chosen = os.path.join(folder_path, name)
                    break
        except OSError:
            pass

        self._open_path(chosen if chosen else folder_path)