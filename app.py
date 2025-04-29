import json
import os
import shutil

from PySide6.QtWidgets import QMainWindow
from view.main_window_2 import Ui_MainWindow2
from controller.dialog_media_controller import MediaDialogController
from models.dialog_media_model import DialogMediaModel
from models.cache_model import CacheModel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow2()
        self.cache_model = CacheModel()
        # Initialize Model and Controller
        # print("Initializing DialogMediaModel...")
        self.dialog_media_model = DialogMediaModel()
        
        # print("Initializing MediaDialogController...")
        self.media_dialog_controller = MediaDialogController(self.dialog_media_model)

        # Load konfigurasi views_config
        self.cache_model.load_views_config()

        # Pass controller to UI
        # print("Setting up UI...")
        self.ui.setupUi(self, self.media_dialog_controller)
