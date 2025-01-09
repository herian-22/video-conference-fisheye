from PySide6.QtWidgets import QMainWindow
from view.main_window_2 import Ui_MainWindow2
from controller.dialog_media_controller import MediaDialogController
from models.dialog_media_model import DialogMediaModel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow2()
        
        # Initialize Firebase Model and Controller
        print("Initializing DialogMediaModel...")
        self.dialog_media_model = DialogMediaModel()
        
        print("Initializing MediaDialogController...")
        self.media_dialog_controller = MediaDialogController(self.dialog_media_model)
        
        # Pass controller to UI
        print("Setting up UI...")
        self.ui.setupUi(self, self.media_dialog_controller)
        # self.init_connections()

    # def init_connections(self):
    #     self.ui.device_button.clicked.connect(self.show_device)
    #     self.ui.projection_button.clicked.connect(self.show_projection)
    #     self.ui.settings_button.clicked.connect(self.show_settings)

    # def show_device(self):
    #     self.ui.video_display.setText("Device Page")
    #     self.ui.image_label.setText("Displaying Devices")

    # def show_projection(self):
    #     self.ui.video_display.setText("Projection Page")
    #     self.ui.image_label.setText("Projection Settings")

    # def show_settings(self):
    #     self.ui.video_display.setText("Settings Page")
    #     self.ui.image_label.setText("Application Settings")
