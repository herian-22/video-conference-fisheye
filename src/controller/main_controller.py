import datetime
import os
import platform
import shutil
from typing import Optional, Dict, Any
from PySide6.QtCore import QObject, Signal, Slot, QUrl, Signal, QEventLoop, QTimer
from PySide6.QtGui import QDesktopServices, Qt, QPixmap
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QFileDialog
from src.models.main_model import MainModel
from src.models.generate_maps_thread_model import GenerateMapsThreadModel
from src.models.cache_model import CacheModel

from src.view.components.confirmation_dialog_view import ConfirmationDialog
from src.view.components.root_password_view import RootPasswordView

import logging

logger = logging.getLogger(__name__)


class MainController(QMainWindow):
    def __init__(self, ui_main_window, *args, **kwargs):
        QMainWindow.__init__(self, *args, **kwargs)
        self.aspect_ratio = 0.95
        self._is_stopping = None
        self._first_load = False
        self.ui = ui_main_window
        self.model = MainModel()
        self.trigger_to_run()
        self.active_menu_left = None
        self.active_menu_right = None
        self.setMinimumSize(1000, 760)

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
            "btn_recorded": self.ui.record_view_menu,
            "btn_cache": self.ui.cache_view_menu,
            "btn_documentation": None,
            "btn_about": self.ui.about_view_menu,
        }

        self._left_panel_widths = {
            "btn_camera": 235,
            "btn_modes": 235,
            "btn_camera_orientation": 235,
            "btn_recorded": 350,  # Ganti 320 dengan 500 untuk recorded videos
            "btn_cache": 235,
            "btn_about": 350,
        }

        # Sembunyikan semua menu dan left panel di awal
        self.ui.left_panel.hide()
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
            "btn_anypoint": self.ui.anypoint_view_menu,
            "btn_panorama_config": self.ui.panorama_setting_menu,
            "btn_transformation": self.ui.transform_seting_menu,
            "btn_original_config": self.ui.original_view_menu,
        }

        # Sembunyikan semua menu kanan
        for w in self._right_menu_map.values():
            if w is not None:
                w.hide()

        self._connect_signals()

    def trigger_to_run(self):
        self.ui.setup_ui(self)
        self.cache_model = CacheModel()
        self.cache_model.load_views_config()

    def _connect_signals(self):
        """Hubungkan semua signal dari UI ke controller."""
        # Connect start camera signal
        self.ui.start_menu_view.start_camera_btn.clicked.connect(
            self.on_start_camera_clicked)
        self.ui.camera_view_menu.btn_stop.clicked.connect(
            self.on_stop_camera_clicked)
        self.ui.left_bar.btn_documentation.clicked.connect(
            self.on_documentation_clicked)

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

        self.ui.modes_view_menu_controller.mode_changed.connect(self.model.set_mode)
        self.ui.modes_view_menu_controller.panorama_show_changed.connect(self.model.set_panorama_show)
        self.ui.modes_view_menu_controller.switch_panorama_changed.connect(self.model.set_switch_panorama)
        self.ui.modes_view_menu_controller.show_label_changed.connect(self.model.set_view_label_show)
        self.ui.modes_view_menu_controller.reset_all_label_trigger.connect(self.model.reset_view_label)
        self.ui.modes_view_menu_controller.vertical_threshold_change.connect(self.model.set_vertical_threshold)
        self.ui.modes_view_menu_controller.horizontal_threshold_change.connect(self.model.set_horizontal_threshold)

        self.ui.record_view_menu_controller.status_recording_changed.connect(self.model.set_record_status)
        self.ui.record_view_menu_controller.status_recording_changed.connect(self.set_record_timer)

        self.ui.camera_orientation_menu_controller.orientation_changed.connect(self.on_change_camera_orientation)

        self.ui.cache_view_menu_controller.reset_cache_trigger.connect(self.reset_cache_menu)
        self.ui.cache_view_menu_controller.export_cache_trigger.connect(self.export_cache_menu)
        self.ui.cache_view_menu_controller.import_cache_trigger.connect(self.import_cache_menu)

        self.ui.view_list_menu_controller.limit_selected.connect(self.model.set_limit_view)
        self.ui.view_list_menu_controller.pause_trigger.connect(self.on_change_status_pause_view_limit)
        self.ui.view_list_menu_controller.move_trigger.connect(self.on_move_view_list)
        self.ui.view_list_menu_controller.config_view_trigger.connect(self.open_anypoint_config)

        self.ui.original_image_controller.rotate_original_image_changed.connect(self.on_change_value_rotation)

    def _on_menu_clicked(self, btn_name: str, side: str):
        # Pilih button dan menu berdasarkan sisi (left atau right)
        bar = getattr(self.ui, f'{side}_bar')
        menu_map = getattr(self, f'_{side}_menu_map')
        active_menu = getattr(self, f'active_menu_{side}')

        clicked_btn = getattr(bar, btn_name)
        menu_widget = menu_map.get(btn_name)

        # Kalau tidak ada menu untuk tombol ini, langsung keluar saja
        if menu_widget is None:
            self._set_all_menu_buttons_checked(False)
            setattr(self, f'active_menu_{side}', None)

            # Untuk left menu, sembunyikan left panel
            if side == 'left':
                self.ui.left_panel.hide()

            for w in menu_map.values():
                if w is not None:
                    w.hide()
            self.aspect_ratio = 0.95
            return

        # 1) Kalau tombol yg diklik adalah menu yang sedang aktif -> toggle off (hide)
        if active_menu == btn_name:
            menu_widget.hide()
            clicked_btn.setChecked(False)
            setattr(self, f'active_menu_{side}', None)

            # Untuk left menu, sembunyikan left panel saat menu ditutup
            if side == 'left':
                self.adjust_left_panel_width(0)
                self.ui.left_panel.hide()
            self.aspect_ratio = 0.95
            return

        # 2) Kalau berbeda dengan menu aktif sebelumnya
        #    - sembunyikan menu lama
        #    - uncheck tombol lama
        if active_menu is not None:
            prev_menu_widget = menu_map.get(active_menu)
            if prev_menu_widget is not None:
                prev_menu_widget.hide()

            prev_btn = getattr(bar, active_menu, None)
            if prev_btn is not None:
                prev_btn.setChecked(False)

        # ==== 3A) Tampilkan menu baru di sisi yg diklik ====
        menu_widget.show()
        clicked_btn.setChecked(True)
        setattr(self, f'active_menu_{side}', btn_name)

        # ==== ATUR LEBAR DAN VISIBILITY UNTUK LEFT MENU ====
        if side == 'left':
            width = self._left_panel_widths.get(btn_name, 235)
            self.adjust_left_panel_width(width)
            self.ui.left_panel.show()

        # ==== 3B) Tutup menu di sisi lain ====
        other_side = 'right' if side == 'left' else 'left'
        other_menu_map = getattr(self, f'_{other_side}_menu_map')
        other_active_menu = getattr(self, f'active_menu_{other_side}')
        other_bar = getattr(self.ui, f'{other_side}_bar')

        if other_active_menu is not None:
            # sembunyikan widget menu di sisi lain
            other_menu_widget = other_menu_map.get(other_active_menu)
            if other_menu_widget is not None:
                other_menu_widget.hide()

            # uncheck tombol di sisi lain
            other_btn = getattr(other_bar, other_active_menu, None)
            if other_btn is not None:
                other_btn.setChecked(False)

            # reset active_menu sisi lain
            setattr(self, f'active_menu_{other_side}', None)

        if other_side == 'left' and other_active_menu is not None:  # Jika sisi lain adalah kiri, dan ada menu aktif sebelumnya
            self.adjust_left_panel_width(0)
            self.ui.left_panel.hide()

        if side == 'right':
            self.adjust_left_panel_width(0)
            self.ui.left_panel.hide()

        if self.ui.content_layout:
            self.ui.content_layout.update()

        self.default_menu_when_open(btn_name)
        self.aspect_ratio = 0.75
        self.update()

    def adjust_left_panel_width(self, width):
        """Method untuk mengatur lebar left panel secara dinamis"""
        # --- PERBAIKAN: Gunakan min/max width untuk memastikan lebar 0 dihormati ---
        self.ui.left_panel.setMinimumWidth(width)
        self.ui.left_panel.setMaximumWidth(width)
        self.ui.left_panel.setFixedWidth(width)

        # Atur lebar semua menu yang ada
        for menu_widget in [
            self.ui.camera_orientation_menu,
            self.ui.camera_view_menu,
            self.ui.modes_view_menu,
            self.ui.record_view_menu,
            self.ui.cache_view_menu,
            self.ui.about_view_menu
        ]:
            if hasattr(menu_widget, 'setFixedWidth'):
                menu_widget.setFixedWidth(width)

    def on_left_menu_clicked(self, btn_name: str):
        self._on_menu_clicked(btn_name, 'left')

    def on_right_menu_clicked(self, btn_name: str):
        self._on_menu_clicked(btn_name, 'right')

    def _set_all_menu_buttons_checked(self, checked: bool):
        print("end frame")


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

    def check_root(self):
        """Memeriksa apakah aplikasi dijalankan dengan akses root"""
        if os.geteuid() != 0:
            # Membuka dialog untuk memasukkan password root
            self.ui.start_menu_controller.model.load_camera_parameters_cache_from_json()
            password_linux = self.ui.start_menu_controller.model.password_linux
            dialog = RootPasswordView(self)
            if password_linux is not None:
                cek_password = dialog.validate_password(password_linux)
                if cek_password:
                    dialog.setup_v4l2loopback(password_linux)
                else:
                    dialog.exec()
            else:
                dialog.exec()

            if dialog.password_validated:
                return True
            else:
                ConfirmationDialog.error(self, """<div align='center'>
            <p><b>Root access is required to continue.</b></p>
            <p><span style='color:#00ffff;'>Please enter the correct root password.</span></p>
            </div>""", "Root Access Required")
                return False
        else:
            logger.info("Scripts running under root.")
            return True

    def check_last_source(self):
        if platform.system() == 'Linux':
            check = self.check_root()
            if not check:
                return None

        latest_source = self.ui.start_menu_controller.model.latest_source
        if latest_source is not None:
            response = ConfirmationDialog().ask_yes_no(self, f"Do you want to use the last used resource from "
                                                             f"{latest_source}?", "Use Last Resource?")
            if response:
                ok, massage, device, parameters = self.ui.start_menu_controller.model.check_latest_source_available(
                    latest_source)
                if ok:
                    self.hide_ui_progress_generate_maps()
                    self.model.start_virtual_camera(latest_source, parameters, device)
                    if self.model.virtual_camera_model:
                        self.model.virtual_camera_model.record_time_updated.connect(self.update_record_timer)
                    self.process_generate_maps_thread(False)
                else:
                    ConfirmationDialog().warning(self, massage, "Resource Unavailable")
            else:
                self.ui.start_menu_controller.populate_camera_devices(refresh=True, first_time=True)
        else:
            self.ui.start_menu_controller.populate_camera_devices(refresh=True, first_time=True)

    def on_start_camera_clicked(self):
        if platform.system() == 'Linux':
            check = self.check_root()
            if not check:
                return None
        settings = self.get_selected_values()
        source = settings.get("source")
        device = settings.get("device")
        parameters = settings.get("parameter")
        if source == "camera":
            device_list = list(device)
            device = device_list[0]
        ok, massage = self.ui.start_menu_controller.model.check_source_available(source, device, parameters)
        if ok:
            self.hide_ui_progress_generate_maps()
            self.cache_model.update_cache(latest_source=source)
            self.model.start_virtual_camera(source, parameters, device)
            if self.model.virtual_camera_model:
                self.model.virtual_camera_model.record_time_updated.connect(self.update_record_timer)
            self.process_generate_maps_thread(False)
        else:
            ConfirmationDialog().warning(self, massage, "Error starting camera")

    def on_change_camera_orientation(self, orientation):
        if self.active_menu_left == 'btn_camera_orientation':
            self.ui.camera_orientation_menu.hide()
            self.ui.left_bar.btn_camera_orientation.setChecked(False)
            self.active_menu_left = None
            self.adjust_left_panel_width(0)
            self.ui.left_panel.hide()
            self.aspect_ratio = 0.95
        self.model.set_orientation_camera(orientation)
        self.hide_ui_progress_generate_maps()
        self.process_generate_maps_thread(False)

    def on_stop_camera_clicked(self):
        if getattr(self, '_is_stopping', False):
            return

        self._is_stopping = True
        try:
            if self.model.virtual_camera_model is None:
                return

            confirm = ConfirmationDialog.ask_yes_no(self, "Are you sure you want to stop the camera?")

            if not confirm:
                return

            if self.model.virtual_camera_model and self.model.virtual_camera_model.isRunning():
                # Hentikan perekaman jika aktif
                if getattr(self.model, 'record_status', None) is not None:
                    event_loop = QEventLoop()
                    self.model.virtual_camera_model.recording_stopped.connect(
                        event_loop.quit)  # Tunggu sinyal 'recording_stopped'
                    self.model.virtual_camera_model.stop_recording()
                    # Tunggu sampai proses stop selesai
                    event_loop.exec()  # Mulai event loop dan tunggu sinyal

                # Hentikan worker dengan signal (lebih aman untuk thread)
                self.model.virtual_camera_model.stop()

                # Tunggu worker selesai
                self.model.virtual_camera_model.wait()

                # Reset UI setelah worker benar-benar berhenti
                # Bersihkan referensi worker
                self.model.virtual_camera_model.deleteLater()
                self.model.virtual_camera_model = None

                # Bersihkan UI terkait
                # self._first_load = False

            self.hide_ui_panels()
        except Exception as e:
            # Opsional: log error
            print(f"Error during camera stop: {e}")
        finally:
            self._is_stopping = False

    def default_menu_when_open(self, btn_name):
        if btn_name == 'btn_modes':
            self.on_modes_clicked()
        if btn_name == 'btn_camera_orientation':
            self.on_orientation_menu_clicked()
        if btn_name == 'btn_view':
            self.on_view_limit_clicked()
        if btn_name == 'btn_recorded':
            self.on_record_menu_clicked()
        if btn_name == 'btn_original_config':
            self.on_rotate_original_menu_clicked()

    def on_change_status_pause_view_limit(self, index_view):
        self.model.set_pause_view(index_view)
        self.on_view_limit_clicked()

    def on_move_view_list(self, view_number, direction):
        self.model.set_move_card(view_number, direction)
        self.on_view_limit_clicked()

    def on_view_limit_clicked(self):
        initial_limit = f"View Limit {self.model.virtual_camera_model.limit_anypoint_show}"
        view_config = self.model.virtual_camera_model.views_config
        self.ui.view_list_menu_controller.set_initial_limit(initial_limit, view_config)

    def on_modes_clicked(self):
        self.ui.modes_view_menu_controller.set_mode_from_value(self.model.virtual_camera_model.view_mode)
        self.ui.modes_view_menu_controller.set_panorama_show(self.model.virtual_camera_model.set_panorama_show)
        self.ui.modes_view_menu_controller.set_show_view_label(self.model.virtual_camera_model.set_identify_show)
        self.ui.modes_view_menu_controller.set_default_value_vertical_threshold(self.model.virtual_camera_model.slider_vertical)
        self.ui.modes_view_menu_controller.set_default_value_horizontal_threshold(self.model.virtual_camera_model.slider_horizontal)

    def on_orientation_menu_clicked(self):
        self.ui.camera_orientation_menu_controller.set_orientation_from_value(
            self.model.virtual_camera_model.placement_camera)

    def on_record_menu_clicked(self):
        self.ui.record_view_menu_controller.set_status_recording(self.model.virtual_camera_model.record_status)

    def on_rotate_original_menu_clicked(self):
        self.ui.original_image_controller.set_value_rotation(self.model.virtual_camera_model.rotation_angle_original_frame)
        self.ui.original_image_controller.set_original_image(
            self.model.virtual_camera_model.frame_fisheye
        )

    def on_change_value_rotation(self, value):
        self.model.set_rotation_original_image(value)
        self.ui.original_image_controller.set_original_image(
            self.model.virtual_camera_model.frame_fisheye
        )

    def on_view_clicked(self):
        self.ui.right_panel.show()
        self.ui.left_bar.show()
        self.ui.right_bar.show()
        self.ui.right_layout.setContentsMargins(100, 100, 100, 100)

    def open_anypoint_config(self):
        self._on_menu_clicked("btn_anypoint", "right")

    @staticmethod
    def on_documentation_clicked():
        url = QUrl(
            "https://perseverance-tech-tw.github.io/video-conference-app-release")
        QDesktopServices.openUrl(url)

    def process_generate_maps_thread(self, worker_run=True):
        self._first_load = False
        if worker_run:
            self.model.virtual_camera_model.frame_processed.disconnect()
        self.model.virtual_camera_model.validate_resolution_maps()
        self.ui.video_container.hide()
        self.ui.dialog_loading.progress_bar.setValue(0)
        self.generate_maps_thread = GenerateMapsThreadModel(self.model.virtual_camera_model)
        self.generate_maps_thread.progress.connect(self.ui.dialog_loading.update_progress)
        self.generate_maps_thread.finished.connect(self.on_generate_finished)
        self.ui.dialog_loading.show()
        self.generate_maps_thread.start()

    def on_generate_finished(self):
        self.model.virtual_camera_model.frame_processed.connect(self.update_video_label)
        self.model.virtual_camera_model.check_pause_8K_first()
        if not hasattr(self, 'model') or not self.model.virtual_camera_model.isRunning():
            self.model.virtual_camera_model.error_signal.connect(self.handle_error)
            self.model.virtual_camera_model.start()

        if self.generate_maps_thread is not None:
            self.generate_maps_thread.deleteLater()
            self.generate_maps_thread = None

    def handle_error(self, error_message):
        """Handle errors emitted from the worker (e.g., camera unplug)."""
        print(error_message)
        logger.error(f"Error from worker: {error_message}")

        worker = self.model.virtual_camera_model

        # Stop worker safely if still running
        if worker is not None:
            try:
                if worker.isRunning():
                    worker.stop()
                    worker.wait()
            except Exception as e:
                logger.error(f"Error while stopping worker in handle_error: {e}")
            finally:
                try:
                    worker.deleteLater()
                except Exception:
                    pass
                self.model.virtual_camera_model = None

        self._first_load = True
        self.hide_ui_panels()

    def update_video_label(self, pixmap):
        """Update the QLabel with the processed frame."""# Ambil ukuran center panel
        pixmap = self.resize_pixmap(pixmap)
        # Set pixmap ke video container
        self.ui.video_container.setPixmap(pixmap)
        self.ui.dialog_loading.hide()
        if not hasattr(self, "_first_load") or not self._first_load:
            if self.model.virtual_camera_model is not None:
                self.show_ui_panels()
                self._first_load = True

    def show_ui_panels(self):
        self.ui.start_panel.hide()
        self.ui.left_bar.show()
        self.ui.right_bar.show()
        self.ui.welcome_screen.hide()
        self.ui.video_container.show()
        self.ui.video_playback_container.show()
        self.ui.video_container.show()

    def hide_ui_panels(self):
        self.ui.start_panel.show()
        self.ui.left_bar.hide()
        self.ui.right_bar.hide()
        self.ui.left_panel.hide()
        self.ui.welcome_screen.show()
        self.ui.video_container.hide()
        self.ui.record_timer_overlay.hide()
        self.ui.video_playback_container.hide()
        self.ui.video_container.hide()

    def hide_ui_progress_generate_maps(self):
        self.ui.start_panel.hide()
        self.ui.left_bar.hide()
        self.ui.right_bar.hide()
        self.ui.left_panel.hide()
        self.ui.welcome_screen.hide()
        self.ui.video_container.hide()

    def reset_cache_menu(self, confirm):
        if confirm:
            self.model.reset_cache()
            self.process_generate_maps_thread()

    def export_cache_menu(self):
        # Get the path to the config file
        cache_path = self.model.virtual_camera_model.cache_file
        cache_choosen_path = self.model.virtual_camera_model.choose_path_frame

        # === Ambil folder Downloads OS ===
        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")

        # Timestamp filename
        current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        destination_filename = f"view_config_{cache_choosen_path}_{current_time}.json"

        # Full default path = ~/Downloads/nama_file.json
        default_full_path = os.path.join(downloads_folder, destination_filename)
        # === File dialog dengan default folder Downloads ===
        destination_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Configuration",
            default_full_path,
            "JSON Files (*.json);;All Files (*)"
        )

        if destination_path:
            try:
                shutil.copy(cache_path, destination_path)
                ConfirmationDialog.success(self, "Configuration exported successfully!", "Export Success")
                return True
            except Exception as e:
                ConfirmationDialog.warning(self, f"Failed to export configuration: {str(e)}", "Export Error")
                return False
        else:
            return False

    def import_cache_menu(self):
        cache_path = self.model.virtual_camera_model.cache_file
        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        import_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Configuration",
            downloads_folder,
            "JSON Files (*.json);;All Files (*)"
        )

        if import_path:
            if not self.model.virtual_camera_model.cache_model.check_cache_validity(cache_path=import_path,
                                                                                    file_import=True):
                return ConfirmationDialog.warning(self, f"Failed to import configuration: invalid or outdated version.",
                                                  "Error")
            try:
                # Check if the old config exists and delete it
                if os.path.exists(cache_path):
                    os.remove(cache_path)

                # Rename the selected file to views_config.json in the cache directory
                shutil.copy(import_path, cache_path)

                self.model.virtual_camera_model.reload_views_config()

                self.process_generate_maps_thread()

                # Inform the user of success
                ConfirmationDialog.success(self, "Configuration imported successfully!","Success" )
            except Exception as e:
                # In case of an error
                ConfirmationDialog.warning(self, f"Failed to import configuration: {str(e)}", "Error")

    def resize_pixmap(self, pixmap):
        center_width = self.ui.center_panel.width()
        center_height = self.ui.center_panel.height()

        # Ambil ukuran asli dari pixmap (gambar yang akan ditampilkan)
        original_width = pixmap.width()
        original_height = pixmap.height()

        # Hitung aspek rasio gambar asli
        aspect_ratio = original_width / original_height
        aspect_ratio = aspect_ratio * self.aspect_ratio
        # Tentukan lebar baru untuk pixmap, sesuai dengan lebar center panel
        new_width = center_width

        # Hitung tinggi baru berdasarkan aspek rasio
        new_height = int(new_width / aspect_ratio)

        # Jika tinggi baru melebihi tinggi center panel, atur tinggi sesuai dengan center panel
        if new_height > center_height:
            new_height = center_height
            new_width = int(new_height * aspect_ratio)

        image = pixmap.toImage()

        # Resize QImage menggunakan interpolasi bicubic untuk hasil terbaik
        resized_image = image.scaled(new_width, new_height, Qt.AspectRatioMode.KeepAspectRatio,
                                     Qt.TransformationMode.SmoothTransformation)

        # Convert kembali ke QPixmap
        pixmap = QPixmap.fromImage(resized_image)
        return pixmap

    def update_record_timer(self, time_str):
        """Slot untuk memperbarui waktu di overlay timer"""
        if hasattr(self.ui, 'record_timer_overlay'):
            self.ui.record_timer_overlay.setText(f"● REC {time_str}")

    def set_record_timer(self, value):
        if hasattr(self.ui, 'record_timer_overlay'):
            if value == "stop":
                self.ui.record_timer_overlay.hide()
            elif value == "record":
                self.ui.record_timer_overlay.show()
                self.ui.record_timer_overlay.move(20, 20)

    def closeEvent(self, event):
        """Menangani penutupan aplikasi dengan konfirmasi wajib."""

        if getattr(self, "_closing_in_progress", False):
            event.accept()
            return

        # Periksa apakah ada media
        has_media = (
                hasattr(self.model, 'virtual_camera_model') and
                self.model.virtual_camera_model is not None and
                getattr(self.model.virtual_camera_model, 'choose_path_frame', None) is not None and
                self.model.virtual_camera_model.choose_path_frame != ""
        )
        # Tampilkan dialog konfirmasi
        action = ConfirmationDialog.ask_exit_action(parent=self, has_media=has_media)

        if action == "cancel":
            logger.info("Close operation cancelled by user")
            event.ignore()
            return

        elif action == "export":
            logger.info("User selected Export option")
            try:
                success = self.export_cache_menu()  # pastikan ini mengembalikan bool
                if not success:
                    logger.warning("Export failed - preventing application close")
                    event.ignore()
                    return
                logger.info("Export completed successfully")
            except Exception as e:
                logger.error("Export error: %s", e)
                QMessageBox.warning(self, "Export Error", "Failed to export settings. Please try again.")
                event.ignore()
                return

        elif action == "auto":
            logger.info("User selected Auto Save option")
            try:
                logger.info("Auto save completed successfully")
            except Exception as e:
                logger.error("Auto save error: %s", e)
        event.accept()

