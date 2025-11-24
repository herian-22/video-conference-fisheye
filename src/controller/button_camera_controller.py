from PySide6.QtCore import Qt

from src.models.config import get_icon
from src.models.styles import StyleManager
from PySide6.QtWidgets import QMessageBox


class CameraButtonController:
    def __init__(self, parent):
        """
        parent: UiMainWindow (or the window that owns `ui` and `worker`)
        """
        self.parent = parent
        self.ui = parent.ui

    # ----------------------
    # Public Methods
    # ----------------------

    def toggle_start_stop(self):
        """Handle start/stop button click."""
        current_text = self.ui.btn_start_camera.text()

        if current_text == "START CAMERA":
            self._start_camera()
        else:
            self._stop_camera()

    def toggle_pause_resume(self):
        """Handle pause/play button click."""
        worker = getattr(self.parent, "worker", None)
        if not worker or not worker.isRunning():
            return

        if worker.virtual_status:
            self._pause_camera(worker)
        else:
            self._resume_camera(worker)
            self._update_ui_by_view_mode(worker.view_mode)

    # ----------------------
    # Private Helpers
    # ----------------------

    def _start_camera(self):
        parent = getattr(self, 'parent', None)
        if parent is None:
            return
        parent.show_add_device_dialog()
        self._hide_non_essential_ui()

    def _stop_camera(self):
        if getattr(self, '_is_stopping', False):
            return

        self._is_stopping = True

        try:
            parent = self.parent
            if parent is None:
                return

            confirm_dialog = QMessageBox()
            confirm_dialog.setStyleSheet(StyleManager.ALERT_STYLE)
            confirm_dialog.setWindowTitle("Confirmation")
            confirm_dialog.setText("Are you sure you want to stop the camera?")
            confirm_dialog.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
            confirm_dialog.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            confirm_dialog.setDefaultButton(QMessageBox.No)

            if confirm_dialog.exec() == QMessageBox.No:
                return

            worker = getattr(parent, "worker", None)
            if worker and worker.isRunning():
                # Hentikan perekaman jika aktif
                if getattr(worker, 'record_status', None) is not None:
                    worker.stop_recording()

                # Hentikan worker dengan signal (lebih aman untuk thread)
                worker.stop()

                # Tunggu worker selesai
                worker.wait()

                # Reset UI setelah worker benar-benar berhenti
                self._reset_ui_after_stop()

                # Bersihkan referensi worker
                worker.deleteLater()
                parent.worker = None

                # Bersihkan UI terkait
                parent.destroy_window_original_view()
                parent.hide_playback_layout()
                parent._first_load = False

        except Exception as e:
            # Opsional: log error
            print(f"Error during camera stop: {e}")
        finally:
            self._is_stopping = False

    def _pause_camera(self, worker):
        worker.virtual_status = False
        worker.save_delete_image(-1, True)
        self.ui.btn_pause_camera.setText(" PLAY CAMERA")
        self.ui.btn_pause_camera.setIcon(get_icon('start'))
        if worker.record_status == "record":
            worker.pause_recording()

    def _resume_camera(self, worker):
        worker.virtual_status = True
        worker.save_delete_image(-1, False)
        self.ui.btn_pause_camera.setText(" PAUSE CAMERA")
        self.ui.btn_pause_camera.setIcon(get_icon('pause'))

        if worker.record_status == "pause":
            worker.start_recording()

    # ----------------------
    # UI Reset Helpers
    # ----------------------

    def _hide_non_essential_ui(self):
        """Hide UI parts when starting fresh."""
        self.ui.remove_panorama_button.hide()
        self.ui.identify_camera_button.hide()
        self.ui.panorama_button.hide()
        self.ui.view_list_label.hide()
        self.parent.device_list_widget.hide()
        self.ui.limit_label.hide()
        self.ui.limit_dropdown.hide()
        self.ui.ai_tracking.hide()

    def _reset_ui_after_stop(self):
        """Reset UI elements when stopping camera."""
        self.ui.config_button.hide()
        self.ui.device_list_pages.hide()
        self.ui.limit_label.hide()
        self.ui.limit_dropdown.hide()
        self.ui.ai_tracking.hide()
        self.ui.remove_panorama_button.hide()

        self.ui.btn_start_camera.setText("START CAMERA")
        self.ui.btn_start_camera.setStyleSheet(StyleManager.BOTTOM_MENU_BUTTON_STYLE)
        self.ui.btn_start_camera.setIcon(get_icon('start'))

        self.ui.btn_pause_camera.setText(" PAUSE CAMERA")
        self.ui.btn_pause_camera.setIcon(get_icon('pause'))
        self.ui.btn_pause_camera.hide()

        self.ui.btn_start_record.setText(" START RECORD")
        self.ui.btn_start_record.setStyleSheet(StyleManager.ON_BUTTON_STYLE)
        self.ui.btn_start_record.hide()

        self.parent.hide_show_qslider(None)

        self.ui.btn_presentation.hide()
        self.ui.btn_original_mode.hide()
        self.ui.btn_discussion_mode.hide()
        self.ui.btn_global_mode.hide()
        self.ui.btn_patrol_mode.hide()

    def _update_ui_by_view_mode(self, view_mode):
        """Update UI state depending on view mode."""
        # Reset defaults
        self.ui.vertical_slider.hide()
        self.ui.horizontal_slider.hide()
        self.ui.remove_panorama_button.hide()
        self.ui.identify_camera_button.hide()
        self.ui.panorama_button.hide()
        self.ui.view_list_label.hide()
        self.parent.device_list_widget.hide()
        self.ui.limit_label.hide()
        self.ui.ai_tracking.hide()
        self.ui.limit_dropdown.hide()
        self.ui.config_button.show()
        self.parent.hide_camera_direction()

        # Mode-specific
        if view_mode is None:
            return

        if view_mode == "presentation_mode":
            self.parent.show_camera_direction()
            self.ui.view_list_label.show()
            self.parent.device_list_widget.show()
            self.parent.device_list_widget.update_device_list(1)

        elif view_mode == "discussion_mode":
            self.parent.cek_panorama_show()
            self.ui.identify_camera_button.show()
            self.ui.remove_panorama_button.show()
            self.parent.show_camera_direction()
            self.ui.panorama_button.show()
            self.ui.view_list_label.show()
            self.parent.device_list_widget.show()
            self.ui.limit_label.show()
            self.ui.limit_dropdown.show()
            self.ui.ai_tracking.show()
            self.parent.set_limit_anypoint_view()

        elif view_mode == "patrol_mode":
            self.ui.horizontal_slider.show()
            self.parent.show_camera_direction()
            self.ui.panorama_button.show()
            self.ui.view_list_label.show()
            self.parent.device_list_widget.show()
            self.parent.device_list_widget.update_device_list(1)

        else:  # fallback
            self.parent.show_camera_direction()
            self.ui.panorama_button.show()
