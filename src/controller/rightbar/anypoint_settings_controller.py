from __future__ import annotations
import logging
import os
import cv2
import numpy as np
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import QComboBox
from src.models.rightbar.anypoint_settings_model import AnypointSettingsModel
from src.models.util.moilutils import MoilUtils

logger = logging.getLogger(__name__)


class AnypointSettingsController(QObject):
    flip_horizontal_trigger = Signal(int)
    flip_vertical_trigger = Signal(int)
    reset_flip_trigger = Signal(int)

    def __init__(self, ui, anypoint_settings_model: AnypointSettingsModel | None = None):
        super().__init__()
        self.view_cfg = None
        self.views_config_all = None
        self.is_v_flipped = False
        self.is_h_flipped = False
        self.method = None
        self.not_update_maps_directly = False
        self.alpha_limit = 110
        self.maps_index = None
        self.moildev_temporary = None
        self.moildev_original = None
        self.original_frame_height = None
        self.original_frame_width = None
        self.anypoint_mode = 1
        self.moildev = None
        self.generate8K = None
        self.frame_rotation = None
        self.index = None
        self.maps = None
        self.current_frame = None
        self.rotation_frame_exc = True
        self.ui = ui
        self.settings = anypoint_settings_model or AnypointSettingsModel()
        self.settings_key = "anypoint_settings/last_view_id"
        self.view_id = None
        self.setup_combo_items_with_id()
        self.restore_combo_state()
        self.connect_signals()

    def connect_signals(self):
        try:
            cb: QComboBox = self.ui.combo_limit_anypoint
            cb.currentIndexChanged.connect(self.on_combo_changed)
            self.ui.btn_flip_horizontal.clicked.connect(self.on_btn_flip_horizontal_clicked)
            self.ui.btn_flip_vertical.clicked.connect(self.on_btn_flip_vertical_clicked)
            self.ui.btn_reset.clicked.connect(self.on_btn_reset_flip_clicked)
        except Exception as e:
            logger.error(f"Error connecting signals Panorama Settings: {e}")

    def restore_combo_state(self):
        cb: QComboBox = self.ui.combo_limit_anypoint
        saved_id = self.settings.get_value(self.settings_key, 1)
        try:
            saved_id = int(saved_id)
        except Exception:
            saved_id = 1
        self.view_id = saved_id
        idx = self.find_index_by_id(cb, saved_id)
        if idx < 0:
            idx = 0
        cb.blockSignals(True)
        cb.setCurrentIndex(idx)
        cb.blockSignals(False)

    def on_combo_changed(self, index: int):
        cb: QComboBox = self.ui.combo_limit_anypoint
        view_id = cb.itemData(index)
        if view_id is None:
            return
        self.view_id = view_id
        self.settings.set_value(self.settings_key, int(view_id))
        self.set_original_fisheye_image(
            self.current_frame,
            self.views_config_all,
            self.maps,
            self.generate8K,
            self.moildev_original,
            self.moildev_temporary
        )
        self.set_anypoint_settings(self.views_config_all)

    def find_index_by_id(self, cb: QComboBox, target_id: int) -> int:
        for i in range(cb.count()):
            if cb.itemData(i) == target_id:
                return i
        return -1

    def setup_combo_items_with_id(self):
        cb: QComboBox = self.ui.combo_limit_anypoint
        cb.blockSignals(True)
        cb.clear()
        for view_id in range(1, 10):
            cb.addItem(f"View {view_id}", view_id)
        cb.blockSignals(False)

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

    def get_view_cfg(self, views_config, index: int) -> dict:
        """Ambil config view by index (bisa list / dict-int / dict-string)."""
        if views_config is None:
            raise KeyError(index)

        # list/tuple
        if isinstance(views_config, (list, tuple)):
            return views_config[index]

        # dict container (key int / string)
        if isinstance(views_config, dict):
            cfg = views_config.get(index)
            if cfg is None:
                cfg = views_config.get(str(index))
            if cfg is None:
                raise KeyError(index)
            return cfg

        raise TypeError(f"Unsupported views_config type: {type(views_config)}")

    def update_rotation_frame(self, frame, rotation_angle):
        if self.rotation_frame_exc:
            if rotation_angle != 0:
                self.frame_rotation = MoilUtils.rotate_image(frame.copy(), rotation_angle)
            else:
                self.frame_rotation = frame.copy()

    def set_original_fisheye_image(self, frame, views_config: dict, maps, generate_resolution, moildev, moildev_tmp):
        if self.view_id is None:
            self.view_id = 1

        self.maps_index = int(self.view_id) - 1
        self.index = int(self.view_id)
        self.current_frame = frame
        self.maps = maps
        self.views_config_all = views_config  # simpan container
        self.generate8K = generate_resolution
        self.moildev_original = moildev
        self.moildev_temporary = moildev_tmp

        # pilih moildev
        if self.generate8K and len(self.generate8K) > self.index and self.generate8K[self.index]:
            self.moildev = self.moildev_original
        else:
            self.moildev = self.moildev_temporary

        if self.current_frame is None:
            logger.error("Frame belum tersedia")
            return

        if self.maps is None or len(self.maps) <= self.maps_index:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return

        # ambil cfg view yang benar
        try:
            cfg = self.get_view_cfg(self.views_config_all, self.index)
        except Exception:
            logger.exception(f"view_config tidak ditemukan untuk index={self.index}")
            return

        rotation_angle = float(cfg.get("rotation_angle", 0.0) or 0.0)
        pause_view = bool(cfg.get("pause_view", False))

        map_x_data, map_y_data = self.maps[self.maps_index]
        if map_x_data is None or map_y_data is None:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return

        self.update_rotation_frame(frame, rotation_angle)

        args = cfg.get("args", []) or []
        alpha = float(args[0]) if len(args) > 0 else 0.0
        beta = float(args[1]) if len(args) > 1 else 0.0
        zoom = float(args[2]) if len(args) > 2 else 5.0

        x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)

        frame_with_polygon = MoilUtils.draw_polygon(
            self.frame_rotation, map_x_data, map_y_data, is_fov=False, center_x=x, center_y=y
        )
        frame_with_polygon = MoilUtils.draw_center_point_original(frame_with_polygon, self.moildev.icx,
                                                                  self.moildev.icy)

        original_frame_width = frame_with_polygon.shape[1]
        original_frame_height = frame_with_polygon.shape[0]

        target_width = max(1, self.ui.thumbnail_anypoint.width())
        target_height = max(1, self.ui.thumbnail_anypoint.height())

        new_width, new_height = self.calculate_new_size(
            original_frame_width, original_frame_height, target_width, target_height
        )

        resized_frame = cv2.resize(frame_with_polygon, (new_width, new_height), interpolation=cv2.INTER_AREA)

        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width

        image = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(image)

        self.ui.thumbnail_anypoint.setFixedSize(target_width, target_height)
        scaled_pixmap = pixmap.scaled(target_width, target_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.ui.thumbnail_anypoint.setPixmap(scaled_pixmap)

    def set_anypoint_settings(self, views_config):
        try:
            self.not_update_maps_directly = True
            self.index = int(self.view_id)

            self.views_config_all = views_config  # simpan container
            cfg = self.get_view_cfg(self.views_config_all, self.index)
            self.view_cfg = cfg  # simpan cfg view aktif

            method_raw = str(cfg.get("method", ""))
            self.anypoint_mode = 1 if "maps_anypoint_mode1" in method_raw else 2

            args = cfg.get("args", []) or []
            crop = cfg.get("crop_value", []) or []
            pointer = cfg.get("pointer", []) or []

            alpha = float(args[0]) if len(args) > 0 else 0.0
            beta = float(args[1]) if len(args) > 1 else 0.0
            zoom = float(args[2]) if len(args) > 2 else 5.0

            crop_top = float(crop[0]) if len(crop) > 0 else 0.0
            crop_bottom = float(crop[1]) if len(crop) > 1 else 0.0
            crop_right = float(crop[2]) if len(crop) > 2 else 0.0
            crop_left = float(crop[3]) if len(crop) > 3 else 0.0

            rotate_original = float(cfg.get("rotation_angle", 0.0) or 0.0)
            rotate_anypoint = float(cfg.get("rotation_angle_result_anypoint", 0.0) or 0.0)

            x = float(pointer[0]) if len(pointer) > 0 else 0.0
            y = float(pointer[1]) if len(pointer) > 1 else 0.0
            if x == 0.0 or y == 0.0:
                x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)

            spin_box = self.ui.anypoint_spin

            values_to_set = {
                "x": x, "y": y,
                "alpha": alpha, "beta": beta, "zoom": zoom,
                "crop_top": crop_top, "crop_bottom": crop_bottom,
                "crop_right": crop_right, "crop_left": crop_left,
                "rotate_anypoint": rotate_anypoint,
                "rotate_original": rotate_original,
            }

            for key, val in values_to_set.items():
                sp = spin_box.get(key)
                if sp is None:
                    continue
                sp.blockSignals(True)
                sp.setValue(val)
                sp.blockSignals(False)

            self.rotation_frame_exc = True
            self.not_update_maps_directly = False

            self.update_crop_labels_from_config(self.views_config_all)

        except Exception as e:
            logger.exception(f"Error set_anypoint_settings: views_config.json tidak valid. Detail: {e}")
            self.not_update_maps_directly = False

    def update_crop_labels_from_config(self, views_config):
        self.index = int(self.view_id)

        cfg = self.get_view_cfg(views_config, self.index)

        horizontal_flip = bool(cfg.get("horizontal_flip", False))
        vertical_flip = bool(cfg.get("vertical_flip", False))

        self.is_h_flipped = horizontal_flip
        self.is_v_flipped = vertical_flip

        labels = self.ui.anypoint_label

        if "crop_left" in labels:
            labels["crop_left"].setText("crop right" if horizontal_flip else "crop left")
        if "crop_right" in labels:
            labels["crop_right"].setText("crop left" if horizontal_flip else "crop right")

        if "crop_top" in labels:
            labels["crop_top"].setText("crop bottom" if vertical_flip else "crop top")
        if "crop_bottom" in labels:
            labels["crop_bottom"].setText("crop top" if vertical_flip else "crop bottom")

    def on_btn_flip_horizontal_clicked(self):
        self.flip_horizontal_trigger.emit(self.index)

    def on_btn_flip_vertical_clicked(self):
        self.flip_vertical_trigger.emit(self.index)

    def on_btn_reset_flip_clicked(self):
        self.reset_flip_trigger.emit(self.index)
