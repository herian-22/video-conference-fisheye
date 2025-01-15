from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QStackedWidget, QListWidget,
    QRadioButton, QCheckBox, QComboBox
)
from PySide6.QtCore import Qt, QMetaObject, QSize, QTimer
from config import get_icon
from view.dialog_media import MediaSourceDialog
from controller.virtual_camera_controller import VirtualCameraWorker
from view.loader import CircularLoader


class Ui_MainWindow2(QMainWindow):
    def setupUi(self, MainWindow, controller):
        self.controller = controller
        
        # Inisialisasi loader
        self.loader = CircularLoader(self)
        self.loader.hide()  # Sembunyikan loader awalnya
        
        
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
        # self.sidebar = QWidget()
        # # self.sidebar.setFixedWidth(200)
        # self.sidebar.setStyleSheet("background-color: #2E3B4E;")
        # sidebar_layout = QVBoxLayout(self.sidebar)

        # self.toggle_button = QPushButton("Hide Panel")
        # self.toggle_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        # self.toggle_button.clicked.connect(self.toggle_device_list)
        # sidebar_layout.addWidget(self.toggle_button)

        # self.device_button = QPushButton("Device")
        # self.device_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        # self.device_button.clicked.connect(lambda: self.switch_page(0))
        # sidebar_layout.addWidget(self.device_button)

        # self.projection_button = QPushButton("Projection")
        # self.projection_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        # self.projection_button.clicked.connect(lambda: self.switch_page(1))
        # sidebar_layout.addWidget(self.projection_button)

        # self.settings_button = QPushButton("Settings")
        # self.settings_button.setStyleSheet("color: white; background: none; font-size: 14px;")
        # self.settings_button.clicked.connect(lambda: self.switch_page(2))
        # sidebar_layout.addWidget(self.settings_button)

        # self.add_device_button = QPushButton()
        # self.add_device_button.setIcon(get_icon("open"))
        # self.add_device_button.setStyleSheet(
        #     "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;")
        # self.add_device_button.clicked.connect(self.show_add_device_dialog)
        # sidebar_layout.addWidget(self.add_device_button)
        #
        # sidebar_layout.addStretch()
        # self.sidebar.setLayout(sidebar_layout)
        # top_layout.addWidget(self.sidebar)

        # Device List Area
        # self.device_list_pages = QStackedWidget()
        # self.device_list_pages.setStyleSheet("background-color: #1F2A3C;")
        # top_layout.addWidget(self.device_list_pages)

        # # Page 1: Device List
        # self.page_device_list = QWidget()
        # device_list_layout = QVBoxLayout(self.page_device_list)
        # device_list_layout.setContentsMargins(10, 10, 10, 10)

        # device_label = QLabel("Device List")
        # device_label.setStyleSheet("color: white; font-size: 18px;")
        # device_list_layout.addWidget(device_label)

        # self.device_list = QListWidget()
        # self.device_list.setStyleSheet(
        #     "background-color: #2E3B4E; color: white; font-size: 14px; border: none;"
        # )
        # device_list_layout.addWidget(self.device_list)

        # self.add_device_button = QPushButton("Add Device")
        # self.add_device_button.setStyleSheet(
        #     "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        # )
        # self.add_device_button.setFixedWidth(150)
        # self.add_device_button.clicked.connect(self.show_add_device_dialog)
        # device_list_layout.addWidget(self.add_device_button, alignment=Qt.AlignCenter)
        # self.page_device_list.setLayout(device_list_layout)
        # self.device_list_pages.addWidget(self.page_device_list)

        # # Page 2: Projection
        # self.page_projection = QWidget()
        # projection_layout = QVBoxLayout(self.page_projection)
        # projection_layout.setContentsMargins(10, 10, 10, 10)

        # projection_label = QLabel("Projection Settings")
        # projection_label.setStyleSheet("color: white; font-size: 18px;")
        # projection_layout.addWidget(projection_label)

        # projection_text = QLabel("Projection configuration goes here.")
        # projection_text.setStyleSheet("color: white; font-size: 14px;")
        # projection_layout.addWidget(projection_text)

        # self.page_projection.setLayout(projection_layout)
        # self.device_list_pages.addWidget(self.page_projection)

        # # Page 3: Settings
        # self.page_settings = QWidget()
        # settings_layout = QVBoxLayout(self.page_settings)
        # settings_layout.setContentsMargins(10, 10, 10, 10)

        # resolution_label = QLabel("Resolution")
        # resolution_label.setStyleSheet("color: white; font-size: 16px;")
        # settings_layout.addWidget(resolution_label)

        # self.res_1080p = QRadioButton("1920x1080")
        # self.res_1080p.setStyleSheet("color: white;")
        # settings_layout.addWidget(self.res_1080p)

        # self.res_720p = QRadioButton("1280x720")
        # self.res_720p.setStyleSheet("color: white;")
        # settings_layout.addWidget(self.res_720p)

        # hdr_checkbox = QCheckBox("HDR")
        # hdr_checkbox.setStyleSheet("color: white;")
        # settings_layout.addWidget(hdr_checkbox)

        # hdr_info = QLabel("This feature is HDR")
        # hdr_info.setStyleSheet("color: gray; font-size: 12px;")
        # settings_layout.addWidget(hdr_info)

        # location_label = QLabel("Video Save Location")
        # location_label.setStyleSheet("color: white; font-size: 16px;")
        # settings_layout.addWidget(location_label)

        # location_buttons = QHBoxLayout()
        # change_button = QPushButton("Change")
        # change_button.setStyleSheet("background-color: #00BFA5; color: white; font-size: 14px;")
        # location_buttons.addWidget(change_button)

        # open_button = QPushButton("Open")
        # open_button.setStyleSheet("background-color: #00BFA5; color: white; font-size: 14px;")
        # location_buttons.addWidget(open_button)
        # settings_layout.addLayout(location_buttons)

        # about_label = QLabel("About")
        # about_label.setStyleSheet("color: white; font-size: 16px;")
        # settings_layout.addWidget(about_label)

        # logo = QLabel("Video Conference")
        # logo.setStyleSheet("color: white; font-size: 14px;")
        # settings_layout.addWidget(logo)

        # version_label = QLabel("Version 0.0.0.1")
        # version_label.setStyleSheet("color: gray; font-size: 12px;")
        # settings_layout.addWidget(version_label)

        # self.page_settings.setLayout(settings_layout)
        # self.device_list_pages.addWidget(self.page_settings)

        # Main Content Area
        self.main_area = QWidget()
        self.main_area.setStyleSheet("background-color: #1C1C1C;")
        main_area_layout = QVBoxLayout(self.main_area)

        self.video_label = QLabel("Waiting for video...")
        self.video_label.setStyleSheet("color: white; font-size: 18px;")
        self.video_label.setAlignment(Qt.AlignCenter)
        main_area_layout.addWidget(self.video_label)

        top_layout.addWidget(self.main_area)
        top_layout.setStretchFactor(self.main_area, 1)

        # Bottom Bar
        self.bottom_bar = QWidget()
        self.bottom_bar.setFixedHeight(50)
        self.bottom_bar.setStyleSheet("background-color: #2E3B4E;")
        bottom_bar_layout = QHBoxLayout(self.bottom_bar)
        bottom_bar_layout.setContentsMargins(10, 0, 10, 0)

        self.add_device_button = QPushButton()
        self.add_device_button.setIcon(get_icon("open"))
        self.add_device_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;")
        self.add_device_button.clicked.connect(self.show_add_device_dialog)
        bottom_bar_layout.addWidget(self.add_device_button)
        
        # Play Button
        play_button = QPushButton()
        play_button.setIcon(get_icon("start"))
        play_button.setStyleSheet("background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(play_button)

        # Original View Button
        original_button = QPushButton(" ORIGINAL MODE")
        original_button.setIcon(get_icon("original"))
        original_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(original_button)
        original_button.clicked.connect(lambda: self.set_view_mode(None))

        # Panorama View Button
        panorama_button = QPushButton(" DISCUSSION MODE")
        panorama_button.setIcon(get_icon("discussion2"))
        panorama_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(panorama_button)
        panorama_button.clicked.connect(lambda: self.set_view_mode("anypoint"))

        # Gallery View Button
        gallery_view_button = QPushButton(" GLOBAL MODE")
        gallery_view_button.setIcon(get_icon("global"))
        gallery_view_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(gallery_view_button)
        gallery_view_button.clicked.connect(lambda: self.set_view_mode("panorama"))

        speaker_view_button = QPushButton(" PATROL MODE")
        speaker_view_button.setIcon(get_icon("patrol"))
        speaker_view_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(speaker_view_button)
        speaker_view_button.clicked.connect(lambda: self.set_view_mode("patrol_mode"))

        presentation_view_button = QPushButton(" PRESENTATION")
        presentation_view_button.setIcon(get_icon("presentation"))  # Set ikon
        
        # presentation_view_button.setIconSize(QSize(32, 32))
        presentation_view_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(presentation_view_button)
        presentation_view_button.clicked.connect(lambda: self.set_view_mode("presentation"))
        
        # remove panorama button
        self.remove_panorama_button = QPushButton(" Show Panorama")
        self.remove_panorama_button.setIcon(get_icon("invisible"))
        self.remove_panorama_button.setStyleSheet(
            "background-color: green; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
        bottom_bar_layout.addWidget(self.remove_panorama_button)
        self.remove_panorama_button.clicked.connect(lambda: self.set_panorama_show())



        bottom_bar_layout.addStretch()

        # Label and Dropdown for "Limit Person"
        limit_layout = QHBoxLayout()

        limit_label = QLabel("Limit Person:")
        limit_label.setStyleSheet("color: white; font-size: 12px;")
        limit_layout.addWidget(limit_label)

        self.limit_dropdown = QComboBox()
        self.limit_dropdown.setStyleSheet(
            """
            QComboBox {
                color: white;
                font-size: 12px;
                padding: 5px;
                border-radius: 5px;
                border: 1px;
                border-color: white;
            }
            QComboBox QAbstractItemView {
                color: white;
            }
            """
        )
        self.limit_dropdown.addItems([str(i) for i in range(2, 13)])  # Add values 2-8
        self.limit_dropdown.setFixedWidth(50)
        limit_layout.addWidget(self.limit_dropdown)
        self.limit_dropdown.currentTextChanged.connect(lambda: self.set_limit_anypoint_view())
        bottom_bar_layout.addLayout(limit_layout)

        # record_button = QPushButton("Record")
        # record_button.setStyleSheet(
        #     "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 10px;"
        # )
        # bottom_bar_layout.addWidget(record_button)

        # bottom_bar_layout.addStretch()

        # ai_tracking_button = QPushButton("AI Tracking")
        # ai_tracking_button.setStyleSheet("color: white; background: none;")
        # bottom_bar_layout.addWidget(ai_tracking_button)

        # lock_and_zoom_button = QPushButton("Lock and Zoom")
        # lock_and_zoom_button.setStyleSheet("color: white; background: none;")
        # bottom_bar_layout.addWidget(lock_and_zoom_button)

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
        # Stop the worker thread if it is running
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait()  # Ensure the thread is fully stopped before proceeding
        print("Opening MediaSourceDialog...")  # Debug log
        dialog = MediaSourceDialog(self.controller, self)
        if dialog.exec():  # If dialog is accepted
            values = dialog.get_values()
            print(values)
            selected_values = dialog.get_selected_values()
            self.controller.set_selected_values(
                selected_values["camera_parameter"],
                selected_values["device_index"]
            )

            # Menggunakan nilai untuk mengonfigurasi pyvirtualcam
            camera_parameter = selected_values["camera_parameter"]  # Contoh konversi parameter
            device = selected_values["device_index"]

            # Memulai pyvirtualcam dengan nilai yang dipilih
            try:
                self.start_virtual_camera(camera_parameter, device)
            except Exception as e:
                print(f"Error starting virtual camera: {e}")
        else:
            print("Dialog cancelled")

    def start_virtual_camera(self, camera_parameter, device):
        """Start the virtual camera worker."""
        self.worker = VirtualCameraWorker(camera_parameter, device, None)
        self.worker.frame_processed.connect(self.update_video_label)
        self.worker.error_signal.connect(self.handle_error)
        self.worker.start()

    def update_video_label(self, pixmap):
        """Update the QLabel with the processed frame."""
        self.video_label.setPixmap(pixmap)

    def handle_error(self, error_message):
        """Handle errors emitted from the worker."""
        print(f"Error: {error_message}")

    def closeEvent(self, event):
        """Ensure the worker thread stops when the application closes."""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.stop()
        event.accept()

    def set_view_mode(self, view_mode):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            print("Worker is not running. Start the worker before changing the view mode.")
            return self.show_add_device_dialog()

        valid_modes = ["anypoint", "panorama", "presentation", "patrol_mode", None]
        if view_mode not in valid_modes:
            print(f"Invalid view mode: {view_mode}. Valid modes are {valid_modes}.")
            return

        # Tampilkan loader
        # self.loader.show()
        # self.loader.move(self.geometry().center() - self.loader.rect().center())  # Tempatkan di tengah
        self.complete_mode_change(view_mode)
        # Simulasikan proses panjang
        # QTimer.singleShot(2000, lambda: self.complete_mode_change(view_mode))  # Simulasi proses 2 detik

    def complete_mode_change(self, view_mode):
        """Complete the mode change process and hide the loader."""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.set_view_mode(view_mode)

    # Sembunyikan loader setelah proses selesai
        self.loader.hide()

    def set_panorama_show(self):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            print("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_panorama_show_value()
        # Perbarui teks tombol sesuai status panorama
        if check:
            self.remove_panorama_button.setText("Remove Panorama")
            self.remove_panorama_button.setIcon(get_icon("invisible"))

            self.remove_panorama_button.setStyleSheet(
                "background-color: red; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
            self.worker.change_panorama_show(False)
        else:
            self.remove_panorama_button.setText("Show Panorama")
            self.remove_panorama_button.setIcon(get_icon("visible"))
            self.remove_panorama_button.setStyleSheet(
                "background-color: green; color: white; font-size: 12px; padding: 10px; border-radius: 10px;")
            self.worker.change_panorama_show(True)
        

    def set_limit_anypoint_view(self):
        self.worker.change_limit_anypoint_show(int(self.limit_dropdown.currentText()))
        print(f"Limit changed to: {self.limit_dropdown.currentText()}")