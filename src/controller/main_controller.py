from PySide6.QtCore import QProcess, QTimer
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

from screeninfo import get_monitors
from PySide6.QtWidgets import QFileDialog, QDialog
from PySide6.QtCore import Qt, QSize
from src.models.config import get_icon
from src.models.styles import StyleManager

from src.models.cache_model import get_cache_dir
from src.models.dialog_media_model import DialogMediaModel
from src.models.GenerateMapsThread import GenerateMapsThread
from src.models.cache_model import CacheModel
from src.controller.shortcut import setup_shortcuts
from src.controller.device_list_widget import DeviceListWidget
from src.controller.virtual_camera_controller import VirtualCameraWorker
from src.controller.dialog_media_controller import MediaDialogController
from src.controller.video_context_menu_builder import VideoContextMenuBuilder
from src.controller.button_camera_controller import CameraButtonController
from src.view.dialog_media_prototype import MediaSourceDialogPrototype

from src.view.full_screen_hint import FullscreenHintOverlay
from src.view.dialog_loading import LoadingDialog
from src.view.dialog_information_each_view import CameraInformationDialogEachView
from src.view.dialog_media2 import MediaSourceDialog2
from src.view.dialog_camera_settings import CameraSettingsForm
from src.view.dialog_transformation import DialogTransformation
from src.view.dialog_panorama_config import PanoramaConfiguration
from src.view.dialog_resolution_config import ResolutionConfigDialog
from src.view.dialog_camera_information import CameraInformationDialog
from src.view.dialog_root_password import RootPasswordDialog
from src.view.dialog_video_list import VideoListDialog
from src.view.window_original_view import show_window_original_view

import cv2
import numpy as np
import datetime
import logging
import platform
import shutil
import json
import sys
import os

logger = logging.getLogger(__name__)

