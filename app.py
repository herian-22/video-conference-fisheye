from PySide6.QtWidgets import QMainWindow
from view.main_window_2 import Ui_MainWindow2


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow2()
        self.ui.setupUi(self)
        self.init_connections()

    def init_connections(self):
        self.ui.device_button.clicked.connect(self.show_device)
        self.ui.projection_button.clicked.connect(self.show_projection)
        self.ui.settings_button.clicked.connect(self.show_settings)

    def show_device(self):
        self.ui.video_display.setText("Device Page")
        self.ui.image_label.setText("Displaying Devices")

    def show_projection(self):
        self.ui.video_display.setText("Projection Page")
        self.ui.image_label.setText("Projection Settings")

    def show_settings(self):
        self.ui.video_display.setText("Settings Page")
        self.ui.image_label.setText("Application Settings")
