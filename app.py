import json
import os
import shutil

from PySide6.QtWidgets import QMainWindow
from view.main_window_2 import Ui_MainWindow2
from models.cache_model import CacheModel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow2()
        self.cache_model = CacheModel()

        # Load konfigurasi views_config
        self.cache_model.load_views_config()

        # Pass controller to UI
        # print("Setting up UI...")
        self.ui.setupUi(self)
