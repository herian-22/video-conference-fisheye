from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QComboBox, QGroupBox, QGridLayout
)
from PySide6.QtCore import QSize, Signal
from src.models.config import get_icon
from src.view.components.history_item_layout_view import HistoryItemLayoutView 


class StartMenuView(QWidget):
    """Widget untuk start menu dengan form camera settings."""
    
    # Signal untuk dikirim ke controller
    start_camera_clicked = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.main_layout = QVBoxLayout(self)
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup user interface."""
        # Camera settings section
        camera_layout = QVBoxLayout()
        camera_layout.setSpacing(5)
        
        # Camera label
        camera_label = QLabel("Camera")
        camera_label.setStyleSheet("""
            color: white;
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 0px;
            padding-bottom: 0px;
        """)
        
        # Media source group box
        media_source = QGroupBox()
        media_source.setStyleSheet("""
            QGroupBox {
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: 1px solid white;
                border-radius: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 3px;
            }
        """)
        
        media_source_layout = QGridLayout(media_source)
        media_source_layout.setHorizontalSpacing(15)
        media_source_layout.setVerticalSpacing(10)
        media_source_layout.setColumnStretch(0, 1)
        media_source_layout.setColumnStretch(1, 2)

        # Labels
        media_source_label = QLabel("Media Source:")
        device_label = QLabel("Device:")
        camera_param_label = QLabel("Camera Parameter:")

        # Media source combo box
        self.media_source_combo = QComboBox()
        self.media_source_combo.setStyleSheet("""
            QComboBox {
                background-color: #6E6E6E;
                color: white;
                font-size: 14px;
                padding: 4px;
                border: none;
                border-radius: 6px;
            }
            QComboBox:hover {
                background-color: #7F7F7F;
            }
        """)
        self.media_source_combo.addItems(["Camera", "Video File", "RTSP Stream"])
        
        # Device selection
        device_layout = QHBoxLayout()
        self.device_combo = QComboBox()
        self.device_combo.addItems(["Device 1", "Device 2", "Device 3"])
        
        device_refresh_btn = QPushButton()
        device_refresh_btn.setIcon(get_icon("refresh"))
        device_refresh_btn.setIconSize(QSize(18, 18))
        device_refresh_btn.setFixedSize(50, 28)
        device_refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #0069A8;
                color: white;
                font-size: 14px;
                padding: 6px;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #5A9BD5;
            }
        """)
        device_layout.addWidget(self.device_combo)
        device_layout.addWidget(device_refresh_btn)
        
        # Camera parameter combo box
        self.camera_param_combo = QComboBox()
        self.camera_param_combo.addItems(["Default", "High Quality", "Low Latency"])

        # Add widgets to grid layout
        media_source_layout.addWidget(media_source_label, 0, 0)
        media_source_layout.addWidget(self.media_source_combo, 0, 1)
        media_source_layout.addWidget(device_label, 1, 0)
        media_source_layout.addLayout(device_layout, 1, 1)
        media_source_layout.addWidget(camera_param_label, 2, 0)
        media_source_layout.addWidget(self.camera_param_combo, 2, 1)

        # Set minimum width for input column
        media_source_layout.setColumnMinimumWidth(1, 200)

        # Start camera button
        self.start_camera_btn = QPushButton("Start Camera")
        self.start_camera_btn.setStyleSheet("""
            QPushButton {
                background-color: #0069A8;
                color: white;
                font-size: 16px;
                padding: 8px;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #5A9BD5;
            }
        """)
        # Connect button click to handler
        self.start_camera_btn.clicked.connect(self._on_start_camera_clicked)

        # Add to camera layout
        camera_layout.addWidget(camera_label)
        camera_layout.addWidget(media_source)
        camera_layout.addWidget(self.start_camera_btn)

        # History section
        history_layout = QVBoxLayout()
        history_layout.setSpacing(5)

        history_label = QLabel("History")
        history_label.setStyleSheet("""
            color: white;
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 0px;
            padding-bottom: 0px;
        """)

        history_box = QGroupBox()
        history_box.setStyleSheet("""
            QGroupBox {
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: 1px solid white;
                border-radius: 5px;
            }
        """)

        history_box_layout = QVBoxLayout(history_box)
        history_box_layout.setContentsMargins(8, 8, 8, 8)
        history_box_layout.setSpacing(6)

        # Example history items
        items = [
            ("Conference Room 1", "Camera: LRCP_ABCD_1"),
            ("Conference Room 2", "Camera: LRCP_ABCD_2"),
            ("Conference Room 3", "Camera: LRCP_ABCD_3"),
            ("Conference Room 4", "Camera: LRCP_ABCD_4"),
        ]

        for title, subtitle in items:
            history_item = HistoryItemLayoutView(title, subtitle)
            history_item.clicked.connect(lambda t=title: print(f"Clicked history: {t}"))
            history_box_layout.addWidget(history_item)

        # Add stretch at the bottom
        history_box_layout.addStretch()

        history_layout.addWidget(history_label)
        history_layout.addWidget(history_box)

        # Add sections to main layout
        self.main_layout.addLayout(camera_layout)
        self.main_layout.addSpacing(20)
        self.main_layout.addLayout(history_layout)
        self.main_layout.addStretch()
    
    def _on_start_camera_clicked(self):
        """Handler untuk tombol Start Camera."""
        # Collect settings from form
        settings = self.get_selected_values()
        
        # Emit signal dengan settings
        self.start_camera_clicked.emit(settings)
    
    def get_selected_values(self):
        """Ambil nilai yang dipilih dari form."""
        return {
            'media_source': self.media_source_combo.currentText(),
            'device': self.device_combo.currentText(),
            'camera_param': self.camera_param_combo.currentText()
        }