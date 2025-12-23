import logging

import cv2
from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QImage, QPixmap, Qt

from src.models.util.moilutils import MoilUtils

logger = logging.getLogger(__name__)


class PanoramaSettingController(QObject):
    flip_horizontal_trigger = Signal(int)
    flip_vertical_trigger = Signal(int)
    reset_flip_trigger = Signal(int)

    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self.views_config = None
        self._connect_signals()

    def _connect_signals(self):
        self.ui.btn_flip_horizontal.clicked.connect(self.on_btn_flip_horizontal_clicked)
        self.ui.btn_flip_vertical.clicked.connect(self.on_btn_flip_vertical_clicked)
        self.ui.btn_reset_flip.clicked.connect(self.on_btn_reset_flip_clicked)

    def on_btn_flip_horizontal_clicked(self):
        self.flip_horizontal_trigger.emit(0)

    def on_btn_flip_vertical_clicked(self):
        self.flip_vertical_trigger.emit(0)

    def on_btn_reset_flip_clicked(self):
        self.reset_flip_trigger.emit(0)

    def calculate_new_size(self, original_width, original_height, target_width, target_height):
        aspect_ratio = original_width / original_height
        target_aspect_ratio = target_width / target_height

        if aspect_ratio > target_aspect_ratio:
            new_width = target_width
            new_height = int(target_width / aspect_ratio)
        else:
            new_height = target_height
            new_width = int(target_height * aspect_ratio)

        return new_width, new_height

    def set_original_panorama_image(self, frame, maps_pano):
        map_x, map_y = maps_pano
        frame = MoilUtils.draw_polygon(frame.copy(), map_x, map_y)

        original_frame_width = frame.shape[1]
        original_frame_height = frame.shape[0]

        target_width = max(1, self.ui.thumbnail_panorama.width())
        target_height = max(1, self.ui.thumbnail_panorama.height())


        new_width, new_height = self.calculate_new_size(original_frame_width,
                                                        original_frame_height,
                                                        target_width,
                                                        target_height)

        resized_frame = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_AREA)

        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width

        image = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(image)
        self.ui.thumbnail_panorama.setFixedSize(target_width, target_height)
        scaled_pixmap = pixmap.scaled(target_width, target_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.ui.thumbnail_panorama.setPixmap(scaled_pixmap)

    def set_panorama_settings(self, views_config):
        # ---------- safe get ----------
        args = views_config.get("args", [])
        crop = views_config.get("crop_value", [])

        alpha_max = float(args[0]) if len(args) > 0 else 0.0
        alpha = float(args[1]) if len(args) > 1 else 0.0
        beta = float(args[2]) if len(args) > 2 else 0.0

        crop_top = float(crop[0]) if len(crop) > 0 else 0.0
        crop_bottom = float(crop[1]) if len(crop) > 1 else 0.0
        crop_right = float(crop[2]) if len(crop) > 2 else 0.0
        crop_left = float(crop[3]) if len(crop) > 3 else 0.0

        # ---------- set to UI ----------
        spin_box = self.ui.pano_spin
        for key, value in {
            "alpha_max": alpha_max,
            "alpha": alpha,
            "beta": beta,
            "crop_top": crop_top,
            "crop_bottom": crop_bottom,
            "crop_right": crop_right,
            "crop_left": crop_left,
        }.items():
            if key in spin_box:
                spin_box[key].blockSignals(True)
                spin_box[key].setValue(value)
                spin_box[key].blockSignals(False)

