import os

from PySide6.QtCore import QStandardPaths, Signal, QObject
from PySide6.QtWidgets import QFileDialog

from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager
from src.models.components.camera_model import CameraModel

from src.view.components.confirmation_dialog_view import ConfirmationDialog

import logging

logger = logging.getLogger(__name__)


class CameraController(QObject):
    pause_triggered = Signal(bool)
    resolution_changed = Signal(str)

    def __init__(self, view):
        super().__init__()
        print(view.objectName())
        self.ui = view
        self.model = CameraModel()
        self.selected_camera_parameter = None
        self.selected_device_index = None
        self.selected_device_name = None
        self.trigger_to_run()
        self._connect_signals()

    def trigger_to_run(self):
        self.ui.setup_ui()
        if self.ui.objectName() == "StartMenuView":
            self.update_form()
            self.update_camera_dropdown()
        # self.populate_camera_devices(refresh=True, first_time=True)

    def _connect_signals(self):
        """Hubungkan semua signal dari UI ke controller."""
        # Connect start camera signal
        if self.ui.objectName() == "StartMenuView":
            self.ui.device_refresh_btn.clicked.connect(lambda: self.populate_camera_devices(refresh=True))
            self.ui.media_source_combo.currentIndexChanged.connect(self.update_form)
            self.ui.open_file_btn.clicked.connect(self.on_open_file_clicked)
        else:
            self.ui.btn_pause.clicked.connect(self.on_btn_pause_clicked)

            self.ui.combo_box_resolution.currentTextChanged.connect(self.on_combo_box_resolution_changed)
        # self.ui.start_menu.start_camera_btn.clicked.connect(self.on_start_camera_clicked)

    def on_combo_box_resolution_changed(self):
        self.resolution_changed.emit(self.ui.combo_box_resolution.currentText())

    def set_combo_box_default(self, resolution):
        print(resolution)
        if resolution == "3480x2160":
            value = "Extreme"
        elif resolution == "2560x1440":
            value = "Ultra"
        elif resolution == "1920x1080":
            value = "High"
        elif resolution == "1280x720":
            value = "Medium"
        else:
            value = "Low"
        index = self.ui.combo_box_resolution.findText(value)
        print(index)
        if index != -1:  # Jika nilai ditemukan dalam daftar
            self.ui.combo_box_resolution.setCurrentIndex(index)
        else:
            self.ui.combo_box_resolution.setCurrentIndex(0)

    def on_btn_pause_clicked(self):
        self.pause_triggered.emit(True)

    def get_available_cameras(self):
        """Get the list of available cameras from the model."""
        self.model.detect_cameras()
        return [(index, name) for index, name in self.model.available_cameras]

    def get_camera_names(self):
        """Get the list of camera names from the model."""
        return self.model.get_camera_names()

    def set_selected_values(self, camera_parameter, device_index):
        """Set selected values from dialog."""
        self.selected_camera_parameter = camera_parameter
        self.selected_device_index = device_index

    def populate_camera_devices(self, refresh=False, first_time=False):
        if refresh:
            try:
                self.model.detect_cameras(force_refresh=True)
            except Exception as e:
                logger.exception("Detect cameras failed: %s", e)

        cameras = self.get_available_cameras() or []
        print(cameras)
        self.ui.device_combo.clear()
        if cameras:
            for index, name in cameras:
                print(index, name)
                self.ui.device_combo.addItem(f"{name}", index)
            if not first_time:
                ConfirmationDialog.success(self.ui, "Successfully populated camera list.")
        else:
            self.ui.device_combo.addItem("No cameras detected", -1)
            ConfirmationDialog.warning(self.ui, "No cameras detected")

    def update_camera_dropdown(self):
        """Update the dropdown with camera names."""
        camera_names = self.model.get_camera_names()
        if not camera_names:
            return
        if camera_names:
            self.ui.camera_param_combo.clear()  # Clear existing items
            self.ui.camera_param_combo.addItems(camera_names)
        else:
            self.ui.camera_param_combo.addItem("No Parameters Found")

        if self.ui.selected_source == "media":
            media_cache = self.model.cache_media_path
            media_param_cache = self.model.current_media_parameters
            self.ui.camera_param_combo.setCurrentText(media_param_cache)
            if not os.path.exists(media_cache):
                logger.warning(f"File media tidak ditemukan: {media_cache}, mengubah nilai menjadi ''.")
                self.ui.media_path_input.setText("")
                self.ui.controller.model.update_media_parameters_cache_from_json(params=media_param_cache,
                                                                                 media="")
            else:
                self.ui.media_path_input.setText(media_cache)
        elif self.ui.selected_source == "camera":
            cache_params = self.model.current_camera_parameters[1]
            self.ui.camera_param_combo.setCurrentText(cache_params)
        elif self.ui.selected_source == "camUrl":
            self.ui.camera_url_input.setText(self.model.cache_cameraurl_path)
            self.ui.camera_param_combo.setCurrentText(self.model.current_cameraurl_parameters)

    def update_form(self):
        self.ui.selected_source = self.ui.media_source_combo.currentData()
        if self.ui.selected_source == "camera":
            self.ui.show_camera_form()
        elif self.ui.selected_source == "media":
            self.ui.show_media_form()
        elif self.ui.selected_source == "camUrl":
            self.ui.show_camera_url_form()
        self.update_camera_dropdown()

    def on_open_file_clicked(self):
        # cari folder Downloads dari Qt
        download_dir = QStandardPaths.writableLocation(QStandardPaths.DownloadLocation)

        # fallback kalau Qt nggak bisa nemu (jarang, tapi jaga-jaga)
        if not download_dir:
            download_dir = os.path.join(os.path.expanduser("~"), "Downloads")

        file_path, _ = QFileDialog.getOpenFileName(
            self.ui,
            "Select Media File",
            download_dir,  # ← default folder di Downloads
            "Images & Videos (*.png *.jpg *.jpeg *.bmp *.gif *.mp4 *.avi *.mov *.mkv *.webm);"
        )
        if file_path:
            self.ui.media_path_input.setText(file_path)

    def set_style_pause_resume_button(self, status):
        if status:

            self.ui.btn_pause.setText("   Pause Record")
            self.ui.btn_pause.setIcon(get_icon("pause"))
            self.ui.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
            )
            self.ui.btn_pause.setToolTip(TooltipManager.CAM_PAUSE)
        else:
            self.ui.btn_pause.setText("   Resume Camera")
            self.ui.btn_pause.setIcon(get_icon("start"))
            self.ui.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )
            self.ui.btn_pause.setToolTip(TooltipManager.CAM_RESUME)