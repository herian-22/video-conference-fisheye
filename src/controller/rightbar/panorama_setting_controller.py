import logging
import time
import cv2
from functools import partial
from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtGui import QImage, QPixmap, Qt
from src.models.main_model import MainModel
from src.models.util.moilutils import MoilUtils

logger = logging.getLogger(__name__)


class PanoramaSettingController(QObject):
    flip_horizontal_trigger = Signal(int)
    flip_vertical_trigger = Signal(int)
    reset_flip_trigger = Signal(int)
    pano_params_changed = Signal(dict)

    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self.spin_box = self.ui.pano_spin
        self.model = MainModel()
        self.views_config = None
        self.is_h_flipped = False
        self.is_v_flipped = False
        self._emit_timer = QTimer(self)
        self._emit_timer.setSingleShot(True)
        self._emit_timer.timeout.connect(self._emit_all_params)
        self._connect_signals()

    def _connect_signals(self):
        """Connecting View signals to Controller handlers and Model to View."""
        try:
            self.ui.btn_flip_horizontal.clicked.connect(self.on_btn_flip_horizontal_clicked)
            self.ui.btn_flip_vertical.clicked.connect(self.on_btn_flip_vertical_clicked)
            self.ui.btn_reset_flip.clicked.connect(self.on_btn_reset_flip_clicked)
            for key, spin in self.ui.pano_spin.items():
                spin.valueChanged.connect(self.on_pano_spin_changed)
        except Exception as e:
            logger.error(f"Error connecting signals Panorama Settings: {e}")

    def on_btn_flip_horizontal_clicked(self):
        self.flip_horizontal_trigger.emit(0)

    def on_btn_flip_vertical_clicked(self):
        self.flip_vertical_trigger.emit(0)

    def on_btn_reset_flip_clicked(self):
        self.reset_flip_trigger.emit(0)

    def on_pano_spin_changed(self):
        self._emit_timer.start(150)

    def _emit_all_params(self):
        payload = {k: float(sp.value()) for k, sp in self.ui.pano_spin.items()}
        self.pano_params_changed.emit(payload)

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

    def set_panorama_settings(self, views_config: dict):
        """
        views_config minimal:
        {
          "args": [alpha_max, alpha, beta],
          "crop_value": [top, bottom, right, left],
          "horizontal_flip": bool,
          "vertical_flip": bool
        }
        """
        self.views_config = views_config

        args = views_config.get("args", [])
        crop = views_config.get("crop_value", [])

        alpha_max = float(args[0]) if len(args) > 0 else 0.0
        alpha     = float(args[1]) if len(args) > 1 else 0.0
        beta      = float(args[2]) if len(args) > 2 else 0.0

        crop_top    = float(crop[0]) if len(crop) > 0 else 0.0
        crop_bottom = float(crop[1]) if len(crop) > 1 else 0.0
        crop_right  = float(crop[2]) if len(crop) > 2 else 0.0
        crop_left   = float(crop[3]) if len(crop) > 3 else 0.0

        spin_box = self.ui.pano_spin

        values_to_set = {
            "alpha_max": alpha_max,
            "alpha": alpha,
            "beta": beta,
            "crop_top": crop_top,
            "crop_bottom": crop_bottom,
            "crop_right": crop_right,
            "crop_left": crop_left,
        }

        for key, val in values_to_set.items():
            if key in spin_box:
                sp = spin_box[key]
                sp.blockSignals(True)
                sp.setValue(val)
                sp.blockSignals(False)

        self.update_crop_labels_from_config(views_config)

    def update_crop_labels_from_config(self, views_config: dict):
        horizontal_flip = bool(views_config.get("horizontal_flip", False))
        vertical_flip = bool(views_config.get("vertical_flip", False))

        self.is_h_flipped = horizontal_flip
        self.is_v_flipped = vertical_flip

        labels = self.ui.pano_label

        # horizontal swap label text
        if "crop_left" in labels:
            labels["crop_left"].setText("crop right" if horizontal_flip else "crop left")
        if "crop_right" in labels:
            labels["crop_right"].setText("crop left" if horizontal_flip else "crop right")

        # vertical swap label text
        if "crop_top" in labels:
            labels["crop_top"].setText("crop bottom" if vertical_flip else "crop top")
        if "crop_bottom" in labels:
            labels["crop_bottom"].setText("crop top" if vertical_flip else "crop bottom")


