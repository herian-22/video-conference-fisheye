from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QStackedWidget, QListWidget,
    QRadioButton, QCheckBox
)
from PySide6.QtCore import Qt
from config import get_icon
from view.dialog_media import MediaSourceDialog


class Ui_MainWindow2(QMainWindow):
    def setupUi(self, MainWindow, controller):
        self.controller = controller
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1440, 768)
        MainWindow.setWindowIcon(get_icon("logo"))
        MainWindow.setWindowTitle("Fisheye Video Conference System")

        # Central Widget
        central_widget = QWidget()
        MainWindow.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Top Layout
        top_layout = QHBoxLayout()
        main_layout.addLayout(top_layout)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(200)
        self.sidebar.setStyleSheet("background-color: #2E3B4E;")
        sidebar_layout = QVBoxLayout(self.sidebar)

        self.toggle_button = QPushButton("Hide Panel")
        self.toggle_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        self.toggle_button.clicked.connect(self.toggle_device_list)
        sidebar_layout.addWidget(self.toggle_button)

        self.device_button = QPushButton("Device")
        self.device_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        self.device_button.clicked.connect(lambda: self.switch_page(0))
        sidebar_layout.addWidget(self.device_button)

        self.projection_button = QPushButton("Projection")
        self.projection_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        self.projection_button.clicked.connect(lambda: self.switch_page(1))
        sidebar_layout.addWidget(self.projection_button)

        self.settings_button = QPushButton("Settings")
        self.settings_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        self.settings_button.clicked.connect(lambda: self.switch_page(2))
        sidebar_layout.addWidget(self.settings_button)

        sidebar_layout.addStretch()
        self.sidebar.setLayout(sidebar_layout)
        top_layout.addWidget(self.sidebar)

        # Device List Area
        self.device_list_pages = QStackedWidget()
        self.device_list_pages.setStyleSheet("background-color: #1F2A3C;")
        top_layout.addWidget(self.device_list_pages)

        # Page 1: Device List
        self.page_device_list = QWidget()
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

        self.add_device_button = QPushButton("Add Device")
        self.add_device_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        )
        self.add_device_button.setFixedWidth(150)
        self.add_device_button.clicked.connect(self.show_add_device_dialog)
        device_list_layout.addWidget(self.add_device_button, alignment=Qt.AlignCenter)
        self.page_device_list.setLayout(device_list_layout)
        self.device_list_pages.addWidget(self.page_device_list)

        # Page 2: Projection
        self.page_projection = QWidget()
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
        settings_layout = QVBoxLayout(self.page_settings)
        settings_layout.setContentsMargins(10, 10, 10, 10)

        resolution_label = QLabel("Resolution")
        resolution_label.setStyleSheet("color: white; font-size: 16px;")
        settings_layout.addWidget(resolution_label)

        self.res_1080p = QRadioButton("1920x1080")
        self.res_1080p.setStyleSheet("color: white;")
        settings_layout.addWidget(self.res_1080p)

        self.res_720p = QRadioButton("1280x720")
        self.res_720p.setStyleSheet("color: white;")
        settings_layout.addWidget(self.res_720p)

        hdr_checkbox = QCheckBox("HDR")
        hdr_checkbox.setStyleSheet("color: white;")
        settings_layout.addWidget(hdr_checkbox)

        hdr_info = QLabel("This feature is HDR")
        hdr_info.setStyleSheet("color: gray; font-size: 12px;")
        settings_layout.addWidget(hdr_info)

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

        # Main Content Area
        self.main_area = QWidget()
        self.main_area.setStyleSheet("background-color: #1C1C1C;")
        main_area_layout = QVBoxLayout(self.main_area)

        main_label = QLabel("Main Content Area")
        main_label.setStyleSheet("color: white; font-size: 24px;")
        main_label.setAlignment(Qt.AlignCenter)
        main_area_layout.addWidget(main_label)

        # self.add_device_button = QPushButton("Add Device")
        # self.add_device_button.setStyleSheet(
        #     "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        # )
        # self.add_device_button.setFixedWidth(150)
        # self.add_device_button.clicked.connect(self.show_add_device_dialog)
        # main_area_layout.addWidget(self.add_device_button, alignment=Qt.AlignCenter)


        top_layout.addWidget(self.main_area)
        top_layout.setStretchFactor(self.main_area, 1)

        # Bottom Bar
        self.bottom_bar = QWidget()
        self.bottom_bar.setFixedHeight(50)
        self.bottom_bar.setStyleSheet("background-color: #2E3B4E;")
        bottom_bar_layout = QHBoxLayout(self.bottom_bar)
        bottom_bar_layout.setContentsMargins(220, 0, 10, 0)

        remove_panorama_button = QPushButton("Remove Panorama")
        remove_panorama_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(remove_panorama_button)

        gallery_view_button = QPushButton("Gallery View")
        gallery_view_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(gallery_view_button)

        speaker_view_button = QPushButton("Speaker View")
        speaker_view_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(speaker_view_button)

        bottom_bar_layout.addStretch()

        record_button = QPushButton("Record")
        record_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        )
        bottom_bar_layout.addWidget(record_button)

        bottom_bar_layout.addStretch()

        ai_tracking_button = QPushButton("AI Tracking")
        ai_tracking_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(ai_tracking_button)

        lock_and_zoom_button = QPushButton("Lock and Zoom")
        lock_and_zoom_button.setStyleSheet("color: white; background: none;")
        bottom_bar_layout.addWidget(lock_and_zoom_button)

        main_layout.addWidget(self.bottom_bar)

    def switch_page(self, index):
        self.device_list_pages.setCurrentIndex(index)

    def toggle_device_list(self):
        if self.device_list_pages.isVisible():
            self.device_list_pages.hide()
            self.toggle_button.setText("Show Panel")
        else:
            self.device_list_pages.show()
            self.toggle_button.setText("Hide Panel")
            
    def show_add_device_dialog(self):
        print("Opening MediaSourceDialog...")  # Debug log
        dialog = MediaSourceDialog(self.controller, self)
        if dialog.exec():  # If dialog is accepted
            values = dialog.get_values()
            selected_values = dialog.get_selected_values()
            self.controller.set_selected_values(
                selected_values["camera_parameter"],
                selected_values["device_index"]
            )
            if values:
                self.device_list.addItem(f"Camera Token: {values['camera_token']}")
        else:
            print("Dialog cancelled")




