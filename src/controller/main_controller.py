import os
from typing import Optional, Dict, Any
from PySide6.QtCore import QObject, Signal, Slot, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
from src.models.main_model import MainModel
from src.models.generate_maps_thread_model import GenerateMapsThreadModel


class MainController(QMainWindow):
    def __init__(self, ui_main_window, *args, **kwargs):
        QMainWindow.__init__(self, *args, **kwargs)
        self._first_load = False
        self.ui = ui_main_window
        self.model = None
        self.trigger_to_run()
        self.active_menu = None
        # left menu
        self._left_menu_buttons = [
            "btn_camera",
            "btn_modes",
            "btn_camera_orientation",
            "btn_recorded",
            "btn_cache",
            "btn_documentation",
            "btn_about",
        ]
        self._left_menu_map = {
            "btn_camera": self.ui.camera_view_menu,
            "btn_modes": self.ui.modes_view_menu,
            "btn_camera_orientation": self.ui.camera_orientation_menu,
            "btn_recorded": None,
            "btn_cache": None,
            "btn_documentation": None,
            "btn_about": None,
        }

        # (opsional) pastikan semua menu disembunyikan dulu
        for w in self._left_menu_map.values():
            if w is not None:
                w.hide()

        # right menu
        self._right_menu_buttons = [
            "btn_view",
            "btn_anypoint",
            "btn_panorama_config",
            "btn_transformation",
            "btn_original_config",
        ]
        self._right_menu_map = {
            "btn_view": self.ui.view_list_menu,
            "btn_anypoint": None,
            "btn_panorama_config": None,
            "btn_transformation": None,
            "btn_original_config": None,
        }

        # (opsional) pastikan semua menu disembunyikan dulu
        for w in self._right_menu_map.values():
            if w is not None:
                w.hide()

        self._connect_signals()

    def trigger_to_run(self):
        self.ui.setup_ui(self)

    def _connect_signals(self):
        """Hubungkan semua signal dari UI ke controller."""
        # Connect start camera signal
        self.ui.start_menu_view.start_camera_btn.clicked.connect(self.on_start_camera_clicked)
        self.ui.left_bar.btn_documentation.clicked.connect(self.on_documentation_clicked)

        for name in self._left_menu_buttons:
            btn = getattr(self.ui.left_bar, name)
            btn.clicked.connect(
                lambda checked=False, n=name: self.on_left_menu_clicked(n)
            )

        for name in self._right_menu_buttons:
            btn = getattr(self.ui.right_bar, name)
            btn.clicked.connect(
                lambda checked=False, n=name: self.on_right_menu_clicked(n)
            )


    def on_left_menu_clicked(self, btn_name: str):
        print("Button diklik:", btn_name)

        clicked_btn = getattr(self.ui.left_bar, btn_name)
        menu_widget = self._left_menu_map.get(btn_name)

        # Kalau tidak ada menu untuk tombol ini, langsung keluar saja
        if menu_widget is None:
            self._set_all_menu_buttons_checked(False)
            self.active_menu = None
            for w in self._left_menu_map.values():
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
            prev_menu_widget = self._left_menu_map.get(self.active_menu)
            if prev_menu_widget is not None:
                prev_menu_widget.hide()

            prev_btn = getattr(self.ui.left_bar, self.active_menu, None)
            if prev_btn is not None:
                prev_btn.setChecked(False)

        # 3) Tampilkan menu baru
        menu_widget.show()
        clicked_btn.setChecked(True)
        self.active_menu = btn_name

    def on_right_menu_clicked(self, btn_name: str):
        print("Button diklik:", btn_name)

        clicked_btn = getattr(self.ui.right_bar, btn_name)
        right_menu_widget = self._right_menu_map.get(btn_name)

        # Kalau tidak ada menu untuk tombol ini, langsung keluar saja
        if right_menu_widget is None:
            self._set_all_menu_buttons_checked(False)
            self.active_menu = None
            for w in self._right_menu_map.values():
                if w is not None:
                    w.hide()
            return

        # 1) Kalau tombol yg diklik adalah menu yang sedang aktif -> toggle off (hide)
        if self.active_menu == btn_name:
            # sembunyikan menunya
            right_menu_widget.hide()
            # uncheck tombolnya
            clicked_btn.setChecked(False)
            # tidak ada menu aktif lagi
            self.active_menu = None
            return

        # 2) Kalau berbeda dengan menu aktif sebelumnya
        #    - sembunyikan menu lama
        #    - uncheck tombol lama
        if self.active_menu is not None:
            prev_menu_widget = self._right_menu_map.get(self.active_menu)
            if prev_menu_widget is not None:
                prev_menu_widget.hide()

            prev_btn = getattr(self.ui.right_bar, self.active_menu, None)
            if prev_btn is not None:
                prev_btn.setChecked(False)

        # 3) Tampilkan menu baru
        right_menu_widget.show()
        clicked_btn.setChecked(True)
        self.active_menu = btn_name

    def _set_all_menu_buttons_checked(self, checked: bool):
        for name in self._left_menu_buttons:
            btn = getattr(self.ui.left_bar, name, None)
            if btn is not None:
                btn.setChecked(checked)
        
        for name in self._right_menu_buttons:
            btn = getattr(self.ui.right_bar, name, None)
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
        parameters = settings.get("parameter")
        print(f"source: {source}")
        if source == "camera":
            device_list = list(device)
            device = device_list[0]
        print(f"device: {device}")
        print(f"parameters: {parameters}")

        self.model = MainModel(source, parameters, device)
        self.ui.welcome_screen.hide()
        self.process_generate_maps_thread(False)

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

    @staticmethod
    def on_documentation_clicked():
        url = QUrl("https://perseverance-tech-tw.github.io/video-conference-app-release")
        QDesktopServices.openUrl(url)

    def process_generate_maps_thread(self, worker_run=True):
        self._first_load = False
        if worker_run:
            self.model.frame_processed.disconnect()
        self.model.validate_resolution_maps()
        self.ui.video_container.hide()
        self.ui.dialog_loading.progress_bar.setValue(0)
        # if self.model.choose_path_frame == "media":
        #     file_extension = os.path.splitext(self.model.device)[1].lower()
        #     if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
        #         self.hide_playback_layout()
        self.generate_maps_thread = GenerateMapsThreadModel(self.model)
        self.generate_maps_thread.progress.connect(self.ui.dialog_loading.update_progress)
        self.generate_maps_thread.finished.connect(self.on_generate_finished)
        self.ui.dialog_loading.show()
        self.generate_maps_thread.start()

    def on_generate_finished(self):
        # self.device_list_widget.set_worker(self.worker)
        self.model.frame_processed.connect(self.update_video_label)
        # self.model.fps_updated.connect(self.update_fps_label)
        # self.default_value_slider()
        # limit_value = self.model.limit_anypoint_show
        # self.ui.limit_dropdown.setCurrentText(str(limit_value))
        self.model.check_pause_8K_first()
        if not hasattr(self, 'model') or not self.model.isRunning():
            # self.model.error_signal.connect(self.handle_error)
            self.model.start()

        # ── bersihkan thread ────────────────────────
        if self.generate_maps_thread is not None:
            self.generate_maps_thread.deleteLater()  # minta Qt hapus
            self.generate_maps_thread = None  # putus referensi Python

    def update_video_label(self, pixmap):
        """Update the QLabel with the processed frame."""
        self.ui.video_container.setPixmap(pixmap)
        self.ui.dialog_loading.hide()
        if not hasattr(self, "_first_load") or not self._first_load:
            if self.model is not None:
                self.ui.start_panel.hide()
                self.ui.left_bar.show()
                self.ui.right_bar.show()
                self.ui.left_panel.show()
                self.ui.welcome_screen.hide()
                self.ui.video_container.show()
                # self.default_toggle_buttons_placement()
                # self.default_identify_camera()
                # self.ui.btn_start_camera.setText("STOP CAMERA")
                # self.ui.btn_start_camera.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
                # self.ui.btn_start_camera.setIcon(get_icon('stop'))
                # self.ui.config_button.show()
                # self.ui.btn_pause_camera.show()
                # self.ui.btn_pause_camera.setStyleSheet(StyleManager.SECONDARY_BUTTON_STYLE)
                # self.ui.btn_start_record.show()
                # self.ui.btn_presentation.show()
                # self.ui.btn_presentation.show()
                # self.ui.btn_original_mode.show()
                # self.ui.btn_discussion_mode.show()
                # self.ui.btn_global_mode.show()
                # self.ui.btn_patrol_mode.show()
                # if self.model.choose_path_frame == "media":
                #     file_extension = os.path.splitext(self.worker.device)[1].lower()
                #     if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                        # self.show_playback_layout()
                        # self.model.position_updated.connect(self.update_slider)
                        # self.ui.slider.setEnabled(True)
                # self.complete_mode_change(self.worker.view_mode)
                # self.hide_show_qslider(self.worker.view_mode)
                # if self.worker.device_list_visible:
                #     self.ui.device_list_pages.show()
                # else:
                #     self.ui.device_list_pages.hide()
                # if self.worker.anypoint_on_top:
                #     self.ui.swapable_button.setText("Swap Anypoint to Panorama")
                # else:
                #     self.ui.swapable_button.setText("Swap Panorama to Anypoint")
                self._first_load = True
