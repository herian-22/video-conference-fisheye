from PySide6.QtCore import QUrl, Qt
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import QStyle, QVBoxLayout, QWidget, QHBoxLayout, QLabel, QSlider, QPushButton, QDialog
import os


class VideoPlayerDialog(QDialog):
    """Dialog untuk memutar video dengan loop dan kontrol."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Video Player")
        self.setMinimumSize(800, 600)
        self.setWindowFlags(self.windowFlags() | Qt.WindowCloseButtonHint |
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowStaysOnTopHint )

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
        self.play_pause_button.setFixedSize(40, 30)  # Ukuran tombol

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 0)  # Default range 0

        self.duration_label = QLabel("00:00 / 00:00")
        self.duration_label.setStyleSheet("""
            QLabel {
                color: #BBBBBB; 
                font-size: 12px;
                padding-left: 5px; 
            }
        """)
        self.duration_label.setMinimumWidth(90)  # Beri ruang
        self.duration_label.setAlignment(Qt.AlignCenter)

        # --- (BARU) Buat Layout untuk Kontrol ---
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(5, 5, 5, 5)  # Sedikit padding
        controls_layout.addWidget(self.play_pause_button)
        controls_layout.addWidget(self.slider)
        controls_layout.addWidget(self.duration_label)

        controls_widget = QWidget()
        controls_widget.setLayout(controls_layout)
        # Beri sedikit warna latar belakang agar kontras
        controls_widget.setStyleSheet("background-color: #1A1A1A;")

        # --- (MODIFIKASI) Layout Utama ---
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)  # Hapus margin
        main_layout.setSpacing(0)  # Hapus spasi antar widget

        main_layout.addWidget(self.video_widget, 1)  # Video (stretch factor 1)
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
        # Hanya perbarui slider jika tidak sedang di-drag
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
        self.media_player.setSource(QUrl())
        event.accept()
