from PySide6.QtWidgets import QMainWindow
from view.main_window import Ui_MainWindow
from view.dialog_media import MediaSourceDialog
from view.dialog_config import ConfigDialog
from controller.config_controller import ConfigController
from controller.media_controller import MediaController

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        # Initialize controllers
        self.config_controller = ConfigController()
        self.media_controller = MediaController(self.ui.video_display, self.ui.image_label)

        # Initial Setup
        self.ui.video_display.hide()
        self.ui.image_label.setText("No media selected")

        # Connect Open Button
        self.ui.pushButton.clicked.connect(self.open_media_dialog)

    def open_media_dialog(self):
        dialog = MediaSourceDialog(self)

        # Connect Config buttons for Camera and Media
        dialog.config_button_camera.clicked.connect(self.open_config_dialog)
        dialog.config_button_media.clicked.connect(self.open_config_dialog)

        if dialog.exec():
            selected_file = dialog.get_selected_file_path()
            if selected_file:
                self.media_controller.display_media(selected_file)

    def open_config_dialog(self):
        config_dialog = ConfigDialog(self)
        config_dialog.save_button.clicked.connect(self.config_controller.save_config)
        config_dialog.clean_button.clicked.connect(self.config_controller.clean_config)
        config_dialog.delete_button.clicked.connect(self.config_controller.delete_config)
        config_dialog.exec()
