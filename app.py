import json
import os
import shutil

from PySide6.QtWidgets import QMainWindow
from view.main_window_2 import Ui_MainWindow2
from controller.dialog_media_controller import MediaDialogController
from models.dialog_media_model import DialogMediaModel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow2()
        
        # Initialize Model and Controller
        # print("Initializing DialogMediaModel...")
        self.dialog_media_model = DialogMediaModel()
        
        # print("Initializing MediaDialogController...")
        self.media_dialog_controller = MediaDialogController(self.dialog_media_model)

        # Load konfigurasi views_config
        self.load_views_config()

        # Pass controller to UI
        # print("Setting up UI...")
        self.ui.setupUi(self, self.media_dialog_controller)

    def load_views_config(self):
        """Muat ulang konfigurasi views_config dari cache/views_config.json atau models/views_config.json jika cache tidak ditemukan."""

        cache_path = "cache/views_config.json"
        model_path = "models/views_config.json"

        # Jika file cache tidak ditemukan, salin dari model
        if not os.path.exists(cache_path):
            print("⚠️ File cache tidak ditemukan, menyalin dari model...")

            # Pastikan folder cache ada
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)

            # Salin file dari model ke cache
            try:
                shutil.copy(model_path, cache_path)
                print("✅ File cache berhasil disalin dari model.")
            except FileNotFoundError:
                print("❌ File model tidak ditemukan! Tidak bisa membuat cache.")
                return None
            except Exception as e:
                print(f"❌ Terjadi kesalahan saat menyalin file: {e}")
                return None
