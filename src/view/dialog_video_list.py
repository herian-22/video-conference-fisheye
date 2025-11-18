import os
import sys
import subprocess
import shutil
import json
from src.models.config import get_icon

import cv2
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QHBoxLayout,
    QLabel, QWidget, QPushButton, QFrame, QMessageBox, QMenu, QSlider, QStyle
)
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtCore import Qt, QEvent, QUrl
# -------------------------------------
from PySide6.QtGui import QPixmap, QImage, QCloseEvent, QAction
from src.models.styles import StyleManager
import src.models.cache_model as cache_model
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

        # Size
        self.size_label = QLabel("Size: 15.4 MB")
        self.size_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #BBBBBB;
                background-color: transparent;
            }
        """)

        # Date/time record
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

        # === Button Container ===
        button_layout = QHBoxLayout()
        button_layout.setSpacing(6)
        
        # Pin button - menggunakan teks sebagai fallback jika icon tidak tersedia
        self.pin_button = QPushButton()
        self.pin_button.setToolTip("Pin/Unpin this video")
        self.pin_button.setIcon(get_icon("pin"))
        self.pin_button.setFixedSize(36, 36)
        self.pin_button.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #555;
            }
            QPushButton:pressed {
                background-color: #333;
            }
            QPushButton:checked {
                background-color: #FFA000;
                color: black;
            }
            QPushButton:checked:hover {
                background-color: #FF8F00;
            }
        """ + StyleManager.TOOLTIP_STYLE)
        self.pin_button.setCheckable(True)
        
        # Delete button - menggunakan teks sebagai fallback
        self.delete_button = QPushButton()
        self.delete_button.setToolTip("Delete this video")
        self.delete_button.setIcon(get_icon("delete"))
        self.delete_button.setFixedSize(36, 36)
        self.delete_button.setStyleSheet("""
            QPushButton {
                background-color: #D32F2F;
                color: white;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #B71C1C;
            }
            QPushButton:pressed {
                background-color: #9A0007;
            }
        """ + StyleManager.TOOLTIP_STYLE)
        
        # Play button
        self.play_button = QPushButton("▶ Play")
        self.play_button.setToolTip("Play this video")
        self.play_button.setFixedSize(80, 36)
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: #00473E;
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
        """ + StyleManager.TOOLTIP_STYLE)

        button_layout.addWidget(self.pin_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.play_button)

        # Tambahkan ke layout utama
        main_layout.addWidget(self.thumbnail_label)
        main_layout.addLayout(info_layout)
        main_layout.addStretch()
        main_layout.addLayout(button_layout)

class VideoPlayerDialog(QDialog):
    """Dialog untuk memutar video dengan loop dan kontrol."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Video Player")
        self.setMinimumSize(800, 600) 
        self.setWindowFlags(self.windowFlags() | Qt.WindowCloseButtonHint)
        
        self.total_duration = 0

        # --- Inisialisasi komponen multimedia ---
        self.media_player = QMediaPlayer()
        self.video_widget = QVideoWidget()
        self.audio_output = QAudioOutput()
        
        self.media_player.setVideoOutput(self.video_widget)
        self.media_player.setAudioOutput(self.audio_output)
        
        # --- (BARU) Buat Tombol dan Slider Kontrol ---
        self.play_pause_button = QPushButton()
        # Atur ikon default ke "Play"
        self.play_pause_button.setIcon(
            self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay)
        )
        self.play_pause_button.setFixedSize(40, 30) # Ukuran tombol

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 0) # Default range 0

        self.duration_label = QLabel("00:00 / 00:00")
        self.duration_label.setStyleSheet("""
            QLabel {
                color: #BBBBBB; 
                font-size: 12px;
                padding-left: 5px; 
            }
        """)
        self.duration_label.setMinimumWidth(90) # Beri ruang
        self.duration_label.setAlignment(Qt.AlignCenter)

        # --- (BARU) Buat Layout untuk Kontrol ---
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(5, 5, 5, 5) # Sedikit padding
        controls_layout.addWidget(self.play_pause_button)
        controls_layout.addWidget(self.slider)

        controls_layout.addWidget(self.duration_label)

        controls_widget = QWidget()
        controls_widget.setLayout(controls_layout)
        # Beri sedikit warna latar belakang agar kontras
        controls_widget.setStyleSheet("background-color: #1A1A1A;") 

        # --- (MODIFIKASI) Layout Utama ---
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0) # Hapus margin
        main_layout.setSpacing(0) # Hapus spasi antar widget
        
        main_layout.addWidget(self.video_widget, 1) # Video (stretch factor 1)
        main_layout.addWidget(controls_widget, 0)  # Kontrol (stretch factor 0)
        
        self.setLayout(main_layout)

        # --- (BARU) Hubungkan Sinyal Kontrol ---
        # 1. Tombol Play/Pause
        self.play_pause_button.clicked.connect(self.toggle_play_pause)
        # 2. Update ikon tombol saat state berubah (misal: selesai, di-pause)
        self.media_player.playbackStateChanged.connect(self.update_play_pause_icon)
        
        # 3. Hubungkan Slider ke Player
        self.slider.sliderMoved.connect(self.media_player.setPosition)
        # 4. Hubungkan Player ke Slider (durasi total)
        self.media_player.durationChanged.connect(self._on_duration_changed)
        # 5. Hubungkan Player ke Slider (posisi saat ini)
        self.media_player.positionChanged.connect(self.update_slider_position)
    

    # --- (BARU) Method untuk tombol Play/Pause ---
    def toggle_play_pause(self):
        state = self.media_player.playbackState()
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.media_player.pause()
        else:
            # Ini akan menangani PausedState dan StoppedState
            self.media_player.play()

    # --- (BARU) Method untuk update ikon tombol ---
    def update_play_pause_icon(self, state):
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.play_pause_button.setIcon(
                self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPause)
            )
        else:
            self.play_pause_button.setIcon(
                self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay)
            )

    # --- (BARU) Method untuk update posisi slider ---
    def update_slider_position(self, position):
        # Cek ini agar slider tidak "melompat" saat user sedang menariknya
        if not self.slider.isSliderDown():
            self.slider.setValue(position)
        
        current_time = self._format_time(position)
        total_time = self._format_time(self.total_duration)
        self.duration_label.setText(f"{current_time} / {total_time}")

    def play_video(self, video_path):
        """Mulai memutar video yang diberikan dari path file lokal."""
        media_content = QUrl.fromLocalFile(video_path)
        self.media_player.setSource(media_content)
        
        # Sesuai permintaan: loop tak terbatas
        self.media_player.setLoops(QMediaPlayer.Infinite) 
        
        self.media_player.play()
        
        # (BARU) Reset slider ke 0 saat video baru dimainkan
        self.slider.setValue(0)

        self.total_duration = 0
        self.duration_label.setText("00:00 / 00:00")
        
        # Tampilkan dialog
        self.show()
        
        # Posisikan di tengah
        if self.parent():
            self.move(self.parent().geometry().center() - self.rect().center())
        else:
            try:
                screen_geometry = self.screen().geometry()
                self.move(screen_geometry.center() - self.rect().center())
            except AttributeError:
                pass 

    @staticmethod
    def _format_time(ms):
        """Konversi milidetik ke string MM:SS"""
        total_seconds = ms // 1000
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes:02}:{seconds:02}"

    # --- (BARU) Method untuk sinyal durasi ---
    def _on_duration_changed(self, duration):
        """Slot untuk update durasi total."""
        self.slider.setMaximum(duration)
        self.total_duration = duration
        # Panggil update_slider_position untuk memperbarui label
        self.update_slider_position(self.media_player.position())

    def closeEvent(self, event):
        """Pastikan video berhenti saat dialog player ditutup."""
        self.media_player.stop()
        try:
            self.media_player.deleteLater()
            self.video_widget.deleteLater()
            self.audio_output.deleteLater()
        except Exception:
            pass
        event.accept()



