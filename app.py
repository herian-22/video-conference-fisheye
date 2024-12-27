from PySide6.QtWidgets import QMainWindow
from view.main_window import Ui_MainWindow
from view.dialog_media import MediaSourceDialog
from view.dialog_config import ConfigDialog
from controller.config_controller import ConfigController
from controller.media_controller import MediaController
from controller.main_controller import MainController


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.controller = MainController(self)

        # Initialize controllers
        self.config_controller = ConfigController()
        self.media_controller = MediaController(self.ui.video_display, self.ui.image_label)

        # Initial Setup
        self.ui.video_display.hide()
        self.ui.image_label.setText("No media selected")

        # Connect Open Button
        self.ui.pushButton.clicked.connect(self.open_camera_dialog)
        
        # Other Buttons
        self.ui.pushButton_2.clicked.connect(self.controller.mirror_action)
        self.ui.pushButton_3.clicked.connect(self.controller.start_action)

    def open_camera_dialog(self):
        try:
            dialog = MediaSourceDialog(self)
            if dialog.exec():
                token = dialog.get_token()
                if token:
                    self.ui.image_label.setText(f"Camera Token: {token}")
                else:
                    self.ui.image_label.setText("No token provided")
            else:
                self.ui.image_label.setText("Dialog canceled")
        except Exception as e:
            print(f"Error: {e}")
            self.ui.image_label.setText("Error opening camera dialog")

    def open_config_dialog(self):
        try:
            config_dialog = ConfigDialog(self)
            config_dialog.save_button.clicked.connect(self.config_controller.save_config)
            config_dialog.clean_button.clicked.connect(self.config_controller.clean_config)
            config_dialog.delete_button.clicked.connect(self.config_controller.delete_config)
            config_dialog.exec()
        except Exception as e:
            print(f"Error: {e}")
