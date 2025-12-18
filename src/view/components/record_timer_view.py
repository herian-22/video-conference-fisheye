from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt, QTimer, QDateTime


class RecordTimerOverlay(QLabel):
    """Overlay timer untuk menampilkan durasi recording yang berjalan"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("recordTimerOverlay")
        self.hide()  # Awalnya tersembunyi
        
        # Setup timer untuk menghitung durasi
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)
        self.start_time = None
        self.elapsed_seconds = 0
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup tampilan overlay timer"""
        # Atur properti widget
        self.setFixedSize(140, 40)  # Diperbesar sedikit untuk menampung waktu yang lebih panjang
        self.setAlignment(Qt.AlignCenter)
        
        # Set style untuk timer
        self.setStyleSheet("""
            QLabel#recordTimerOverlay {
                background-color: rgba(232, 65, 24, 0.85);
                border-radius: 8px;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border: 2px solid rgba(255, 255, 255, 0.3);
                padding: 4px;
            }
        """)
        
        # Atur z-index tinggi agar selalu di atas
        self.raise_()
        
    def start_timer(self):
        """Mulai timer recording"""
        self.start_time = QDateTime.currentDateTime()
        self.elapsed_seconds = 0
        self.setText("● REC 00:00")
        self.show()
        
        # Mulai timer untuk update setiap 1 detik
        self.timer.start(1000)  # Update setiap 1000ms (1 detik)
        
    def stop_timer(self):
        """Hentikan timer recording"""
        self.timer.stop()
        self.hide()
        self.start_time = None
        self.elapsed_seconds = 0
        
    def update_timer(self):
        """Update teks timer setiap detik"""
        if self.start_time:
            self.elapsed_seconds += 1
            
            # Format durasi: HH:MM:SS atau MM:SS
            hours = self.elapsed_seconds // 3600
            minutes = (self.elapsed_seconds % 3600) // 60
            seconds = self.elapsed_seconds % 60
            
            if hours > 0:
                time_text = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            else:
                time_text = f"{minutes:02d}:{seconds:02d}"
                
            # Update teks dengan indikator recording
            self.setText(f"● REC {time_text}")
            
    def reset_timer(self):
        """Reset timer ke 00:00"""
        self.elapsed_seconds = 0
        self.setText("● REC 00:00")
        
    def get_duration(self):
        """Dapatkan durasi recording dalam detik"""
        return self.elapsed_seconds
        
    def get_formatted_duration(self):
        """Dapatkan durasi dalam format string"""
        hours = self.elapsed_seconds // 3600
        minutes = (self.elapsed_seconds % 3600) // 60
        seconds = self.elapsed_seconds % 60
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"