class VideoListDialog(QDialog):
    """Dialog utama untuk menampilkan daftar video"""
    def __init__(self, parent=None, worker=None):
        super().__init__(parent)
        self.setWindowTitle("Recorded Video List")
        self.setFixedSize(800, 850)
        # Initialize attributes before calling setup_ui
        self.worker = worker
        self.pinned_items = set()   # Set to track pinned items
        record_dir = cache_model.get_record_dir()
        self.setWindowFlags(self.windowFlags() | Qt.WindowCloseButtonHint | Qt.MSWindowsFixedSizeDialogHint)
        
        # Fallback jika record_dir masih None
        if not record_dir:
            # Gunakan direktori default di folder home user
            home_dir = os.path.expanduser("~")
            record_dir = os.path.join(home_dir, "MoilApp_Records")
        
        self.config_file = os.path.join(record_dir, "video_list_config.json")
        self.player_dialog = VideoPlayerDialog(self)
        # Initialize sort_order with default value
        self.sort_order = "newest"  # Default sort order
        
        self.setup_ui()
        
        # Load saved configuration
        self.load_config()
        self.load_sessions()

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
                border-left: 3px solid #00473E;
            }
        """)
        self.list_widget.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        layout.addWidget(self.list_widget)

        # === Footer Buttons ===
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        # Sort button with dropdown menu
        self.sort_button = QPushButton("Sort: Newest First")
        self.sort_button.setToolTip("Change sort order")
        self.sort_button.setFixedSize(150, 35)
        self.sort_button.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #555;
            }
        """ + StyleManager.TOOLTIP_STYLE)
        self.sort_button.clicked.connect(self.show_sort_menu)
        
        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setToolTip("Reload video list")
        self.refresh_button.setFixedSize(100, 35)
        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color:  #00473E; 
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
        """ + StyleManager.TOOLTIP_STYLE)
        self.refresh_button.clicked.connect(self.load_sessions)

        self.close_button = QPushButton("Close")
        self.close_button.setFixedSize(100, 35)
        self.close_button.setStyleSheet("""
            QPushButton {
                background-color: #8A0000;
                color: white;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #FF4C4C;
            }
        """ + StyleManager.TOOLTIP_STYLE)
        self.close_button.clicked.connect(self.close)
        
        button_layout.addWidget(self.sort_button)
        button_layout.addWidget(self.refresh_button)
        button_layout.addWidget(self.close_button)
        layout.addLayout(button_layout)

        # Load data
        self.load_sessions()

    def _clear_list_widget(self):
        # Buang dari belakang agar indeks aman
        for i in range(self.list_widget.count() - 1, -1, -1):
            item = self.list_widget.takeItem(i)
            w = self.list_widget.itemWidget(item)
            if w:
                w.setParent(None)
                w.deleteLater()

    def changeEvent(self, event):
        if event.type() == QEvent.WindowStateChange:
            self.load_sessions()

    def get_record_dir(self):
        """Get record directory with fallback"""
        if self.worker and hasattr(self.worker, 'get_record_dir'):
            record_dir = self.worker.get_record_dir()
        else:
            record_dir = cache_model.get_record_dir()
        
        if not record_dir:
            # Fallback to default directory
            home_dir = os.path.expanduser("~")
            record_dir = os.path.join(home_dir, "MoilApp_Records")
        
        # Ensure directory exists
        os.makedirs(record_dir, exist_ok=True)
        return record_dir

    def load_config(self):
        """Load configuration from JSON file"""
        try:
            # Update config file path in case it changed
            record_dir = cache_model.get_cache_dir()
            self.config_file = os.path.join(record_dir, "cache/video_list_config.json")
            
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    
                # Load sort order
                if "sort_order" in config:
                    self.sort_order = config.get("sort_order", "newest")
                
                # Load pinned items
                if "pinned_items" in config:
                    self.pinned_items = set(config.get("pinned_items", []))
                
                # Update sort button text
                sort_texts = {
                    "newest": "Newest First",
                    "oldest": "Oldest First", 
                    "largest": "Largest First",
                    "smallest": "Smallest First"
                }
                self.sort_button.setText(f"Sort: {sort_texts.get(self.sort_order, 'Newest First')}")
        except Exception as e:
            print(f"Error loading config: {e}")
            # Fallback to default values
            self.sort_order = "newest"
            self.pinned_items = set()

    def save_config(self):
        """Save configuration to JSON file"""
        try:
            config = {
                "sort_order": self.sort_order,
                "pinned_items": list(self.pinned_items)
            }
            
            # Ensure directory exists
            record_dir = cache_model.get_cache_dir()
            self.config_file = os.path.join(record_dir, "cache/video_list_config.json")
            os.makedirs(record_dir, exist_ok=True)
            
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog daftar video ditutup."""
        # Simpan konfigurasi
        self.save_config()

        # Hentikan video jika masih diputar
        if hasattr(self, "player_dialog") and self.player_dialog is not None:
            try:
                self.player_dialog.media_player.stop()
                del self.player_dialog
            except Exception:
                pass

        # Bersihkan daftar dan tutup dialog
        self._clear_list_widget()
        event.accept()
        super().closeEvent(event)


    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._force_redraw_list_items()

    def showEvent(self, event):
        super().showEvent(event)
        self._force_redraw_list_items()

    def _force_redraw_list_items(self):
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            widget = self.list_widget.itemWidget(item)
            if widget:
                widget.update()
                widget.repaint()
        
    def load_sessions(self):
        session_dir = self.get_record_dir()
        self.list_widget.clear()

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

            thumb = self._thumbnail_for_dir(folder_path, 160, 90)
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

        for video in videos:
            if video['size'] != "0 B":
                widget = VideoItemWidget()
                widget.title_label.setText(video["name"])
                widget.size_label.setText(f"Size: {video['size']}")
                widget.time_label.setText(f"Recorded: {video['time']}")
                
                # Set pin button state
                widget.pin_button.setChecked(video["pinned"])
                
                # Set thumbnail
                if not video["thumb"].isNull():
                    widget.thumbnail_label.setPixmap(video["thumb"])
                else:
                    widget.thumbnail_label.setText("No Preview")
                
                # Connect buttons
                widget.play_button.clicked.connect(
                    lambda checked=False, p=video["path"]: self._play_first_media_or_open_dir(p)
                )
                
                widget.delete_button.clicked.connect(
                    lambda checked=False, p=video["path"], n=video["name"]: self._delete_video(p, n)
                )
                
                widget.pin_button.toggled.connect(
                    lambda checked, n=video["name"]: self._toggle_pin(n, checked)
                )
                
                # Tambahkan ke list
                item = QListWidgetItem(self.list_widget)
                item.setSizeHint(widget.sizeHint())
                self.list_widget.addItem(item)
                self.list_widget.setItemWidget(item, widget)

    def show_sort_menu(self):
        menu = QMenu(self)
        
        newest_action = QAction("Newest First", self)
        newest_action.triggered.connect(lambda: self.set_sort_order("newest"))
        
        oldest_action = QAction("Oldest First", self)
        oldest_action.triggered.connect(lambda: self.set_sort_order("oldest"))
        
        largest_action = QAction("Largest First", self)
        largest_action.triggered.connect(lambda: self.set_sort_order("largest"))
        
        smallest_action = QAction("Smallest First", self)
        smallest_action.triggered.connect(lambda: self.set_sort_order("smallest"))
        
        menu.addAction(newest_action)
        menu.addAction(oldest_action)
        menu.addAction(largest_action)
        menu.addAction(smallest_action)
        
        menu.exec(self.sort_button.mapToGlobal(self.sort_button.rect().bottomLeft()))
    
    def set_sort_order(self, order):
        self.sort_order = order
        # Update button text based on sort order
        sort_texts = {
            "newest": "Newest First",
            "oldest": "Oldest First", 
            "largest": "Largest First",
            "smallest": "Smallest First"
        }
        self.sort_button.setText(f"Sort: {sort_texts[order]}")
        self.load_sessions()
        # Save configuration
        self.save_config()
    
    def _toggle_pin(self, name, pinned):
        if pinned:
            self.pinned_items.add(name)
        else:
            self.pinned_items.discard(name)
        # Save configuration
        self.save_config()
        # Tidak perlu reload seluruh sessions, cukup update tampilan
        self.load_sessions()
    
    def _delete_video(self, path, name):
        reply = QMessageBox.question(
            self, 
            "Confirm Delete", 
            f"Are you sure you want to delete '{name}'? This action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # Remove from pinned items if it was pinned
                if name in self.pinned_items:
                    self.pinned_items.remove(name)
                    # Save configuration after removing pinned item
                    self.save_config()
                
                # Delete the folder and all its contents
                shutil.rmtree(path)
                self.load_sessions()  # Refresh the list
                
                QMessageBox.information(
                    self, 
                    "Success", 
                    f"'{name}' has been successfully deleted."
                )
            except Exception as e:
                QMessageBox.critical(
                    self, 
                    "Error", 
                    f"Failed to delete '{name}': {str(e)}"
                )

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
            print(f"Playing video: {video_file}")
            # Pastikan player_dialog masih valid atau buat ulang
            if not hasattr(self, "player_dialog") or self.player_dialog is None:
                self.player_dialog = VideoPlayerDialog(self)
            elif self.player_dialog.isHidden():
                self.player_dialog = VideoPlayerDialog(self)

            self.player_dialog.play_video(video_file)
        else:
            print(f"No video file found in {folder_path}. Opening directory.")
            self._open_path(folder_path)
