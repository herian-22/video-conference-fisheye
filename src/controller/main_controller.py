from typing import Optional, Dict, Any
from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
# from src.view.main_window import MainWindow


class MainController(QMainWindow):
    def __init__(self, ui_main_window, *args, **kwargs):
        QMainWindow.__init__(self, *args, **kwargs)
        self.ui = ui_main_window
        self.trigger_to_run()
        self._connect_signals()


    def trigger_to_run(self):
        self.ui.setup_ui(self)
    
    def _connect_signals(self):
        """Hubungkan semua signal dari UI ke controller."""
        # Connect start camera signal
        self.ui.start_menu.start_camera_btn.clicked.connect(self.on_start_camera_clicked)

    def on_start_camera_clicked(self):
        print("Start Camera button clicked")

        # Ambil langsung dari view
        settings = self.ui.start_menu.get_selected_values()

        media_source = settings.get("media_source")
        device = settings.get("device")
        camera_param = settings.get("camera_param")

        print("media_source:", media_source)
        print("device:", device)
        print("camera_param:", camera_param)

        self.ui.left_panel.hide()
        self.ui.left_bar.show()
        self.ui.right_bar.show()