class MainController(QMainWindow):
    def __init__(self, ui_main_window, *args, **kwargs):
        QMainWindow.__init__(self, *args, **kwargs)
        self.ui = ui_main_window
        self.check_monitor_resolution()
        self.check_anypoint_on_top()
        self._closing_in_progress = False

    def trigger_to_run(self):
        self.ui.setupUi(self)
        self.camera_controller = CameraButtonController(self)
        self.device_list_widget = DeviceListWidget()

        self.cache_model = CacheModel()
        self.cache_model.load_views_config()

        self.window_primary = None
        self._first_load = False
        self.worker = None
        self.params_cache = {}
        self.device_name = None
        self.loading_dialog = None
        self.loader = None

        self.camera_cache = {}
        self.controller = None
        self.media_dialog_controller = None
        self.dialog_media_model = None
        self.start_time = datetime.datetime.now()
        self._label_fs_container = False
        self._fs_overlay = None
        self.user_seeking = False
        self.total_frames = 0

        # Initialize loader
        self.loading_dialog = LoadingDialog(self)
        self.loading_dialog.hide()
        # self.default_value_slider()

        self.camera_controller.toggle_start_stop()

        # Start to open camera dialog
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)  # Hanya dipanggil sekali setelah 5 detik
        self.timer.timeout.connect(self.auto_set_view_mode)  # Jika timeout, panggil auto_set_view_mode

        self.connect_event()
        self.overlay = None
        self.finish_show = None

        self.shortcuts = setup_shortcuts(self)

    def connect_event(self):
        self.ui.identify_camera_button.clicked.connect(self.toggle_identify_camera)
        self.ui.camera_information_button.clicked.connect(self.show_camera_information)
        self.ui.reset_label_button.clicked.connect(self.reset_label)
        self.ui.panorama_button.clicked.connect(self.show_panorama_config)
        self.ui.resolution_button.clicked.connect(self.show_resolution_config)
        self.ui.window_original_view_button.clicked.connect(lambda: self.show_window_original_view())
        self.ui.video_list_button.clicked.connect(self.show_video_list)
        self.ui.swapable_button.clicked.connect(self.swap_layout)
        self.ui.upside_button.clicked.connect(lambda: self.set_active_orientation_button("upside"))
        self.ui.front_button.clicked.connect(lambda: self.set_active_orientation_button("front"))
        self.ui.downside_button.clicked.connect(lambda: self.set_active_orientation_button("downside"))
        self.ui.reset_all_config_button.clicked.connect(self.reset_all_config)
        self.ui.export_button.clicked.connect(self.export_settings)
        self.ui.import_button.clicked.connect(self.import_settings)
        self.ui.video_label.customContextMenuRequested.connect(self.show_video_context_menu)
        self.ui.horizontal_slider.valueChanged.connect(self.on_slider_horizontal_value_change)
        self.ui.vertical_slider.valueChanged.connect(self.on_slider_vertical_value_change)
        self.ui.reverse_button.clicked.connect(self.on_reverse_button_clicked)
        self.ui.reset_video_button.clicked.connect(self.on_reset_video_button_clicked)
        self.ui.forward_button.clicked.connect(self.on_forward_button_clicked)
        self.ui.fullscreen_button.clicked.connect(self._toggle_label_fullscreen)
        self.ui.slider.sliderPressed.connect(self.on_slider_pressed)
        self.ui.slider.sliderReleased.connect(self.on_slider_released)
        self.ui.slider.valueChanged.connect(self.on_slider_value_changed)
        self.ui.remove_panorama_button.clicked.connect(self.set_panorama_show)
        self.ui.limit_dropdown.currentTextChanged.connect(self.set_limit_anypoint_view)
        self.ui.config_button.clicked.connect(self.toggle_device_list)
        self.ui.ai_tracking.clicked.connect(self.set_status_ai_tracking)
        self.ui.sc_fullscreen.activated.connect(self._toggle_label_fullscreen)
        self.ui.sc_escape.activated.connect(self._exit_label_fullscreen)

        self.ui.video_label.doubleClicked.connect(self.on_double_click)
        self.ui.video_label.scrolledUp.connect(self.on_scroll_up)
        self.ui.video_label.scrolledDown.connect(self.on_scroll_down)
        self.ui.video_label.dragDropped.connect(self.on_drag_drop)

        self.ui.btn_presentation.clicked.connect(lambda: self.set_view_mode("presentation_mode"))
        self.ui.btn_patrol_mode.clicked.connect(lambda: self.set_view_mode("patrol_mode"))
        self.ui.btn_global_mode.clicked.connect(lambda: self.set_view_mode("global_mode"))
        self.ui.btn_discussion_mode.clicked.connect(lambda: self.set_view_mode("discussion_mode"))
        self.ui.btn_original_mode.clicked.connect(lambda: self.set_view_mode(None))
        self.ui.btn_start_record.clicked.connect(self.record_video)

        self.ui.btn_start_camera.clicked.connect(self.camera_controller.toggle_start_stop)
        self.ui.btn_pause_camera.clicked.connect(self.camera_controller.toggle_pause_resume)

        self.ui.scroll_area.setWidget(self.device_list_widget)

    def check_monitor_resolution(self):
        window_geometry = self.ui.geometry()  # Get the geometry (position + size) of the window
        window_x = window_geometry.x()
        window_y = window_geometry.y()

        # Get all connected monitors
        monitors = get_monitors()

        # Determine which monitor the window is on
        for i, monitor in enumerate(monitors):
            # Check if the window's position is within the monitor's geometry
            if (monitor.x <= window_x < monitor.x + monitor.width and
                    monitor.y <= window_y < monitor.y + monitor.height):
                logger.info(f"Window is on Monitor {i + 1}: {monitor.name}, Resolution: {monitor.width} x {monitor.height}")
                break

        if monitor.width >= 3840:
            new_scale = 2.3
        elif monitor.width >= 2560:
            new_scale = 1.5
        elif monitor.width >= 1920:
            new_scale = 1.0
        elif monitor.width >= 1280:
            new_scale = 0.75
        else:
            new_scale = 1.0

        self.change_scale_factor(new_scale)

    def change_scale_factor(self, new_scale):
        """Toggle zoom UI dengan mengubah scale factor"""

        current_scale = self.get_current_scale_factor()

        if current_scale != new_scale:
            logger.info(f"Changing scale from {current_scale} to {new_scale}")
            # Set environment variable untuk restart
            os.environ["QT_SCALE_FACTOR"] = str(new_scale)

            reply = QMessageBox.question(
                self,
                "Restart Required",
                f"UI scale will be changed to {new_scale}x. Restart now?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )

            if reply == QMessageBox.Yes:
                cache_dir = get_cache_dir()
                cache_path = os.path.join(cache_dir, "cache/views_config.json")

                with open(cache_path, "r") as file:
                    data = json.load(file)  # Load data JSON
                data["scale_environment"] = new_scale

                with open(cache_path, "w") as file:
                    json.dump(data, file, indent=4)

                self.restart_application()
            else:
                os.environ["QT_SCALE_FACTOR"] = str(current_scale)
                self.trigger_to_run()

        else:
            logger.info("Scale factor is already at the desired value.")
            self.trigger_to_run()

    def restart_application(self):
        """Restart aplikasi menggunakan QProcess"""
        try:
            python = sys.executable  # Mendapatkan interpreter Python yang sedang digunakan
            args = sys.argv  # Mendapatkan argumen yang digunakan saat memulai aplikasi

            # Membuat instance QProcess untuk menjalankan ulang aplikasi
            process = QProcess()
            process.setProgram(python)  # Menentukan program yang akan dijalankan (interpreter Python)
            process.setArguments(args)  # Menentukan argumen yang akan diteruskan

            # Menjalankan aplikasi baru secara terpisah (Detached)
            if process.startDetached():
                # Memastikan aplikasi keluar setelah proses baru dimulai
                QTimer.singleShot(10000, QApplication.quit)
            else:
                raise Exception("Failed to start new process")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to restart: {str(e)}")

    def hide_playback_layout(self):
        self.ui.slider.hide()
        self.ui.time_label.hide()
        self.ui.reverse_button.hide()
        self.ui.reset_video_button.hide()
        self.ui.forward_button.hide()
        self.ui.fullscreen_button.hide()

    def show_playback_layout(self):
        self.ui.slider.show()
        self.ui.time_label.show()
        self.ui.reverse_button.show()
        self.ui.reset_video_button.show()
        self.ui.forward_button.show()
        self.ui.fullscreen_button.show()

    def hide_camera_direction(self):
        self.ui.orientation_label.hide()
        self.ui.upside_button.hide()
        self.ui.front_button.hide()
        self.ui.downside_button.hide()
        self.default_toggle_buttons_placement()

    def show_camera_direction(self):
        self.ui.orientation_label.show()
        self.ui.upside_button.show()
        self.ui.front_button.show()
        self.ui.downside_button.show()
        self.default_toggle_buttons_placement()

    def _toggle_label_fullscreen(self):
        if self._label_fs_container:
            self._exit_label_fullscreen()
        else:
            self._enter_label_fullscreen()

    def _ensure_fs_overlay(self):
        if self._fs_overlay is None:
            # parent = self (QMainWindow) supaya nutup semua area
            self._fs_overlay = FullscreenHintOverlay(self)
        # pastikan ukurannya pas
        self._fs_overlay.setGeometry(self.rect())
        return self._fs_overlay

    def _exit_label_fullscreen(self):
        if self.overlay and self.overlay.isVisible():
            return
            
        self._label_fs_container = False
        if self._fs_overlay:
            self._fs_overlay.hide()
        
        # Langsung ke maximized tanpa komplikasi
        self.ui.window_primary.showNormal()  # Kembali ke normal dulu
        QTimer.singleShot(50, self.ui.window_primary.showMaximized)  # Lalu maximized
        
        # Reset UI
        width, height = int(1280), int(720)
        self.ui.video_label.setFixedSize(width, height)
        if hasattr(self, 'worker') and self.worker:
            self.worker.change_canvas_resolution(width, height)
        
        self.ui.bottom_bar.show()
        current_view_mode = getattr(self.worker, 'view_mode', None)
        self.hide_show_qslider(current_view_mode)

    def _enter_label_fullscreen(self):
        self._label_fs_container = True
        self.overlay = self._ensure_fs_overlay()
        self.finish_show = self.overlay.show_for()
        
        self.ui.window_primary.showFullScreen()
        self.ui.device_list_pages.hide()
        self.ui.bottom_bar.hide()
        self.hide_show_qslider(False)
        
        width, height = int(1920), int(1080)
        self.worker.change_canvas_resolution(width, height)
        self.ui.video_label.setFixedSize(width, height)

    def _safe_show_maximized(self):
        """Safe method untuk showMaximized pada multi-monitor"""
        try:
            # Dapatkan monitor yang aktif
            screen = QApplication.primaryScreen()
            if hasattr(self, '_pre_fullscreen_screen'):
                screen = self._pre_fullscreen_screen
                
            # Set geometry ke screen yang benar
            screen_geometry = screen.availableGeometry()
            self.setGeometry(screen_geometry)
            
            # Gunakan showMaximized
            self.ui.window_primary.showMaximized()
            
        except Exception as e:
            logger.error(f"Error in safe_show_maximized: {e}")
            # Fallback ke showNormal
            self.ui.window_primary.showNormal()

    def _reset_after_fullscreen_exit(self):
        """Reset UI setelah keluar fullscreen"""
        current_view_mode = getattr(self.worker, 'view_mode', None)
        
        # Reset resolusi berdasarkan mode
        if current_view_mode in ["discussion_mode", "patrol_mode"]:
            width, height = int(1280), int(720)
        else:
            width, height = int(1280), int(720)  # Default untuk semua mode
        
        self.ui.video_label.setFixedSize(width, height)
        if hasattr(self, 'worker') and self.worker:
            self.worker.change_canvas_resolution(width, height)
        
        self.hide_show_qslider(current_view_mode)
        self.ui.bottom_bar.show()

    def _save_window_state(self):
        """Simpan state window sebelum fullscreen"""
        self._pre_fullscreen_geometry = self.geometry()
        self._pre_fullscreen_screen = QApplication.screenAt(self.geometry().center())
        self._pre_fullscreen_state = self.windowState()

    def _restore_window_state(self):
        """Restore window state setelah fullscreen"""
        try:
            # Pastikan window berada di screen yang benar
            if hasattr(self, '_pre_fullscreen_screen') and self._pre_fullscreen_screen:
                # Move window ke screen yang sama
                screen_geometry = self._pre_fullscreen_screen.availableGeometry()
                self.move(screen_geometry.topLeft())
            
            # Restore geometry
            if hasattr(self, '_pre_fullscreen_geometry'):
                QTimer.singleShot(100, lambda: self.setGeometry(self._pre_fullscreen_geometry))
            
            # Restore maximized state
            QTimer.singleShot(150, self._delayed_maximize)
            
        except Exception as e:
            logger.error(f"Error restoring window state: {e}")
            self._fallback_restore()

    def _delayed_maximize(self):
        """Maximize dengan delay untuk menghindari race condition"""
        self.ui.window_primary.showMaximized()

    def _fallback_restore(self):
        """Fallback restore jika method utama gagal"""
        try:
            self.showNormal()
            QTimer.singleShot(100, self.showMaximized)
        except:
            self.showNormal()

    def default_value_slider(self):
        vertical = self.worker.slider_vertical * 100
        horizontal = self.worker.slider_horizontal * 100
        self.ui.vertical_slider.setValue(vertical)
        self.ui.horizontal_slider.setValue(horizontal)

    def on_slider_vertical_value_change(self):
        # This function will be called every time the value of the slider changes
        slider_value = self.ui.vertical_slider.value()
        if slider_value < 4:
            slider_value = 4
            self.ui.vertical_slider.setValue(slider_value)
        if slider_value > 98:
            slider_value = 98
            self.ui.vertical_slider.setValue(slider_value)
        self.worker.change_value_slider_vertical(slider_value)
        logger.info(f"Slider vertical value changed to: {slider_value}")

    def on_slider_horizontal_value_change(self):
        # This function will be called every time the value of the slider changes
        slider_value = self.ui.horizontal_slider.value()
        if slider_value < 25:
            slider_value = 25
            self.ui.horizontal_slider.setValue(slider_value)
        elif slider_value > 56:
            slider_value = 56
            self.ui.horizontal_slider.setValue(slider_value)

        self.worker.change_value_horizontal_vertical(slider_value)
        logger.info(f"Slider horizontal value changed to: {slider_value}")

    def hide_show_qslider(self, view_mode):
        if view_mode == "discussion_mode":
            if self.worker.set_panorama_show:
                self.ui.vertical_slider.show()
                self.ui.horizontal_slider.hide()
            else:
                self.ui.vertical_slider.hide()
                self.ui.horizontal_slider.hide()
        elif view_mode == "patrol_mode":
            self.ui.vertical_slider.hide()
            self.ui.horizontal_slider.show()
        else:
            self.ui.vertical_slider.hide()
            self.ui.horizontal_slider.hide()

    def show_video_context_menu(self, pos):
        worker = getattr(self, 'worker', None)
        if not worker or not getattr(worker, 'isRunning', lambda: False)():
            return
        builder = VideoContextMenuBuilder(self, self.worker)
        menu = builder.build(pos)
        menu.exec(self.ui.video_label.mapToGlobal(pos))

    def _download_current_frame_with_resolution(self, resolution):
        """Handle the image saving based on the selected resolution and view index."""

        # Get the current image (pixmap) from the video label
        pixmap = self.ui.video_label.pixmap()
        if pixmap is None or pixmap.isNull():
            pixmap = self.ui.video_label.grab()  # Take a screenshot if no pixmap available

        if pixmap and not pixmap.isNull():
            # Resize the image according to the selected resolution
            width, height = map(int, resolution.split('x'))
            resized_pixmap = pixmap.scaled(width, height, Qt.KeepAspectRatio)  # Keep aspect ratio

            now = datetime.datetime.now()
            default_name = now.strftime("moil_meeting_%d_%m_%Y_%H_%M_%S.png")
            home = os.path.expanduser("~")
            downloads_folder = os.path.join(home, "Downloads")
            default_full_path = os.path.join(downloads_folder, default_name)
            # Ask user for the file path to save the resized image
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_full_path,
                                                       "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)")

            # If user selects a file path, save the image
            if file_path:
                resized_pixmap.save(file_path)  # Save the resized image
                QMessageBox.information(self, "Image Saved", f"Image saved as {file_path}")
            else:
                QMessageBox.warning(self, "Save Cancelled", "Image saving was cancelled.")
        else:
            QMessageBox.warning(self, "No Image", "No image available to save.")

    def _download_original_frame(self):
        img = getattr(self.worker, "current_frame", None)
        if img is None:
            # handle gracefully
            logger.error("No Original Fisheye to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("original_fisheye_%d_%m_%Y_%H_%M_%S.png")

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Original Fisheye as",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if ok:
            QMessageBox.information(self, "Download Success", f"Saved: {fn}")
        else:
            QMessageBox.critical(self, "Download Failed", f"Failed Save : {fn}")

    def _download_adjust_panorama(self):
        img = getattr(self.worker, "panorama_image_adjust", None)
        if img is None:
            # handle gracefully
            logger.error("No panorama image to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("adjust_panorama_%d_%m_%Y_%H_%M_%S.png")

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Adjust Panorama As",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if ok:
            QMessageBox.information(self, "Download Adjusted Panorama", f"Saved: {fn}")
        else:
            QMessageBox.critical(self, "Download Adjusted Panorama", f"Failed Save: {fn}")

    def _download_panorama(self):
        img = getattr(self.worker, "panorama_image", None)
        if img is None:
            # handle gracefully
            logger.error("No panorama image to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("original_panorama_%d_%m_%Y_%H_%M_%S.png")

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Adjust Panorama As",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if ok:
            QMessageBox.information(self, "Download Panorama", f"Saved: {fn}")
        else:
            QMessageBox.critical(self, "Download Panorama", f"Failed Save: {fn}")

    def _download_anypoint_single(self, index_1_based: int):
        """
        Simpan satu anypoint image sesuai index (1..8) dari worker.anypoint_image.
        """
        # pastikan state ada
        if getattr(self.worker, "anypoint_image", None) is None or getattr(self.worker, "grid_info", None) is None:
            QMessageBox.warning(self, "Download Anypoint", "Canvas/grid is not ready.")
            return

        gi = self.worker.grid_info
        rows = int(gi["rows"])
        cols = int(gi["cols"])
        ew = int(gi["each_width"])
        eh = int(gi["each_height"])
        sx = int(gi.get("start_x", 0))
        sy = int(gi.get("start_y", 0))
        views_count = int(gi.get("views_count", rows * cols))

        # konversi 1-based → 0-based
        idx0 = int(index_1_based)

        # hitung baris/kolom (row-major)
        r = idx0 // cols
        c = idx0 % cols

        x1 = sx + c * ew
        y1 = sy + r * eh
        x2 = x1 + ew
        y2 = y1 + eh

        canvas = self.worker.anypoint_image
        H, W = canvas.shape[:2]
        # clamp supaya aman
        x1c, y1c = max(0, x1), max(0, y1)
        x2c, y2c = min(W, x2), min(H, y2)
        if x1c >= x2c or y1c >= y2c:
            QMessageBox.critical(self, "Download Anypoint", "ROI di luar kanvas. Cek grid_info.")
            return

        # crop (copy saat save untuk menghindari perubahan saat loop terus jalan)
        cell = canvas[y1c:y2c, x1c:x2c].copy()

        # dialog simpan
        ts = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
        default_name = f"adjust_anypoint_{index_1_based}_{ts}.png"

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Simpan Anypoint View",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return

        ext = os.path.splitext(fn)[1].lower()
        if ext == "":
            if selected_filter.startswith("PNG"):
                fn += ".png"
            elif selected_filter.startswith("JPEG"):
                fn += ".jpg"
            elif selected_filter.startswith("BMP"):
                fn += ".bmp"
            else:
                fn += ".png"

        # pastikan uint8 BGR untuk OpenCV
        if cell.dtype != np.uint8:
            cell = np.clip(cell, 0, 255).astype(np.uint8)
        # kalau sumbernya RGB, convert: cell = cv2.cvtColor(cell, cv2.COLOR_RGB2BGR)

        ok = cv2.imwrite(fn, cell)
        if ok:
            QMessageBox.information(self, "Download Success", f"Saved: {fn}")
        else:
            QMessageBox.critical(self, "Download Failed", f"Failed Save : {fn}")

    def _download_anypoint_single_patrol(self, index_1_based: int):
        if getattr(self.worker, "anypoint_image", None) is None:
            QMessageBox.warning(self, "Download Anypoint", "Canvas is not ready")
            return

        base = getattr(self.worker, "anypoint_image")

        H, W = base.shape[:2]

        ratio_anypoint_width = self.worker.slider_horizontal
        ratio_anypoint_width = round(ratio_anypoint_width, 2)
        target_width = int(W * ratio_anypoint_width)

        left_image = base[0:H, 0:target_width].copy()

        ts = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
        default_name = f"adjust_patrol_anypoint_{index_1_based}_{ts}.png"

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Simpan Patrol Anypoint View",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return

        # Tentukan ekstensi
        ext = os.path.splitext(fn)[1].lower()
        if ext == "":
            if selected_filter.startswith("PNG"):
                fn += ".png"
            elif selected_filter.startswith("JPEG"):
                fn += ".jpg"
            elif selected_filter.startswith("BMP"):
                fn += ".bmp"
            else:
                fn += ".png"

        # Pastikan tipe & format
        if left_image.dtype != np.uint8:
            left_image = np.clip(left_image, 0, 255).astype(np.uint8)

        ok = cv2.imwrite(fn, left_image)
        if ok:
            QMessageBox.information(self, "Download Patrol Anypoint", f"Saved: {fn}")
        else:
            QMessageBox.critical(self, "Download Patrol Anypoint", f"Failed Save: {fn}")

    def get_current_scale_factor(self):
        """Mendapatkan scale factor saat ini dari environment"""
        return float(os.environ.get("QT_SCALE_FACTOR", "1"))

    def show_video_list(self):
        """
        Show the video list dialog and handle video playback.
        Ensures the worker is running and dialog is properly shown.
        """
        # Pastikan worker ada dan sedang berjalan
        if not hasattr(self, 'worker') or self.worker is None or not self.worker.isRunning():
            QMessageBox.information(self, "Info", "Please start the camera first to play videos.")
            return
        dialog = None
        try:
            dialog = VideoListDialog(self, self.worker)
            dialog.exec()
        except Exception as e:
            # Tangani kemungkinan error saat membuat atau menampilkan dialog
            logger.error(f"Failed to show video list dialog: {e}")
            QMessageBox.critical(self, "Error", f"Could not open video list: {str(e)}")
        finally:
            if dialog is not None:
                try:
                    dialog.deleteLater()
                except RuntimeError:
                    pass

    def show_camera_setting_action(self, index):
        current_status = self.worker.virtual_status
        if index < 0:
            dialog = PanoramaConfiguration(self, self.worker)
            self.worker.virtual_status = False
        else:
            dialog = CameraSettingsForm(index + 1, self.worker)
            self.worker.virtual_status = False

        if dialog.exec():
            logger.info("Dialog Camera Setting ditutup dengan OK.")
            self.worker.virtual_status = current_status
            if hasattr(dialog, "selected_resolution"):
                QMessageBox.information(
                    self,
                    "Success",
                    f"Success in changing resolutions into {dialog.selected_resolution}"
                )
        else:
            logger.info("Dialog Camera Setting dibatalkan.")
            self.worker.virtual_status = current_status

    def delete_cache_when_reset(self, index):
        """Delete the selected_point_transformation and save it to the cache file."""
        msg_box_rst_pers = QMessageBox(self)
        msg_box_rst_pers.setWindowTitle("Confirm Reset")
        msg_box_rst_pers.setText("Are you sure you want to reset perspective configuration?")
        msg_box_rst_pers.setStyleSheet(StyleManager.ALERT_STYLE)
        msg_box_rst_pers.setWindowIcon(get_icon("moil"))
        msg_box_rst_pers.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box_rst_pers.setDefaultButton(QMessageBox.No)

        reply_conf_pers = msg_box_rst_pers.exec()
        if reply_conf_pers == QMessageBox.Yes:
            cache_dir = self.worker.get_cache_dir_for_frame()
            cache_path = os.path.join(cache_dir, "views_config.json")
            # Read the existing data from the cache
            try:
                with open(cache_path, 'r') as file:
                    data = json.load(file)
                # Update resolution_maps
                placement_camera = data["placement_camera"]
                data[placement_camera]["views_config"][index + 1]["selected_point_transformation"] = None
                # Save the updated resolution_maps back to the cache file
                with open(cache_path, 'w') as file:
                    json.dump(data, file, indent=4)
                # Call generate_maps() in VirtualCameraWorker after updating the resolution
                if self.worker.isRunning():
                    self.worker.reload_views_config()
            except IOError as e:
                logger.error(f"Error saving when delete to cache: {e}")

    def show_transformation_dialog(self, index_view):
        current_status = self.worker.virtual_status
        if self.worker.isRunning():
            dialog = DialogTransformation(parent=self, index=index_view, worker=self.worker)
            self.worker.virtual_status = False
        else:
            logger.info("Tidak ada perangkat untuk konfigurasi transformasi.")

        if dialog.exec():
            logger.info("Dialog Transformation ditutup dengan OK.")
            self.worker.virtual_status = current_status
        else:
            logger.info("Dialog Transformation dibatalkan.")
            self.worker.virtual_status = current_status

    def save_video_image_as(self, index_view, res):
        if index_view < 0:
            index_view = 0
            filename = "panorama_view"
        else:
            index_view += 1
            filename = "anypoint_view_" + str(index_view)
        # Get the current pixmap (image) from video_label
        view_mode = self.worker.view_mode
        if view_mode is None:
            pixmap = self.worker.create_pixmap_from_current_frame()
            filename = "Original_Fisheye_"
        elif view_mode == "discussion_mode":
            view = self.worker.views_config[index_view]
            pixmap = self.worker.create_pixmap_from_map(view, index_view, res)
        elif view_mode == "patrol_mode":
            view = self.worker.views_config[index_view]
            pixmap = self.worker.create_pixmap_from_map(view, index_view, res)
        elif view_mode == "presentation_mode":
            view = self.worker.views_config[self.worker.default_view_presentation + 1]
            pixmap = self.worker.create_pixmap_from_map(view, self.worker.default_view_presentation + 1, res)
            filename = str(view_mode) + "_view_"
        else:
            pixmap = self.ui.video_label.pixmap()
            filename = str(view_mode) + "_view_"

        if pixmap:
            # Generate filename with current date, time, seconds, and milliseconds in the format: YYYY-MM-DD HH-MM-SS-SSS
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
            default_filename = f"_{current_time}.png"  # Default filename with timestamp
            final_filename = filename + default_filename
            # Open a file dialog to save the image

            home = os.path.expanduser("~")
            downloads_folder = os.path.join(home, "Downloads")
            default_full_path = os.path.join(downloads_folder, final_filename)
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_full_path,
                                                       "Images (*.png *.xpm *.jpg *.jpeg)")

            try:
                if file_path:
                    pixmap.save(file_path)
                    QMessageBox.information(self, "Success", f"Saved successfully:\n{file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to save image:\n{str(e)}")

    def pause_resume_specific_view(self, index_view, status=False):
        self.worker.update_json_pause_resume_view(index_view + 1, status)

    def flip_horizontal(self, index_view):
        self.worker.update_json_flip(index_view + 1, horizontal_flip=True)

    def flip_vertical(self, index_view):
        self.worker.update_json_flip(index_view + 1, vertical_flip=True)

    def reset_flip(self, index_view):
        self.worker.update_json_flip(index_view + 1, reset_flip=True)

    def on_double_click(self, x, y):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)
            if self.worker.anypoint_on_top and index_view >= self.worker.limit_anypoint_show:
                index_view = -1
            if index_view < 0:
                return self.set_view_mode("global_mode")

            view_config = self.worker.views_config[index_view + 1]
            show_original_fisheye = view_config["show_original_fisheye"]
            if show_original_fisheye:
                self.set_view_mode(None)
            else:
                self.worker.change_default_view_presentation(index_view)
                self.set_view_mode("presentation_mode")
        elif view_mode == "presentation_mode":
            self.set_view_mode("discussion_mode")
        elif view_mode == "global_mode":
            self.set_view_mode("discussion_mode")
        elif view_mode is None:
            self.set_view_mode("discussion_mode")
        else:
            return None

    def on_scroll_up(self, x, y):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)
            index_view += 1
        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
            index_view += 1
        elif view_mode == "patrol_mode":
            index_view = 1
        else:
            return None
        # check index anypoint
        if index_view <= 0:
            return None
        view = self.worker.views_config[index_view]
        alpha, beta, zoom = view["args"]
        rotation_angle = view["rotation_angle"]
        zoom += 1
        self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom, rotation_angle)

    def on_scroll_down(self, x, y):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)
            index_view += 1
        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
            index_view += 1
        elif view_mode == "patrol_mode":
            index_view = 1
        else:
            return None

        # check index anypoint
        if index_view <= 0:
            return None
        view = self.worker.views_config[index_view]
        alpha, beta, zoom = view["args"]
        rotation_angle = view["rotation_angle"]
        zoom = max(2, zoom - 1)
        self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom, rotation_angle)

    def on_drag_drop(self, x_press, y_press, x_release, y_release):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None

        width = self.ui.video_label.width()
        height = self.ui.video_label.height()

        if (x_press < 0 or x_press > width or y_press < 0 or y_press > height or
                x_release < 0 or x_release > width or y_release < 0 or y_release > height):
            logger.info("on Drag and Drop - x y out of content.")
            return None

        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_drag = self.worker.get_view_index_by_point(x_press, y_press)
            index_drop = self.worker.get_view_index_by_point(x_release, y_release)

        def calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip):
            dx = x_press - x_release
            dy = y_press - y_release
            sensitivity = 0.1

            flip_adjustments = {
                (True, False): (-dy * sensitivity, -dx * sensitivity),  # horizontal flip only
                (False, True): (dy * sensitivity, dx * sensitivity),  # vertical flip only
                (True, True): (dy * sensitivity, -dx * sensitivity),  # both flips
                (False, False): (-dy * sensitivity, dx * sensitivity),  # no flip
            }

            # Check the placement camera condition
            if self.worker.placement_camera in ["DOWN", "FRONT"]:
                # NORMAL (applies to DOWN or FRONT placement)
                alpha = alpha_old + flip_adjustments[(horizontal_flip, vertical_flip)][0]
                beta = beta_old + flip_adjustments[(horizontal_flip, vertical_flip)][1]
            else:
                # Reverse for other placement camera
                alpha = alpha_old - flip_adjustments[(horizontal_flip, vertical_flip)][0]
                beta = beta_old - flip_adjustments[(horizontal_flip, vertical_flip)][1]

            # Batasi nilai pitch dan yaw sesuai range
            new_alpha = max(0, min(alpha, 90))
            new_beta = beta
            return new_alpha, new_beta

        if view_mode == "discussion_mode":
            # Return none if you get index panorama
            
            if self.worker.anypoint_on_top:
                limit = self.worker.limit_anypoint_show
                if index_drag >= limit or index_drop >= limit:
                    return None
                elif index_drag >= limit and index_drop == 0:
                    return None
                elif index_drag >= limit and index_drop == 0:
                    return None
            else:
                
                if index_drag < 0 or index_drop < 0 or index_drop >= self.worker.limit_anypoint_show or index_drag >= self.worker.limit_anypoint_show:
                    return None
            # Logic for drag and drop same index for update alpha beda
            if index_drag == index_drop:
                index_anypoint = index_drag + 1
                view = self.worker.views_config[index_anypoint]
                alpha_old, beta_old, zoom_old = view["args"]
                rotation_angle = view["rotation_angle"]
                horizontal_flip = view["horizontal_flip"]
                vertical_flip = view["vertical_flip"]
                new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip)
                self.worker.update_json_and_generate_map(index_anypoint, new_alpha, new_beta, zoom_old, rotation_angle)

            # logic for switch maps anypoint
            else:
                if self.worker:
                    self.worker.maps[index_drag], self.worker.maps[index_drop] = \
                        self.worker.maps[index_drop], self.worker.maps[index_drag]
                    self.worker.swap_cache_and_files_images(index_drag + 1, index_drop + 1)
                    self.device_list_widget.update_json_order(index_drag + 1, index_drop + 1)
                    self.worker.reload_views_config()
                    self.worker.check_pause_8K_first()

            self.device_list_widget.update_device_list(self.worker.limit_anypoint_show)

        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
            index_view += 1
            view = self.worker.views_config[index_view]
            alpha_old, beta_old, zoom_old = view["args"]
            rotation_angle = view["rotation_angle"]
            horizontal_flip = view["horizontal_flip"]
            vertical_flip = view["vertical_flip"]
            new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip)
            self.worker.update_json_and_generate_map(index_view, new_alpha, new_beta, zoom_old, rotation_angle)

        elif view_mode == "patrol_mode":
            index_drag = self.worker.get_view_by_point_patrol_mode(x_press, x_press)
            if index_drag == 0:
                index_view = 1
                view = self.worker.views_config[index_view]
                alpha_old, beta_old, zoom_old = view["args"]
                rotation_angle = view["rotation_angle"]
                horizontal_flip = view["horizontal_flip"]
                vertical_flip = view["vertical_flip"]
                new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip)
                self.worker.update_json_and_generate_map(index_view, new_alpha, new_beta, zoom_old, rotation_angle)
            return None
        else:
            return None

    def default_identify_camera(self):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_identify_show_value()
        if check:
            self.ui.identify_camera_button.setText("View Numbers Show")
            self.ui.identify_camera_button.setStyleSheet(StyleManager.SUCCES_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE)
        else:
            self.ui.identify_camera_button.setText("View Numbers Hide")
            self.ui.identify_camera_button.setStyleSheet(StyleManager.DANGER_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE)

    def toggle_identify_camera(self):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_identify_show_value()
        if check:
            self.ui.identify_camera_button.setText("View Numbers Hide")
            self.ui.identify_camera_button.setStyleSheet(StyleManager.DANGER_BUTTON_STYLE)
            self.worker.change_identify_show(False)
        else:
            self.ui.identify_camera_button.setText("View Numbers Show")
            self.ui.identify_camera_button.setStyleSheet(StyleManager.SUCCES_BUTTON_STYLE)
            self.worker.change_identify_show(True)

    def default_toggle_buttons_placement(self, generate=False):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")
        try:
            with open(cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return None
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return None

        # Ambil nilai placement_camera jika tersedia
        placement_camera = data.get("placement_camera")
        if placement_camera is None:
            logger.warning("Tidak ada nilai 'placement_camera' dalam file cache!")
            return None

        # Panggil fungsi toggle_buttons_placement dengan nilai yang ditemukanmen
        self.set_active_orientation_button(placement_camera, generate=generate)

    def generate_maps_switch_camera_driection(self, direction):
        """ direction can be UP, DOWN, FRONT"""
        if self.worker.choose_path_frame == "media":
            file_extension = os.path.splitext(self.worker.device)[1].lower()
            if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                self.hide_playback_layout()

        self.worker.switch_status_placement_camera(direction)
        self._first_load = False
        self.process_generate_maps_thread()

    def show_panorama_config(self):
        """Show the panorama configuration dialog"""
        current_status = self.worker.virtual_status
        dialog = PanoramaConfiguration(self, self.worker)
        self.worker.virtual_status = False
        if dialog.exec():
            self.worker.virtual_status = current_status
            values = dialog.get_values()
            logger.info("Panorama configuration values:", values)
        else:
            logger.info("Panorama Config dibatalkan.")
            self.worker.virtual_status = current_status

    def show_hide_original_view(self, index, value):
        self.worker.update_json_and_reload_config_view(index, "show_original_fisheye", value)

    def show_camera_information(self):
        # Cek apakah dialog sudah ada dan masih terbuka
        if hasattr(self, 'camera_info_dialog') and self.camera_info_dialog:
            if self.camera_info_dialog.isVisible():
                self.camera_info_dialog.raise_()
                self.camera_info_dialog.activateWindow()
                return
            else:
                self.camera_info_dialog = None
        
        self.camera_info_dialog = CameraInformationDialog(self.device_name, self.start_time, self.worker, self)
        self.camera_info_dialog.setWindowModality(Qt.NonModal)
        self.camera_info_dialog.destroyed.connect(self.on_camera_info_dialog_destroyed)
        original_close_event = self.camera_info_dialog.closeEvent
        def custom_close_event(event):
            original_close_event(event)
            self.camera_info_dialog = None
        self.camera_info_dialog.closeEvent = custom_close_event
        self.camera_info_dialog.show()

    def on_camera_info_dialog_destroyed(self):
        """Handler ketika camera info dialog dihancurkan"""
        self.camera_info_dialog = None

    def show_camera_information_each_view(self, index_view):
        # Gunakan dictionary untuk menyimpan multiple dialog jika diperlukan
        if not hasattr(self, 'camera_info_each_dialogs'):
            self.camera_info_each_dialogs = {}
        
        # Cek apakah dialog untuk view ini sudah ada dan visible
        dialog_key = f"view_{index_view}"
        if dialog_key in self.camera_info_each_dialogs:
            dialog = self.camera_info_each_dialogs[dialog_key]
            if dialog and dialog.isVisible():
                dialog.raise_()
                dialog.activateWindow()
                return
        
        # Buat dialog baru (tutup yang lama jika ada)
        if dialog_key in self.camera_info_each_dialogs:
            old_dialog = self.camera_info_each_dialogs[dialog_key]
            if old_dialog:
                old_dialog.close()
        
        dialog = CameraInformationDialogEachView(self.worker, index_view + 1, self)
        self.camera_info_each_dialogs[dialog_key] = dialog
        dialog.show()

    def show_resolution_config(self):
        dialog = ResolutionConfigDialog(self, self.worker)
        if dialog.exec() == QDialog.Accepted:
            selected_res = dialog.get_selected_resolution()
            self._first_load = False
            self.process_generate_maps_thread()
            if selected_res:
                logger.info(f"Selected resolution: {selected_res}")
        else:
            logger.info("Resolution selection canceled.")

    def show_window_original_view(self):
        """Show a new window with original view and ensure it stays on top"""
        # Cek apakah window sudah ada dan masih valid
        if hasattr(self, 'original_view_window') and self.original_view_window:
            # Jika window masih ada, focus ke window tersebut
            if self.original_view_window.isVisible():
                self.original_view_window.raise_()
                self.original_view_window.activateWindow()
                return
            else:
                # Jika window tidak visible, reset variabel
                self.original_view_window = None
        
        # Buat window baru hanya jika belum ada
        self.original_view_window = show_window_original_view(self, self.worker)
        # Set it to stay on top
        self.original_view_window.setWindowFlags(
            self.original_view_window.windowFlags() | Qt.WindowCloseButtonHint
        )
        
        self.original_view_window.destroyed.connect(self.on_original_view_window_destroyed)
        
        # Override closeEvent untuk handle penutupan window
        self.original_view_window.closeEvent = lambda event: self.on_original_view_window_close(event)
        
        self.original_view_window.show()

    def on_original_view_window_destroyed(self):
        """Handler ketika original view window dihancurkan"""
        self.original_view_window = None

    def on_original_view_window_close(self, event):
        """Handler ketika original view window ditutup"""
        # Terima event close normal
        event.accept()
        # Reset referensi
        self.original_view_window = None

    def destroy_window_original_view(self):
        """Close and destroy the original view window if it exists"""
        if hasattr(self, 'original_view_window') and self.original_view_window:
            self.original_view_window.close()  # Memicu closeEvent
            self.original_view_window.deleteLater()  # Lepaskan dari memori Qt
            self.original_view_window = None  # Reset referensi

    def set_status_ai_tracking(self):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_status_face_tracker()
        if check:
            self.ui.ai_tracking.setText("AI Tracking (OFF)")
            self.worker.index_stopped.disconnect()
            self.worker.index_moving.disconnect()
            self.ui.ai_tracking.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
            self.worker.switch_status_face_tracker(False)
        else:
            self.ui.ai_tracking.setText("AI Tracking (ON)")
            self.ui.ai_tracking.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
            self.worker.switch_status_face_tracker(True)
            self.worker.index_moving.connect(self.on_index_moving)
            self.worker.index_stopped.connect(self.on_index_stopped)

    def auto_set_view_mode(self):
        """Dipanggil secara otomatis setelah 5 detik jika tidak ada index_stopped."""
        self.set_view_mode("discussion_mode")

    def on_index_moving(self, index):
        """Dipanggil saat index_moving dipancarkan."""
        self.timer.start(5000)  # 5000 ms = 5 detik
        self.set_view_mode("presentation_mode")

    def on_index_stopped(self, index):
        """Dipanggil saat index_stopped dipancarkan."""
        self.timer.stop()
        self.set_view_mode("discussion_mode")

    def switch_page(self, index):
        self.ui.device_list_pages.setCurrentIndex(index)

    def toggle_device_list(self):
        if self.worker.device_list_visible:
            self.ui.device_list_pages.hide()
            self.worker.change_side_bar_visible(False)
        else:
            self.ui.device_list_pages.show()
            self.default_toggle_buttons_placement()
            self.worker.change_side_bar_visible(True)

    def show_toast(self, message, duration=5000):
        """Menampilkan pesan toast di bagian atas layar."""
        self.ui.toast_label.setText(message)
        self.ui.toast_label.adjustSize()
        self.ui.toast_container.show()
        QTimer.singleShot(duration, self.toast_finished)

    def toast_finished(self):
        if self.worker.record_status != "record":
            self.ui.toast_container.hide()
        else:
            if hasattr(self, "worker"):
                try:
                    self.worker.record_time_updated.connect(self.update_record_timer)
                except Exception as e:
                    logger.error("Error connect:", e)

    def update_record_timer(self, time_str):
        if self.worker.record_status != "record":
           return
        self.ui.toast_label.setText(f"Recording {time_str}")
        self.ui.toast_container.show()

    def record_video(self):
        try:
            # Get the record button
            record_btn = self.ui.btn_start_record

            # Check current state
            if record_btn.text().strip() == "START RECORD":
                # Switch to recording state
                record_btn.setText(" STOP RECORD")
                record_btn.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
                # Start recording

                if hasattr(self, 'worker') and self.worker.isRunning():
                    self.worker.start_recording()
                    self.show_toast('<font color="red">▶</font>  Recording Started', 2000)
            else:
                while True:
                    if hasattr(self, 'worker') and self.worker.isRunning():
                        if self.worker.outfile is not None and self.worker.writer_original is not None and self.worker.writer_preview is not None:
                            # Switch back to ready state
                            record_btn.setText(" START RECORD")
                            record_btn.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
                            # Stop recording
                            if hasattr(self, 'worker') and self.worker.isRunning():
                                message = '<font color="red">■</font>  Recording Finished. \n The recording has been saved to ' + self.worker.outfile.get(
                                    'preview')
                                self.worker.stop_recording()
                                self.worker.record_time_updated.disconnect(self.update_record_timer)
                                self.show_toast(message, 7000)
                            break
                    else:
                        break
        except AttributeError as e:
            logger.error(f"Error in record_video: {e}")
            logger.info("Available buttons:", [attr for attr in dir(self) if attr.startswith('btn_')])

    def check_root(self):
        """Memeriksa apakah aplikasi dijalankan dengan akses root"""
        if os.geteuid() != 0:
            # Membuka dialog untuk memasukkan password root
            self.controller.model.load_camera_parameters_cache_from_json()
            password_linux = self.controller.model.password_linux
            dialog = RootPasswordDialog(self)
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
                self.show_root_access_error()
                return False
        else:
            logger.info("Scripts running under root.")
            return True

    def show_root_access_error(self):
        """Show a popup message that root access is required"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.NoIcon)  # Hilangkan ikon bawaan biar tidak di kiri

        # Gunakan HTML + emoji atau gambar kecil (opsional)
        msg.setText(
            """<div align='center'>
            <p><b>Root access is required to continue.</b></p>
            <p style='font-size:32px;'>❌</p>
            <p><span style='color:#00ffff;'>Please enter the correct root password.</span></p>
            </div>"""
        )

        msg.setWindowTitle("Root Access Required")
        msg.setStyleSheet(StyleManager.ALERT_STYLE)
        msg.exec()

    def show_add_device_dialog(self):
        if not self.media_dialog_controller:
            self.dialog_media_model = DialogMediaModel()
            self.media_dialog_controller = MediaDialogController(self.dialog_media_model)
            self.controller = self.media_dialog_controller

        if platform.system() == 'Linux':
            check = self.check_root()
            if not check:
                return None

        latest_source = self.controller.model.latest_source
        check_file_camera_parameters = self.controller.model.check_and_create_file_camera_parameters_json()

        # PERBAIKAN: Validasi dan pastikan parent visible
        parent = self
        if not parent.isVisible():
            # Cari window yang visible sebagai fallback
            visible_parent = QApplication.activeWindow()
            if visible_parent:
                parent = visible_parent

        if latest_source is not None and check_file_camera_parameters:
            msg_box = QMessageBox(parent)
            msg_box.setWindowTitle("Use Last Resource?")
            msg_box.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint)
            msg_box.setText(f"Do you want to use the last used resource from {latest_source}?")
            msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            msg_box.setDefaultButton(QMessageBox.No)
            msg_box.setWindowIcon(get_icon('moil'))
            msg_box.setStyleSheet(StyleManager.ALERT_STYLE)

            self._center_and_show_dialog(msg_box, parent)
            
            reply = msg_box.exec()
        else:
            reply = QMessageBox.No

        if reply == QMessageBox.Yes:
            source = latest_source
            if source == "camera":
                camera_param_cache = self.controller.model.current_camera_parameters
                params = camera_param_cache[1]
                device = camera_param_cache[0]
                ok, reason = self.controller.model.is_camera_available(device)
            elif source == "media":
                media_param_cache = self.controller.model.current_media_parameters
                media_path_cache = self.controller.model.cache_media_path
                params = media_param_cache
                device = media_path_cache
                ok, reason = self.controller.model.is_file_available(device)
            elif source == "camUrl":
                camUrl_param_cache = self.controller.model.current_cameraurl_parameters
                camUrl_path_cache = self.controller.model.cache_cameraurl_path
                params = camUrl_param_cache
                device = camUrl_path_cache
                ok, reason = self.controller.model.is_stream_available(device)
            else:
                ok, reason = False, f"Unknown source {source}"

            if ok:
                self.controller.set_selected_values(params, device)
                try:
                    self.start_virtual_camera(source, params, device)
                    return  # sukses, stop disini
                except Exception as e:
                    logger.error(f"Error starting virtual camera from cache: {e}")
            else:
                err_box = QMessageBox(parent)
                err_box.setIcon(QMessageBox.Critical)
                err_box.setWindowTitle("Resource Unavailable")
                err_box.setText(reason)
                err_box.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint)

                err_box.setStyleSheet("""
                    QMessageBox {
                        background-color: #222831;
                        color: white;
                        font-family: Arial;
                    }

                    QMessageBox QPushButton {
                        min-width: 80px;
                        padding: 5px 10px;
                        border-radius: 4px;
                        border: 1px solid #444;
                    }

                    QMessageBox QPushButton[text="Yes"],
                    QMessageBox QPushButton[text="&Yes"] {
                        background-color: #00473E; 
                        color: white; 
                        font-size: 14px;
                        padding: 4px 8px; 
                        border-radius: 5px;
                        border: none;  
                    }
                    QMessageBox QPushButton[text="Yes"]:hover,
                    QMessageBox QPushButton[text="&Yes"]:hover {
                        background-color: #008E76;
                    }

                    QMessageBox QPushButton[text="No"],
                    QMessageBox QPushButton[text="&No"] {
                        background-color: #8A0000; 
                        color: white; 
                        font-size: 14px;
                        padding: 4px 8px; 
                        border-radius: 5px;
                        border: none;  
                    }
                    QMessageBox QPushButton[text="No"]:hover,
                    QMessageBox QPushButton[text="&No"]:hover {
                        background-color: #FF4C4C;
                    }

                    QMessageBox QPushButton[text="OK"],
                    QMessageBox QPushButton[text="&OK"] {
                        background-color: #00473E;
                        color: white;
                    }
                    QMessageBox QPushButton[text="OK"]:hover,
                    QMessageBox QPushButton[text="&OK"]:hover {
                        background-color: #008E76;
                    }
                    QMessageBox QPushButton[text="OK"]:pressed,
                    QMessageBox QPushButton[text="&OK"]:pressed {
                        background-color: #00735C;
                    }
                """)

                err_box.exec()

        dialog = MediaSourceDialog2(self.controller, parent)
        dialog.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint)
        
        # PERBAIKAN: Posisikan dialog
        self._center_and_show_dialog(dialog, parent)
        
        if dialog.exec():
            selected_values = dialog.get_selected_values()
            selected_name = dialog.get_selected_name()
            params = selected_values["parameter"]
            device = selected_values["media_path"]
            source = selected_values["source"]
            self.device_name = selected_name["device_name"]
            self.controller.set_selected_values(params, device)
            self.controller.model.update_latest_source_cache_from_json(source)
            try:
                self.start_virtual_camera(source, params, device)
            except Exception as e:
                logger.error(f"Error starting virtual camera from dialog: {e}")
        else:
            logger.info("Dialog cancelled")

    def _center_and_show_dialog(self, dialog, parent):
        """Memastikan dialog terpusat dan visible pada parent"""
        try: 
            dialog.raise_()
            dialog.activateWindow()
            
        except Exception as e:
            logger.warning(f"Error positioning dialog: {e}")
            # Fallback: biarkan Qt handle positioning
            pass


    def update_slider(self, current_frame, total_frames):
        """Update slider position based on current frame."""
        if total_frames <= 0:
            return  # Hindari division by zero

        self.total_frames = total_frames

        if not self.user_seeking:
            self.ui.slider.blockSignals(True)  # Block signals to prevent recursion
            self.ui.slider.setMaximum(total_frames - 1)
            self.ui.slider.setValue(current_frame)
            self.ui.slider.blockSignals(False)

        # Update time label
        if hasattr(self, 'worker') and self.worker and hasattr(self.worker, 'fps') and self.worker.fps > 0:
            current_time = current_frame / self.worker.fps
            total_time = total_frames / self.worker.fps
            self.ui.time_label.setText(
                f"{self.format_time(current_time)} / {self.format_time(total_time)}"
            )

    def on_slider_value_changed(self):
        """Dipanggil saat slider diubah oleh pengguna."""
        if self.user_seeking:
            # Menghitung frame berdasarkan posisi slider
            frame = self.ui.slider.value()
            self.jump_to_frame(frame)

    def jump_to_frame(self, frame):
        """Melompat ke frame tertentu berdasarkan nilai slider."""
        if hasattr(self, 'worker') and self.worker and hasattr(self.worker, 'seek_to_frame'):
            self.worker.seek_to_frame(frame)
        self.current_frame = frame
        self.update_slider(frame, self.total_frames)

    def on_slider_pressed(self):
        """Dipanggil saat slider ditekan, menandakan pengguna mulai menyeret."""
        self.user_seeking = True

    def on_slider_released(self):
        """Dipanggil saat pengguna melepas slider."""
        self.user_seeking = False
        frame = self.ui.slider.value()
        self.jump_to_frame(frame)

    def on_reset_video_button_clicked(self):
        frame = 0
        self.user_seeking = False
        if self.worker:
            self.worker.seek_to_frame(frame)

    def on_reverse_button_clicked(self):
        frame = max(self.ui.slider.value() - (5 * self.worker.fps), 0)
        self.user_seeking = False
        if self.worker:
            self.worker.seek_to_frame(frame)

    def on_forward_button_clicked(self):
        frame = self.ui.slider.value() + (5 * self.worker.fps)
        self.user_seeking = False
        if self.worker:
            self.worker.seek_to_frame(frame)

    def format_time(self, seconds):
        """Format waktu dalam menit:detik."""
        minutes = int(seconds) // 60
        secs = int(seconds) % 60
        milliseconds = int((seconds - int(seconds)) * 100)
        return f"{minutes:02}:{secs:02}.{milliseconds:02}"

    def reset_all_config(self):
        msg_box_rst_conf = QMessageBox(self)
        msg_box_rst_conf.setWindowTitle("Confirm Reset")
        msg_box_rst_conf.setText("Are you sure you want to reset all configuration?")
        msg_box_rst_conf.setWindowFlags( Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint  )
        msg_box_rst_conf.setStyleSheet(StyleManager.ALERT_STYLE)
        msg_box_rst_conf.setWindowIcon(get_icon("moil"))
        msg_box_rst_conf.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box_rst_conf.setDefaultButton(QMessageBox.No)

        reply_conf = msg_box_rst_conf.exec()
        if reply_conf == QMessageBox.Yes:
            if self.worker.choose_path_frame == "media":
                file_extension = os.path.splitext(self.worker.device)[1].lower()
                if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                    self.hide_playback_layout()
            cache_dir = self.worker.get_cache_dir_for_frame()
            cache_file = os.path.join(cache_dir, "views_config.json")
            CacheModel.reset_cache(cache_file)
            self.worker.reload_views_config()
            self._first_load = False
            self.process_generate_maps_thread()

    def start_virtual_camera(self, source, parameters, device):
        """Start the virtual camera worker."""
        self.worker = None
        self.worker = VirtualCameraWorker(source, parameters, device)
        self.process_generate_maps_thread(False)

    def on_generate_finished(self):
        view_mode = self.worker.view_mode
        self.device_list_widget.set_worker(self.worker)
        self.worker.frame_processed.connect(self.update_video_label)
        self.worker.fps_updated.connect(self.update_fps_label)
        self.default_value_slider()
        limit_value = self.worker.limit_anypoint_show
        self.ui.limit_dropdown.setCurrentText(str(limit_value))
        self.worker.check_pause_8K_first()
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            self.worker.error_signal.connect(self.handle_error)
            self.worker.start()

        # ── bersihkan thread ────────────────────────
        if self.generate_maps_thread is not None:
            self.generate_maps_thread.deleteLater()  # minta Qt hapus
            self.generate_maps_thread = None  # putus referensi Python

    def update_fps_label(self, fps):
        """Update the QLabel with the fps."""
        self.ui.fps_label.setText(f"FPS: {str(fps)}")

    def update_video_label(self, pixmap):
        """Update the QLabel with the processed frame."""
        self.ui.video_label.setPixmap(pixmap)
        self.loading_dialog.hide()
        self.ui.video_label.show()
        if not hasattr(self, "_first_load") or not self._first_load:
            if self.worker is not None:
                self.default_toggle_buttons_placement()
                self.default_identify_camera()
                self.ui.btn_start_camera.setText("STOP CAMERA")
                self.ui.btn_start_camera.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
                self.ui.btn_start_camera.setIcon(get_icon('stop'))
                self.ui.config_button.show()
                self.ui.btn_pause_camera.show()
                self.ui.btn_pause_camera.setStyleSheet(StyleManager.SECONDARY_BUTTON_STYLE)
                self.ui.btn_start_record.show()
                self.ui.btn_presentation.show()
                self.ui.btn_presentation.show()
                self.ui.btn_original_mode.show()
                self.ui.btn_discussion_mode.show()
                self.ui.btn_global_mode.show()
                self.ui.btn_patrol_mode.show()
                if self.worker.choose_path_frame == "media":
                    file_extension = os.path.splitext(self.worker.device)[1].lower()
                    if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                        self.show_playback_layout()
                        self.worker.position_updated.connect(self.update_slider)
                        self.ui.slider.setEnabled(True)
                self.complete_mode_change(self.worker.view_mode)
                self.hide_show_qslider(self.worker.view_mode)
                self._first_load = True

    def handle_error(self, error_message):
        """Handle errors emitted from the worker (e.g., camera unplug)."""

        logger.error(f"Error from worker: {error_message}")

        worker = getattr(self, "worker", None)

        # Stop worker safely if still running
        if worker is not None:
            try:
                # Supaya tidak terjadi double-stop dari tombol
                if hasattr(self, "camera_controller"):
                    self.camera_controller._is_stopping = True

                if worker.isRunning():
                    # stop() harusnya set running False di worker kamu
                    worker.stop()

                    # Tunggu sampai thread benar-benar selesai
                    worker.wait()

            except Exception as e:
                logger.error(f"Error while stopping worker in handle_error: {e}")

            finally:
                try:
                    worker.deleteLater()
                except Exception:
                    pass
                self.worker = None

                if hasattr(self, "camera_controller"):
                    self.camera_controller._is_stopping = False

        # Reset UI state (tanpa confirm)
        self.hide_show_qslider(None)
        self._first_load = True

        if hasattr(self, "camera_controller"):
            self.camera_controller._reset_ui_after_stop()

        self.hide_playback_layout()
        self.destroy_window_original_view()

    def closeEvent(self, event):
        """Ensure the worker thread stops safely when the application closes."""
        worker = getattr(self, "worker", None)
        if worker is not None:
            if worker.eightKResolution:
                for index, value in worker.generate8K.items():
                    view = worker.views_config[index]
                    alpha, beta, zoom = view["args"]
                    rotation_angle = view["rotation_angle"]
                    adj_zoom = zoom / 2
                    if value:
                        self.worker.update_json_and_generate_map(index, alpha, beta, adj_zoom, rotation_angle)
                        worker.update_json_pause_resume_view(index, False)
                        worker.generate8K[index] = False
            try:
                if worker.isRunning():
                    worker.stop()
                    worker.wait()  # ensure it finishes
                self._first_load = False
            except Exception as e:
                logger.warning(f"[WARN] Error stopping worker during close: {e}")

        event.accept()

    def set_view_mode(self, view_mode):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or self.worker is None or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the view mode.")
            return self.show_add_device_dialog()

        self.hide_show_qslider(view_mode)
        self.complete_mode_change(view_mode)

    def complete_mode_change(self, view_mode):
        """Complete the mode change process and hide the loader."""
        if hasattr(self, 'worker') and self.worker.isRunning():
            self.worker.set_view_mode(view_mode)
        if view_mode is None:
            self.ui.config_button.show()
            self.ui.remove_panorama_button.hide()
            self.ui.identify_camera_button.hide()
            self.hide_camera_direction()
            self.ui.panorama_button.hide()
            self.ui.view_list_label.hide()
            self.device_list_widget.hide()
            self.ui.limit_label.hide()
            self.ui.limit_dropdown.hide()
            self.ui.ai_tracking.hide()
            self.ui.reset_label_button.hide()
            self.ui.swapable_button.hide()
        elif view_mode == "presentation_mode":
            self.ui.config_button.show()
            self.ui.remove_panorama_button.hide()
            self.ui.identify_camera_button.hide()
            self.show_camera_direction()
            self.ui.panorama_button.hide()
            self.ui.view_list_label.show()
            self.device_list_widget.show()
            self.ui.limit_label.hide()
            self.ui.limit_dropdown.hide()
            self.ui.ai_tracking.show()
            self.device_list_widget.update_device_list(9, set_viewcard=self.worker.get_default_view_presentation())
            self.ui.reset_label_button.hide()
            self.ui.swapable_button.hide()
        elif view_mode == "discussion_mode":
            self.ui.config_button.show()
            self.ui.identify_camera_button.show()
            self.ui.remove_panorama_button.show()
            self.show_camera_direction()
            self.ui.panorama_button.show()
            self.ui.view_list_label.show()
            self.device_list_widget.show()
            self.ui.limit_label.show()
            self.ui.limit_dropdown.show()
            self.ui.ai_tracking.show()
            self.set_limit_anypoint_view()
            self.cek_panorama_show()
            self.ui.reset_label_button.show()
            self.ui.swapable_button.show()
        elif view_mode == "patrol_mode":
            self.ui.config_button.show()
            self.ui.remove_panorama_button.hide()
            self.ui.identify_camera_button.hide()
            self.show_camera_direction()
            self.ui.panorama_button.show()
            self.ui.view_list_label.show()
            self.device_list_widget.show()
            self.ui.limit_label.hide()
            self.ui.limit_dropdown.hide()
            self.ui.ai_tracking.hide()
            self.device_list_widget.update_device_list(1)
            self.ui.reset_label_button.hide()
            self.ui.swapable_button.hide()
        else:
            self.ui.config_button.show()
            self.ui.remove_panorama_button.hide()
            self.ui.identify_camera_button.hide()
            self.show_camera_direction()
            self.ui.panorama_button.show()
            self.ui.view_list_label.hide()
            self.device_list_widget.hide()
            self.ui.limit_label.hide()
            self.ui.limit_dropdown.hide()
            self.ui.ai_tracking.hide()
            self.ui.reset_label_button.hide()
            self.ui.swapable_button.hide()

    def set_panorama_show(self):
        """Set the view mode dynamically."""
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        check = self.worker.get_panorama_show_value()
        if check:
            self.ui.remove_panorama_button.setText("Panorama Hide")
            self.ui.remove_panorama_button.setIcon(get_icon("invisible"))
            self.ui.remove_panorama_button.setIconSize(QSize(20, 20))
            self.ui.remove_panorama_button.setToolTip("Switch Show Panorama")

            self.ui.remove_panorama_button.setStyleSheet(
                StyleManager.OFF_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
            )
            self.worker.change_panorama_show(False)
            self.ui.vertical_slider.hide()
        else:
            self.ui.remove_panorama_button.setText("Panorama Show")
            self.ui.remove_panorama_button.setIcon(get_icon("visible"))
            self.ui.remove_panorama_button.setToolTip("Switch Hide Panorama")
            self.ui.remove_panorama_button.setIconSize(QSize(20, 20))
            self.ui.remove_panorama_button.setStyleSheet(
                StyleManager.ON_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE
            )
            self.worker.change_panorama_show(True)
            self.ui.vertical_slider.show()

    def cek_panorama_show(self):
        check = self.worker.get_panorama_show_value()
        if check:
            self.ui.remove_panorama_button.setText("Panorama Show")
            self.ui.remove_panorama_button.setIcon(get_icon("visible"))
            self.ui.remove_panorama_button.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
            self.ui.vertical_slider.show()
        else:
            self.ui.remove_panorama_button.setText("Panorama Hide")
            self.ui.remove_panorama_button.setIcon(get_icon("invisible"))

            self.ui.remove_panorama_button.setStyleSheet(StyleManager.OFF_BUTTON_STYLE)
            self.ui.vertical_slider.hide()

    def set_limit_anypoint_view(self):
        new_limit = int(self.ui.limit_dropdown.currentText())
        self.worker.change_limit_anypoint_show(new_limit)
        self.device_list_widget.set_worker(self.worker)
        self.device_list_widget.update_device_list(new_limit)
        logger.info(f"Limit changed to: {self.ui.limit_dropdown.currentText()}")

    def show_loader(self):
        self.loader.move(self.geometry().center() - self.loader.rect().center())
        self.loader.show()
        QApplication.processEvents()

    def hide_loader(self):
        self.loader.hide()

    def reset_label(self):
        msg_box_rst_lbl = QMessageBox(self)
        msg_box_rst_lbl.setWindowTitle("Confirm Reset")
        msg_box_rst_lbl.setText("Are you sure you want to reset all label?")
        msg_box_rst_lbl.setWindowFlags( Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint)
        msg_box_rst_lbl.setStyleSheet(StyleManager.ALERT_STYLE)
        msg_box_rst_lbl.setWindowIcon(get_icon("moil"))
        msg_box_rst_lbl.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box_rst_lbl.setDefaultButton(QMessageBox.No)

        reply_label = msg_box_rst_lbl.exec()
        if reply_label == QMessageBox.Yes:
            for index in range(8):
                self.worker.update_json_label_settings(index, None, 16, "Center")
            self.views_config = self.worker.views_config

    def export_settings(self):
        # Get the path to the config file
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")
        cache_choosen_path = self.worker.choose_path_frame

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
                QMessageBox.information(self, "Success", "Configuration exported successfully!")
                return True
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to export configuration: {str(e)}")
                return False
        else:
            return False

    def import_settings(self):
        # Get the path to the current config file (views_config.json)
        cache_dir = self.worker.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")
        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        # Open a file dialog to select the configuration file to import
        import_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Configuration",
            downloads_folder,
            "JSON Files (*.json);;All Files (*)"
        )
        # If a file was selected
        if import_path:

            if not CacheModel().check_cache_validity(cache_path=import_path, file_import=True):
                return QMessageBox.warning(self, "Error",
                                           f"Failed to import configuration: invalid or outdated version.")
            try:
                # Check if the old config exists and delete it
                if os.path.exists(cache_path):
                    os.remove(cache_path)

                # Rename the selected file to views_config.json in the cache directory
                shutil.copy(import_path, cache_path)

                self.worker.reload_views_config()

                self.process_generate_maps_thread()

                # Inform the user of success
                QMessageBox.information(self, "Success", "Configuration imported successfully!")
            except Exception as e:
                # In case of an error
                QMessageBox.warning(self, "Error", f"Failed to import configuration: {str(e)}")

    def process_generate_maps_thread(self, worker_run=True):
        self._first_load = False
        self.hide_show_qslider(None)
        if worker_run:
            self.worker.frame_processed.disconnect()
        self.worker.validate_resolution_maps()
        self.ui.video_label.hide()
        self.loading_dialog.progress_bar.setValue(0)
        if self.worker.choose_path_frame == "media":
            file_extension = os.path.splitext(self.worker.device)[1].lower()
            if file_extension in ['.mp4', '.avi', '.mov', '.mkv']:
                self.hide_playback_layout()
        self.generate_maps_thread = GenerateMapsThread(self.worker)
        self.generate_maps_thread.progress.connect(self.loading_dialog.update_progress)
        self.generate_maps_thread.finished.connect(self.on_generate_finished)
        self.loading_dialog.show()
        self.generate_maps_thread.start()
        if self.worker.device_list_visible:
            self.ui.device_list_pages.show()
        else:
            self.ui.device_list_pages.hide()
        if self.worker.anypoint_on_top:
            self.ui.swapable_button.setText("Swap Anypoint to Panorama")
        else:
            self.ui.swapable_button.setText("Swap Panorama to Anypoint")

    def set_active_orientation_button(self, active_button, generate=True):
        """Set active orientation button and disable others (UI only)"""
        # Reset semua button ke state normal
        normal_style ="""
                        QPushButton {
                            background-color: #28a745;
                            color: white;
                            font-size: 14px;
                            border-radius: 8px;
                            font-weight: bold;
                            padding: 5px;
                            min-width: 30px;
                        }
                        QPushButton:hover {
                            background-color: #218838;
                        }
                        QPushButton:pressed {
                            background-color: #1e7e34;
                        }
                    """  + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        active_style = StyleManager.ON_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        disable_style = StyleManager.DISABLED_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE + "font-size: 14px"
        if active_button is None:
            active_button = disable_style
        # Atur style dan status enabled untuk semua button
        if active_button == "upside" or active_button == "UP":
            self.ui.upside_button.setStyleSheet(normal_style)
            self.ui.front_button.setStyleSheet(disable_style)
            self.ui.downside_button.setStyleSheet(disable_style)

            self.ui.upside_button.setEnabled(False)
            self.ui.front_button.setEnabled(True)
            self.ui.downside_button.setEnabled(True)

            self.ui.upside_button.setIcon(get_icon("up"))  
            self.ui.front_button.setIcon(get_icon("center_dark"))    
            self.ui.downside_button.setIcon(get_icon("down_dark"))

            if generate:
                self.generate_maps_switch_camera_driection("UP")

        elif active_button == "front" or active_button == "FRONT":
            self.ui.upside_button.setStyleSheet(disable_style)
            self.ui.front_button.setStyleSheet(normal_style)
            self.ui.downside_button.setStyleSheet(disable_style)

            self.ui.upside_button.setEnabled(True)
            self.ui.front_button.setEnabled(False)
            self.ui.downside_button.setEnabled(True)

            self.ui.upside_button.setIcon(get_icon("up_dark"))  
            self.ui.front_button.setIcon(get_icon("center"))    
            self.ui.downside_button.setIcon(get_icon("down_dark"))

            if generate:
                self.generate_maps_switch_camera_driection("FRONT")

        elif active_button == "downside" or active_button == "DOWN":
            self.ui.upside_button.setStyleSheet(disable_style)
            self.ui.front_button.setStyleSheet(disable_style)
            self.ui.downside_button.setStyleSheet(normal_style)

            self.ui.upside_button.setEnabled(True)
            self.ui.front_button.setEnabled(True)
            self.ui.downside_button.setEnabled(False)

            self.ui.upside_button.setIcon(get_icon("up_dark"))  
            self.ui.front_button.setIcon(get_icon("center_dark"))    
            self.ui.downside_button.setIcon(get_icon("down"))

            if generate:
                self.generate_maps_switch_camera_driection("DOWN")
        self.check_anypoint_on_top()

    def check_anypoint_on_top(self):
        anypoint_position = getattr(self.worker, "anypoint_on_top", None)
        if anypoint_position is None:
            return
        # Jika anypoint tersedia dan bernilai True, jalankan
        if anypoint_position:
            self.ui.vertical_slider.setInvertedAppearance(True)
            self.ui.vertical_slider.setInvertedControls(True)
        else:
            self.ui.vertical_slider.setInvertedAppearance(False)
            self.ui.vertical_slider.setInvertedControls(False)

    def swap_layout(self):
        if not hasattr(self, 'worker') or not self.worker.isRunning():
            logger.info("Worker is not running. Start the worker before changing the mode.")
            return

        anypoint_on_top = self.worker.anypoint_on_top
        if anypoint_on_top:
            self.ui.swapable_button.setText("Swap Panorama to Anypoint")
            self.worker.change_anypoint_on_top(False)
            self.check_anypoint_on_top()
        else:
            self.ui.swapable_button.setText("Swap Anypoint to Panorama")
            self.worker.change_anypoint_on_top(True)
            self.check_anypoint_on_top()

    def rotate_original(self, index_view, rotate_degree, reset=False):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None
        if index_view <= 0:
            return None
        view = self.worker.views_config[index_view]
        alpha, beta, zoom = view["args"]
        rotation_angle = view.get("rotation_angle", 0)
        if reset:
            rotation_angle = 0
        else:
            rotation_angle += rotate_degree
        self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom, rotation_angle)

    def rotate_anypoint(self, index_view, rotate_degree, reset=False):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None
        if index_view <= 0:
            return None
        view = self.worker.views_config[index_view]
        alpha, beta, zoom = view["args"]
        rotation_angle = view.get("rotation_angle", 0)
        rotation_anypoint = view.get("rotation_angle_result_anypoint", 0)
        if reset:
            rotation_anypoint = 0
        else:
            rotation_anypoint += rotate_degree
        self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom, rotation_angle, rotation_anypoint=rotation_anypoint)

    def zoom_action(self, index_view, zoom_value, reset=False):
        worker = getattr(self, 'worker', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None
        if index_view <= 0:
            return None
        view = self.worker.views_config[index_view]
        alpha, beta, zoom = view["args"]
        rotation_angle = view.get("rotation_angle", 0)
        if reset:
            zoom = 8
        else:
            zoom += zoom_value
        if zoom < 1:
            zoom = 1
        self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom, rotation_angle)

    def closeEvent(self, event):
        """Custom close dialog with 3 buttons - Simple version"""

        if getattr(self, "_closing_in_progress", False):
            event.accept()
            return

        confirm = QMessageBox(self)
        confirm.setWindowTitle("Application Exit Confirmation")
        confirm.setText("Are you sure you want to close the application?")
        confirm.setWindowFlags(
                                    Qt.WindowType.FramelessWindowHint |
                                    Qt.WindowType.WindowStaysOnTopHint |
                                    Qt.WindowType.CustomizeWindowHint
                                )
        confirm.setStyleSheet(StyleManager.ALERT_STYLE)
        
        # Perkecil ukuran dialog
        confirm.setFixedSize(400, 200)

        confirm.setStandardButtons(QMessageBox.StandardButton.NoButton)

        btn_auto = confirm.addButton("Exit", QMessageBox.ButtonRole.YesRole)
        btn_export = confirm.addButton("Export Before Exit", QMessageBox.ButtonRole.YesRole)
        btn_no = confirm.addButton("Cancel", QMessageBox.ButtonRole.NoRole)

        btn_auto.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        btn_export.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        btn_no.setStyleSheet("""
        QPushButton {
            background-color: #8A0000;
        }
        QPushButton:hover {
            background-color: #FF4C4C;
        }
        QPushButton:pressed {
            background-color: #CC0000;
        }
        """ + StyleManager.TOOLTIP_STYLE)

        btn_auto.setToolTip("""
        <b>Auto Save and Exit</b>
        <ul style="margin: 5px; padding-left: 15px;">
        <li>Automatically save cache to default location</li>
        <li>All current settings will be preserved</li>
        <li>Quick exit without additional prompts</li>
        <li>Data will be available on next startup</li>
        </ul>
        """)

        btn_export.setToolTip("""
        <b>Export Cache and Exit</b>
        <ul style="margin: 5px; padding-left: 15px;">
        <li>Choose custom location to save your cache data</li>
        <li>Select file format and naming convention</li>
        <li>Backup your work to specific folder</li>
        <li>Ideal for sharing or archiving</li>
        </ul>
        """)

        btn_no.setToolTip("""Return to application""")

        for button in (btn_auto, btn_export, btn_no):
            button.setCursor(Qt.CursorShape.PointingHandCursor)

        has_media = (
        hasattr(self, 'worker') and
        self.worker is not None and
        getattr(self.worker, 'choose_path_frame', None) is not None and
        self.worker.choose_path_frame != ""
        )
        if not has_media:
            btn_export.hide()
        # Cara sederhana: atur alignment text di tengah dan biarkan layout default
        confirm.layout().setSpacing(10)
        confirm.layout().setContentsMargins(20, 20, 20, 20)
        confirm.exec()

        if confirm.clickedButton() == btn_no:
            logger.info("Close operation cancelled by user")
            event.ignore()
            return

        elif confirm.clickedButton() == btn_export:
            logger.info("User selected Export option")
            try:
                success = self.export_settings()
                if not success:
                    logger.warning("Export failed - preventing application close")
                    event.ignore()
                    return
                logger.info("Export completed successfully")
            except Exception as export_error:
                logger.error("Export error: %s", export_error)
                QMessageBox.warning(self, "Export Error", 
                                "Failed to export settings. Please try again.")
                event.ignore()
                return

        elif confirm.clickedButton() == btn_auto:
            logger.info("User selected Auto Save option")
            try:
                self.auto_save_settings()
                logger.info("Auto save completed successfully")
            except Exception as auto_save_error:
                logger.error("Auto save error: %s", auto_save_error)

        self._closing_in_progress = True
        
        event.accept()