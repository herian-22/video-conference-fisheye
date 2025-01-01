from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QStackedWidget, QListWidget, QRadioButton, QCheckBox, QLineEdit
)
from PySide6.QtCore import Qt
import sys


class KandaoMeetingUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video conference")
        self.setGeometry(100, 100, 1440, 768)

        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top Layout (Sidebar + Device List + Main Area)
        top_layout = QHBoxLayout()
        main_layout.addLayout(top_layout)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(200)
        self.sidebar.setStyleSheet("background-color: #2E3B4E; z-index: 10;")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 10, 10, 50)  # Tambahkan margin bawah
        sidebar_layout.setSpacing(10)

        # Sidebar Buttons
        self.device_button = QPushButton("Device")
        self.device_button.setStyleSheet("color: white; font-size: 16px; background: none;")
        self.device_button.clicked.connect(lambda: self.switch_page(0))
        sidebar_layout.addWidget(self.device_button)

        self.projection_button = QPushButton("Projection")
        self.projection_button.setStyleSheet("color: white; font-size: 16px; background: none;")
        self.projection_button.clicked.connect(lambda: self.switch_page(1))
        sidebar_layout.addWidget(self.projection_button)

        self.settings_button = QPushButton("Settings")
        self.settings_button.setStyleSheet("color: white; font-size: 16px; background: none;")
        self.settings_button.clicked.connect(lambda: self.switch_page(2))
        sidebar_layout.addWidget(self.settings_button)

        sidebar_layout.addStretch()  # Tambahkan stretch untuk mendorong tombol ke atas
        self.sidebar.setLayout(sidebar_layout)
        top_layout.addWidget(self.sidebar)

        # Device List Area with Pages
        self.device_list_pages = QStackedWidget()
        self.device_list_pages.setFixedWidth(300)
        top_layout.addWidget(self.device_list_pages)

        # Page 1: Device List
        self.page_device_list = QWidget()
        self.page_device_list.setStyleSheet("background-color: #1F2A3C;")
        device_list_layout = QVBoxLayout(self.page_device_list)
        device_list_layout.setContentsMargins(10, 10, 10, 10)

        device_label = QLabel("Device List")
        device_label.setStyleSheet("color: white; font-size: 18px;")
        device_list_layout.addWidget(device_label)

        self.device_list = QListWidget()
        self.device_list.setStyleSheet(
            "background-color: #2E3B4E; color: white; font-size: 14px; border: none;"
        )
        device_list_layout.addWidget(self.device_list)

        add_device_button = QPushButton("Add Devices")
        add_device_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        )
        device_list_layout.addWidget(add_device_button, alignment=Qt.AlignCenter)
        self.page_device_list.setLayout(device_list_layout)
        self.device_list_pages.addWidget(self.page_device_list)

        # Page 2: Projection (Placeholder)
        self.page_projection = QWidget()
        self.page_projection.setStyleSheet("background-color: #123456;")
        projection_layout = QVBoxLayout(self.page_projection)
        projection_layout.setContentsMargins(10, 10, 10, 10)

        projection_label = QLabel("Projection Settings")
        projection_label.setStyleSheet("color: white; font-size: 18px;")
        projection_layout.addWidget(projection_label)

        projection_text = QLabel("Projection configuration goes here.")
        projection_text.setStyleSheet("color: white; font-size: 14px;")
        projection_layout.addWidget(projection_text)

        self.page_projection.setLayout(projection_layout)
        self.device_list_pages.addWidget(self.page_projection)

        # Page 3: Settings
        self.page_settings = QWidget()
        self.page_settings.setStyleSheet("background-color: #2E3B4E;")
        settings_layout = QVBoxLayout(self.page_settings)
        settings_layout.setContentsMargins(10, 10, 10, 10)

        # Resolution Section
        resolution_label = QLabel("Resolution")
        resolution_label.setStyleSheet("color: white; font-size: 16px;")
        settings_layout.addWidget(resolution_label)

        self.res_1080p = QRadioButton("1920x1080")
        self.res_1080p.setStyleSheet("color: white;")
        settings_layout.addWidget(self.res_1080p)

        self.res_720p = QRadioButton("1280x720")
        self.res_720p.setStyleSheet("color: white;")
        settings_layout.addWidget(self.res_720p)

        # HDR Section
        hdr_checkbox = QCheckBox("HDR")
        hdr_checkbox.setStyleSheet("color: white;")
        settings_layout.addWidget(hdr_checkbox)

        hdr_info = QLabel("This feature is hdr")
        hdr_info.setStyleSheet("color: gray; font-size: 12px;")
        settings_layout.addWidget(hdr_info)

        # Video Save Location Section
        location_label = QLabel("Video Save Location")
        location_label.setStyleSheet("color: white; font-size: 16px;")
        settings_layout.addWidget(location_label)

        location_buttons = QHBoxLayout()
        change_button = QPushButton("Change")
        change_button.setStyleSheet("background-color: #00BFA5; color: white; font-size: 14px;")
        location_buttons.addWidget(change_button)

        open_button = QPushButton("Open")
        open_button.setStyleSheet("background-color: #00BFA5; color: white; font-size: 14px;")
        location_buttons.addWidget(open_button)
        settings_layout.addLayout(location_buttons)

        # About Section
        about_label = QLabel("About")
        about_label.setStyleSheet("color: white; font-size: 16px;")
        settings_layout.addWidget(about_label)

        logo = QLabel("Video Conference")
        logo.setStyleSheet("color: white; font-size: 14px;")
        settings_layout.addWidget(logo)

        version_label = QLabel("Version 0.0.0.1")
        version_label.setStyleSheet("color: gray; font-size: 12px;")
        settings_layout.addWidget(version_label)

        self.page_settings.setLayout(settings_layout)
        self.device_list_pages.addWidget(self.page_settings)

        # Main Content Area (Static)
        self.main_area = QWidget()
        self.main_area.setStyleSheet("background-color: #1C1C1C;")
        main_area_layout = QVBoxLayout(self.main_area)

        main_label = QLabel("Main Content Area")
        main_label.setStyleSheet("color: white; font-size: 24px;")
        main_label.setAlignment(Qt.AlignCenter)
        main_area_layout.addWidget(main_label)

        # Add Device Button in Main Area
        add_device_button = QPushButton("Add Device")
        add_device_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        )
        add_device_button.setFixedWidth(150)
        main_area_layout.addWidget(add_device_button, alignment=Qt.AlignCenter)

        top_layout.addWidget(self.main_area)
        top_layout.setStretchFactor(self.main_area, 1)

        # Bottom Bar (Footer)
        self.bottom_bar = QWidget()
        self.bottom_bar.setFixedHeight(50)
        self.bottom_bar.setStyleSheet("background-color: #2E3B4E;")
        bottom_bar_layout = QHBoxLayout(self.bottom_bar)
        bottom_bar_layout.setContentsMargins(220, 0, 10, 0)  # Offset to avoid overlap with sidebar

        # Add Buttons to Bottom Bar
        self.remove_panorama_button = QPushButton("Remove Panorama")
        self.remove_panorama_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(self.remove_panorama_button)

        self.gallery_view_button = QPushButton("Gallery View")
        self.gallery_view_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(self.gallery_view_button)

        self.speaker_view_button = QPushButton("Speaker View")
        self.speaker_view_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(self.speaker_view_button)

        bottom_bar_layout.addStretch()

        # Center Record Button
        self.record_button = QPushButton("Record")
        self.record_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        )
        bottom_bar_layout.addWidget(self.record_button)

        bottom_bar_layout.addStretch()

        self.ai_tracking_button = QPushButton("AI Tracking")
        self.ai_tracking_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(self.ai_tracking_button)

        self.lock_and_zoom_button = QPushButton("Lock and Zoom")
        self.lock_and_zoom_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(self.lock_and_zoom_button)

        main_layout.addWidget(self.bottom_bar)

    def switch_page(self, index):
        """Switch pages in the device list area."""
        self.device_list_pages.setCurrentIndex(index)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = KandaoMeetingUI()
    window.show()
    sys.exit(app.exec())
