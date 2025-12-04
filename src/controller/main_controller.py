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
        self.ui.start_menu_view.start_camera_btn.clicked.connect(self.on_start_camera_clicked)

    def on_start_camera_clicked(self):
        print("Start Camera button clicked")

        # Ambil langsung dari view
        settings = self.ui.start_menu_view.get_selected_values()

        source = settings.get("source")
        device = settings.get("device")
        parameter = settings.get("parameter")

        print("source:", source)
        print("device:", device)
        print("parameter:", parameter)

        self.ui.left_panel.hide()
        self.ui.left_bar.show()
        self.ui.right_bar.show()
        pass

    def on_modes_clicked(self):
        print("Start Modes button clicked")
        self.ui.right_panel.show()
        self.ui.left_bar.show()
        self.ui.right_bar.show()
        pass
        
    def on_view_clicked(self):
        print("Start view button clicked")
        self.ui.right_panel.show()
        self.ui.left_bar.show()
        self.ui.right_bar.show()

        self.ui.right_layout.setContentsMargins(100, 100, 100, 100)
        
        

