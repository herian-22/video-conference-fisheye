from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSlider, QPushButton, QWidget
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class PlaybackControl(QWidget):
    """Playback control component for video/media playback"""
    
    def __init__(self, parent=None):
        super().__init__(parent)

        """Initialize the UI components"""
        self.playback_layout = QHBoxLayout(self)
        self.playback_layout.setContentsMargins(30, 5, 30, 5)
        self.playback_layout.setSpacing(5)
        
        # Create playback control buttons
        self.reverse_button = self.create_button("reverse","Reverse Video", "reverse_button")
        self.pause_button = self.create_button("pause_png", "Pause Video", "pause_button")
        self.pause_button.setCheckable(True)
        self.reset_video_button = self.create_button("refresh", "Reset Video", "reset_video_button")
        self.forward_button = self.create_button("forward", "Forward Video", "forward_button")
        self.fullscreen_button = self.create_button("fullscreen", "Toggle Fullscreen", "fullscreen_button")
        
        # Create progress slider
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setEnabled(False)
        self.slider.setObjectName("playback_slider")
        
        # Create time label
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setObjectName("time_label")
        self.time_label.setAlignment(Qt.AlignCenter)
        
        # Add widgets to layout
        self.playback_layout.addWidget(self.reverse_button)
        self.playback_layout.addWidget(self.pause_button)
        self.playback_layout.addWidget(self.reset_video_button)
        self.playback_layout.addWidget(self.forward_button)
        self.playback_layout.addWidget(self.fullscreen_button)
        self.playback_layout.addWidget(self.slider)
        self.playback_layout.addWidget(self.time_label)

        # Connect signals
        self.pause_button.toggled.connect(self.update_pause_icon)

        
    def create_button(self, icon_name, tooltip, object_name):
        """Create a standardized playback button"""
        button = QPushButton()
        button.setIcon(get_icon(icon_name))
        button.setIconSize(QSize(24, 24))
        button.setStyleSheet(StyleManager.PLAYBACK_BUTTON_STYLE)
        button.setToolTip(tooltip)
        button.setObjectName(object_name)
        return button

    def update_pause_icon(self, paused):
        """Update icon and tooltip based on pause state."""
        if paused:
            self.pause_button.setIcon(get_icon("start"))
            self.pause_button.setToolTip("Play Video")
        else:
            self.pause_button.setIcon(get_icon("pause_png"))
            self.pause_button.setToolTip("Pause Video")