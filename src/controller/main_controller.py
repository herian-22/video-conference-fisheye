from typing import Optional, Dict, Any
from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
# from src.view.main_window import MainWindow


class MainController(QMainWindow):
    def __init__(self, ui_main_window, *args, **kwargs):
        QMainWindow.__init__(self, *args, **kwargs)
        self.ui = ui_main_window
        self.trigger_to_run()
        self.active_menu = None
        self._menu_buttons = [
            "btn_camera",
            "btn_modes",
            "btn_camera_orientation",
            "btn_recorded",
            "btn_cache",
            "btn_documentation",
            "btn_about",
        ]
        self._menu_map = {
            "btn_camera": None,
            "btn_modes": None,
            "btn_camera_orientation": self.ui.camera_orientation_menu,
            "btn_recorded": None,
            "btn_cache": None,
            "btn_documentation": None,
            "btn_about": None,
        }

        # (opsional) pastikan semua menu disembunyikan dulu
        for w in self._menu_map.values():
            if w is not None:
                w.hide()

        self._connect_signals()

    def trigger_to_run(self):
        self.ui.setup_ui(self)

    def _connect_signals(self):
        """Hubungkan semua signal dari UI ke controller."""
        # Connect start camera signal
        self.ui.start_menu_view.start_camera_btn.clicked.connect(self.on_start_camera_clicked)

        for name in self._menu_buttons:
            btn = getattr(self.ui.left_bar, name)
            btn.clicked.connect(
                lambda checked=False, n=name: self.on_menu_clicked(n)
            )


    def on_menu_clicked(self, btn_name: str):
        print("Button diklik:", btn_name)

        clicked_btn = getattr(self.ui.left_bar, btn_name)
        menu_widget = self._menu_map.get(btn_name)

        # Kalau tidak ada menu untuk tombol ini, langsung keluar saja
        if menu_widget is None:
            self._set_all_menu_buttons_checked(False)
            self.active_menu = None
            for w in self._menu_map.values():
                if w is not None:
                    w.hide()
            return

        # 1) Kalau tombol yg diklik adalah menu yang sedang aktif -> toggle off (hide)
        if self.active_menu == btn_name:
            # sembunyikan menunya
            menu_widget.hide()
            # uncheck tombolnya
            clicked_btn.setChecked(False)
            # tidak ada menu aktif lagi
            self.active_menu = None
            return

        # 2) Kalau berbeda dengan menu aktif sebelumnya
        #    - sembunyikan menu lama
        #    - uncheck tombol lama
        if self.active_menu is not None:
            prev_menu_widget = self._menu_map.get(self.active_menu)
            if prev_menu_widget is not None:
                prev_menu_widget.hide()

            prev_btn = getattr(self.ui.left_bar, self.active_menu, None)
            if prev_btn is not None:
                prev_btn.setChecked(False)

        # 3) Tampilkan menu baru
        menu_widget.show()
        clicked_btn.setChecked(True)
        self.active_menu = btn_name

    def _set_all_menu_buttons_checked(self, checked: bool):
        for name in self._menu_buttons:
            btn = getattr(self.ui.left_bar, name, None)
            if btn is not None:
                btn.setChecked(checked)
    def get_selected_values(self):
        selected_source = self.ui.start_menu_view.media_source_combo.currentData()
        if selected_source == "camera":
            return {
                "parameter": self.ui.start_menu_view.camera_param_combo.currentText(),
                "source": "camera",
                "device": {
                    self.ui.start_menu_view.device_combo.currentData(),
                    self.ui.start_menu_view.device_combo.currentText()
                }
            }
        elif selected_source == "media":
            return {
                "parameter": self.ui.start_menu_view.camera_param_combo.currentText(),
                "source": "media",
                "device": self.ui.start_menu_view.media_path_input.text(),
            }
        elif selected_source == "camUrl":
            return {
                "parameter": self.ui.start_menu_view.camera_param_combo.currentText(),
                "source": "camUrl",
                "device": self.ui.start_menu_view.camera_url_input.text(),
            }
        return None

    def on_start_camera_clicked(self):
        print("Start Camera button clicked")

        # Ambil langsung dari view
        settings = self.get_selected_values()

        source = settings.get("source")
        device = settings.get("device")
        parameter = settings.get("parameter")

        print("source:", source)
        print("device:", device)
        print("parameter:", parameter)

        self.ui.start_panel.hide()
        self.ui.left_bar.show()
        self.ui.right_bar.show()
        self.ui.left_panel.show()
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
        
        

