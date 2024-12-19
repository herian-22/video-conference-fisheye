from PySide6.QtGui import QPixmap
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtCore import QUrl, Qt

class MediaController:
    def __init__(self, video_widget, image_label):
        self.media_player = QMediaPlayer()
        self.video_widget = video_widget
        self.image_label = image_label
        self.media_player.setVideoOutput(self.video_widget)

    def display_media(self, file_path):
        """Display the selected media (image or video)."""
        if file_path.endswith(('.png', '.jpg', '.jpeg')):
            pixmap = QPixmap(file_path)
            self.image_label.setPixmap(pixmap.scaled(self.video_widget.size(), Qt.KeepAspectRatio))
            self.image_label.show()
            self.video_widget.hide()
        elif file_path.endswith(('.mp4', '.avi', '.mkv')):
            self.media_player.setSource(QUrl.fromLocalFile(file_path))
            self.media_player.play()
            self.video_widget.show()
            self.image_label.hide()
