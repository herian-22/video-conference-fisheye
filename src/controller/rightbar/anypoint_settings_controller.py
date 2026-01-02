from __future__ import annotations
import logging
import cv2
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import QComboBox, QDoubleSpinBox
from src.models.rightbar.anypoint_settings_model import AnypointSettingsModel
from src.models.util.moilutils import MoilUtils
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager

logger = logging.getLogger(__name__)


class AnypointSettingsController(QObject):
    flip_horizontal_trigger = Signal(int)
    flip_vertical_trigger = Signal(int)
    reset_flip_trigger = Signal(int)
    anypoint_params_changed = Signal(int, dict)
    combo_view_changed = Signal(int)
    change_mode_anypoint = Signal(int, str)
    label_config_trigger = Signal(int, str, int, str)

    def __init__(self, ui, anypoint_settings_model: AnypointSettingsModel | None = None):
        super().__init__()
        self._beta_backup = None
        self._alpha_backup = None
        self._y_backup = None
        self._x_backup = None
        self._previewing = None
        self.pause_emit_parameter = False
        self.original_frame_width = None
        self.original_frame_height = None
        self.view_cfg = None
        self.views_config_all = None
        self.is_v_flipped = False
        self.is_h_flipped = False
        self.method = None
        self.not_update_maps_directly = False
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
        self.last_anypoint_changed_key = None
        self.anypoint_spin_configured = False
        self.connect_signals()
        self.configure_anypoint_spinboxes()

    def connect_signals(self):
        try:
            cb: QComboBox = self.ui.combo_limit_anypoint
            cb.currentIndexChanged.connect(self.on_combo_changed)
            self.ui.btn_flip_horizontal.clicked.connect(self.on_btn_flip_horizontal_clicked)
            self.ui.btn_flip_vertical.clicked.connect(self.on_btn_flip_vertical_clicked)
            self.ui.btn_reset.clicked.connect(self.on_btn_reset_flip_clicked)
            for key, spin in self.ui.anypoint_spin.items():
                spin.valueChanged.connect(lambda _v, k=key: self.on_anypoint_spin_changed(k))

            self.ui.thumbnail_original_fisheye.scrolledUp.connect(self.on_scroll_up)
            self.ui.thumbnail_original_fisheye.scrolledDown.connect(self.on_scroll_down)
            self.ui.thumbnail_original_fisheye.clicked.connect(self.handle_click_on_video)
            self.ui.thumbnail_original_fisheye.mouseMoved.connect(self.handle_mouse_move)
            self.ui.thumbnail_original_fisheye.dragging.connect(self.on_dragging)
            self.ui.thumbnail_original_fisheye.mouseLeft.connect(self.reset_preview_inputs)
            self.ui.btn_mode_car.clicked.connect(lambda: self.on_change_mode("maps_anypoint_mode1"))
            self.ui.btn_mode_tube.clicked.connect(lambda: self.on_change_mode("maps_anypoint_mode2"))

            self.ui.btn_front.setObjectName("center_button")
            self.ui.btn_front.clicked.connect(self.onclick_anypoint_navigator)
            self.ui.btn_up.setObjectName("up_button")
            self.ui.btn_up.clicked.connect(self.onclick_anypoint_navigator)
            self.ui.btn_down.setObjectName("down_button")
            self.ui.btn_down.clicked.connect(self.onclick_anypoint_navigator)
            self.ui.btn_left.setObjectName("left_button")
            self.ui.btn_left.clicked.connect(self.onclick_anypoint_navigator)
            self.ui.btn_right.setObjectName("right_button")
            self.ui.btn_right.clicked.connect(self.onclick_anypoint_navigator)

            self.ui.save_btn.clicked.connect(self.on_btn_save_label_clicked)

        except Exception as e:
            logger.error(f"Error connecting signals Panorama Settings: {e}")

    def handle_click_on_video(self, x, y):
        """Mengonversi koordinat klik dari QLabel ke resolusi asli frame sebelum resize, hanya jika klik berada dalam gambar."""
        if self.current_frame is None:
            logger.warning("Frame belum tersedia!")
            return

        if self.original_frame_width == 0 or self.original_frame_height == 0:
            # logger.info("Ukuran asli frame tidak diketahui!")
            return

        if x < self.x_offset or x > self.x_offset + self.displayed_width_original or \
                y < self.y_offset or y > self.y_offset + self.displayed_width_original:
            return

        # Hitung rasio skala antara ukuran tampilan dan ukuran asli frame
        scale_x = self.original_frame_width / self.displayed_width_original
        scale_y = self.original_frame_height / self.displayed_height_original

        # Konversi koordinat klik ke pixel asli dalam video
        real_x = int((x - self.x_offset) * scale_x)
        real_y = int((y - self.y_offset) * scale_y)

        if self.views_config_all is None or not (0 <= self.index < len(self.views_config_all)):
            logger.error(f"Error: Konfigurasi view dengan index {self.index} tidak ditemukan.")
            return
        alpha, beta = self.moildev.get_alpha_beta(real_x, real_y, self.anypoint_mode)
        logger.info(f"Klik pada QLabel: Alpha={alpha}, Beta={beta}")

        if alpha is not None and beta is not None and alpha <= 110 and beta <= 359:
            self.ui.anypoint_spin['x'].setValue(real_x)
            self.ui.anypoint_spin['y'].setValue(real_y)
            self.ui.anypoint_spin['alpha'].setValue(alpha)
            self.ui.anypoint_spin['beta'].setValue(beta)
            self._x_backup = real_x
            self._y_backup = real_y
            self._alpha_backup = alpha
            self._beta_backup = beta
            self.pause_emit_parameter = False
            self._previewing = False
            self.emit_all_params()

    def handle_mouse_move(self, x, y):

        if self.current_frame is None:
            return

        if self.original_frame_width == 0 or self.original_frame_height == 0:
            return

        if x < self.x_offset or x > self.x_offset + self.displayed_width_original or \
                y < self.y_offset or y > self.y_offset + self.displayed_height_original:
            return

        scale_x = self.original_frame_width / self.displayed_width_original
        scale_y = self.original_frame_height / self.displayed_height_original

        real_x = int((x - self.x_offset) * scale_x)
        real_y = int((y - self.y_offset) * scale_y)

        alpha_beta = self.moildev.get_alpha_beta(real_x, real_y, self.anypoint_mode)
        if not alpha_beta or alpha_beta[0] is None or alpha_beta[1] is None or alpha_beta[0] > 110 or \
                alpha_beta[1] > 359:
            return
        alpha, beta = alpha_beta

        # backup hanya sekali
        if not hasattr(self, "_previewing") or not self._previewing:
            self._x_backup = self.ui.anypoint_spin['x'].value()
            self._y_backup = self.ui.anypoint_spin['y'].value()
            self._alpha_backup = self.ui.anypoint_spin['alpha'].value()
            self._beta_backup = self.ui.anypoint_spin['beta'].value()
            self._previewing = True

        self.pause_emit_parameter = True
        # preview
        self.ui.anypoint_spin['x'].setValue(float(real_x))
        self.ui.anypoint_spin['y'].setValue(float(real_y))
        self.ui.anypoint_spin['alpha'].setValue(float(alpha))
        self.ui.anypoint_spin['beta'].setValue(float(beta))

    def reset_preview_inputs(self):
        if hasattr(self, "_previewing") and self._previewing:
            self.ui.anypoint_spin['x'].setValue(self._x_backup)
            self.ui.anypoint_spin['y'].setValue(self._y_backup)
            self.ui.anypoint_spin['alpha'].setValue(self._alpha_backup)
            self.ui.anypoint_spin['beta'].setValue(self._beta_backup)
            self._previewing = False
            self.pause_emit_parameter = False

    def on_dragging(self, x, y):
        if self.current_frame is None:
            return
        if not (self.original_frame_width and self.original_frame_height):
            return
        if self.displayed_width_original <= 0 or self.displayed_height_original <= 0:
            return

        inside_x = self.x_offset <= x < self.x_offset + self.displayed_width_original
        inside_y = self.y_offset <= y < self.y_offset + self.displayed_height_original
        if not (inside_x and inside_y):
            return

        # Map label coords -> image coords
        scale_x = self.original_frame_width / self.displayed_width_original
        scale_y = self.original_frame_height / self.displayed_height_original
        real_x = int((x - self.x_offset) * scale_x)
        real_y = int((y - self.y_offset) * scale_y)

        try:
            alpha, beta = self.moildev.get_alpha_beta(real_x, real_y, self.anypoint_mode)
            if alpha is None or beta is None or alpha > 110 or beta > 359:
                return
        except Exception as e:
            logger.exception("get_alpha_beta failed: %s", e)
            return
        self.pause_emit_parameter = True
        try:
            widgets_ok = all(w is not None for w in (
                self.ui.anypoint_spin['x'], self.ui.anypoint_spin['y'], self.ui.anypoint_spin['alpha'], self.ui.anypoint_spin['beta']
            ))
            if (alpha is not None) or (beta is not None) and widgets_ok:
                self.ui.anypoint_spin['x'].setValue(real_x)
                self.ui.anypoint_spin['y'].setValue(real_y)
                self.ui.anypoint_spin['alpha'].setValue(alpha)
                self.ui.anypoint_spin['beta'].setValue(beta)
        except Exception as e:
            logger.exception("Updating fields failed: %s", e)
            return
        self.pause_emit_parameter = False
        # Backups
        self._x_backup, self._y_backup = real_x, real_y
        self._alpha_backup, self._beta_backup = alpha, beta
        self.emit_all_params()

    def on_scroll_up(self):
        self.pause_emit_parameter = True
        self.ui.anypoint_spin['x'].setValue(self._x_backup)
        self.ui.anypoint_spin['y'].setValue(self._y_backup)
        self.ui.anypoint_spin['alpha'].setValue(self._alpha_backup)
        self.ui.anypoint_spin['beta'].setValue(self._beta_backup)
        zoom = self.ui.anypoint_spin["zoom"].value()
        self.ui.anypoint_spin["zoom"].setValue(zoom+1)
        self.pause_emit_parameter = False
        self.emit_all_params()

    def on_scroll_down(self):
        self.pause_emit_parameter = True
        self.ui.anypoint_spin['x'].setValue(self._x_backup)
        self.ui.anypoint_spin['y'].setValue(self._y_backup)
        self.ui.anypoint_spin['alpha'].setValue(self._alpha_backup)
        self.ui.anypoint_spin['beta'].setValue(self._beta_backup)
        zoom = self.ui.anypoint_spin["zoom"].value()
        self.ui.anypoint_spin["zoom"].setValue(zoom-1)
        self.pause_emit_parameter = False
        self.emit_all_params()

    def configure_anypoint_spinboxes(self):
        """
        Configuring a spinbox range via the controller:
        The View creates the widget, the Controller sets the behavior/constraints.
        """
        if self.anypoint_spin_configured:
            return

        spin_map = getattr(self.ui, "anypoint_spin", None)
        if not isinstance(spin_map, dict):
            return

        rules = {
            # key: (min, max, decimals, step)
            "x": (-8000.0, 8000.0, 2, 1),
            "y": (-8000.0, 8000.0, 2, 1),
            "alpha": (-110.0, 110.0, 2, 1),
            "beta": (-360.0, 360.0, 2, 1),
            "zoom": (0.0, 300, 2, 0.5),
        }

        for key, rule in rules.items():
            sp = spin_map.get(key)
            if not isinstance(sp, QDoubleSpinBox):
                continue

            mn, mx, decimals, step = rule
            sp.blockSignals(True)
            sp.setDecimals(decimals)
            sp.setSingleStep(step)
            sp.setRange(mn, mx)
            sp.blockSignals(False)

        self.anypoint_spin_configured = True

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
        self.set_anypoint_settings(self.views_config_all)
        self.set_original_fisheye_image(
            self.current_frame,
            self.views_config_all,
            self.maps,
            self.generate8K,
            self.moildev_original,
            self.moildev_temporary
        )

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

        args = cfg.get("args", []) or []
        alpha = float(args[0]) if len(args) > 0 else 0.0
        beta = float(args[1]) if len(args) > 1 else 0.0
        rotation_angle = float(cfg.get("rotation_angle", 0.0) or 0.0)
        self.update_rotation_frame(self.current_frame, rotation_angle)
        x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)
        # pause_view = bool(cfg.get("pause_view", False))

        map_x_data, map_y_data = self.maps[self.maps_index]
        if map_x_data is None or map_y_data is None:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return

        frame_with_polygon = MoilUtils.draw_polygon(
            self.frame_rotation, map_x_data, map_y_data, is_fov=False, center_x=x, center_y=y
        )
        frame_with_polygon = MoilUtils.draw_center_point_original(frame_with_polygon, self.moildev.icx,
                                                                  self.moildev.icy)

        self.original_frame_width = frame_with_polygon.shape[1]
        self.original_frame_height = frame_with_polygon.shape[0]

        target_width = max(1, self.ui.thumbnail_original_fisheye.width())
        target_height = max(1, self.ui.thumbnail_original_fisheye.height())

        new_width, new_height = self.calculate_new_size(
            self.original_frame_width, self.original_frame_height, target_width, target_height
        )

        resized_frame = cv2.resize(frame_with_polygon, (new_width, new_height), interpolation=cv2.INTER_AREA)

        self.displayed_width_original = new_width
        self.displayed_height_original = new_height
        self.x_offset = (target_width - new_width) // 2
        self.y_offset = (target_height - new_height) // 2

        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width

        image = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(image)

        scaled_pixmap = pixmap.scaled(target_width, target_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.ui.thumbnail_original_fisheye.setPixmap(scaled_pixmap)

    def set_anypoint_settings(self, views_config):
        try:
            self.not_update_maps_directly = True
            self.index = int(self.view_id)

            self.views_config_all = views_config  # simpan container
            cfg = self.get_view_cfg(self.views_config_all, self.index)
            self.view_cfg = cfg  # simpan cfg view aktif

            method_raw = str(cfg.get("method", ""))
            self.anypoint_mode = 1 if "maps_anypoint_mode1" in method_raw else 2
            if self.anypoint_mode == 1:
                self.set_anypoint_mode("maps_anypoint_mode1")
            else:
                self.set_anypoint_mode("maps_anypoint_mode2")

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
            self.set_label_view_config()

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

    def set_label_view_config(self):
        config = self.get_view_cfg(self.views_config_all, self.index)
        label, font_size, position = config["label"]
        self.ui.name_input.setText(label)
        self.ui.font_size_input.setValue(int(font_size))
        self.ui.position_combo.setCurrentText(str(position))

    def on_btn_save_label_clicked(self):
        label = self.ui.name_input.text()
        font_size = self.ui.font_size_input.value()
        position = self.ui.position_combo.currentText()
        self.label_config_trigger.emit(self.index, label, font_size, position)

    def on_btn_flip_horizontal_clicked(self):
        self.flip_horizontal_trigger.emit(self.index)

    def on_btn_flip_vertical_clicked(self):
        self.flip_vertical_trigger.emit(self.index)

    def on_btn_reset_flip_clicked(self):
        self.reset_flip_trigger.emit(self.index)

    def on_anypoint_spin_changed(self, key: str):
        self.last_anypoint_changed_key = key
        self.emit_all_params()

    def emit_all_params(self):
        if not self.pause_emit_parameter:
            if self.last_anypoint_changed_key in ['x', 'y']:
                self.pause_emit_parameter = True
                x = int(self.ui.anypoint_spin["x"].value())
                y = int(self.ui.anypoint_spin["y"].value())
                alpha, beta = self.moildev.get_alpha_beta(x, y, self.anypoint_mode)
                self.ui.anypoint_spin['alpha'].setValue(alpha)
                self.ui.anypoint_spin['beta'].setValue(beta)
                self.pause_emit_parameter = False
                self.last_anypoint_changed_key = None
                self.emit_all_params()
                return

            if self.last_anypoint_changed_key in ['alpha', 'beta']:
                self.pause_emit_parameter = True
                alpha = self.ui.anypoint_spin["alpha"].value()
                beta = self.ui.anypoint_spin["beta"].value()
                x, y = self.moildev.get_coordinate_from_alpha_beta(int( alpha), int(beta), self.anypoint_mode)
                self.ui.anypoint_spin['x'].setValue(x)
                self.ui.anypoint_spin['y'].setValue(y)
                self.pause_emit_parameter = False
                self.last_anypoint_changed_key = None
                self.emit_all_params()
                return

            self.apply_crop_constraints(self.last_anypoint_changed_key)

            payload = {k: float(sp.value()) for k, sp in self.ui.anypoint_spin.items()}

            # pastikan index valid
            idx = int(self.view_id) if self.view_id is not None else 1
            self.anypoint_params_changed.emit(idx, payload)

    def apply_crop_constraints(self, changed_key: str | None):
        spin = self.ui.anypoint_spin

        top_sp = spin.get("crop_top")
        btm_sp = spin.get("crop_bottom")
        right_sp = spin.get("crop_right")
        left_sp = spin.get("crop_left")
        if not all([top_sp, btm_sp, right_sp, left_sp]):
            return

        LIMIT = 70.0

        def set_silent(sp, v: float):
            sp.blockSignals(True)
            sp.setValue(v)
            sp.blockSignals(False)

        # ---- Read current values ----
        top = float(top_sp.value())
        btm = float(btm_sp.value())
        right = float(right_sp.value())
        left = float(left_sp.value())

        if top < 0.0:
            top = 0.0
            set_silent(top_sp, top)

        if btm < 0.0:
            btm = 0.0
            set_silent(btm_sp, btm)

        if right < 0.0:
            right = 0.0
            set_silent(right_sp, right)

        if left < 0.0:
            left = 0.0
            set_silent(left_sp, left)

        # ---- Enforce vertical: top + bottom <= LIMIT ----
        total_v = top + btm
        if total_v > LIMIT:
            if changed_key == "crop_top":
                max_allowed_btm = max(0.0, LIMIT - top)
                btm = max_allowed_btm
                set_silent(btm_sp, btm)
            elif changed_key == "crop_bottom":
                max_allowed_top = max(0.0, LIMIT - btm)
                top = max_allowed_top
                set_silent(top_sp, top)
            else:
                max_allowed_btm = max(0.0, LIMIT - top)
                btm = max_allowed_btm
                set_silent(btm_sp, btm)

        # ---- Enforce horizontal: right + left <= LIMIT ----
        total_h = right + left
        if total_h > LIMIT:
            if changed_key == "crop_right":
                max_allowed_left = max(0.0, LIMIT - right)
                left = max_allowed_left
                set_silent(left_sp, left)
            elif changed_key == "crop_left":
                max_allowed_right = max(0.0, LIMIT - left)
                right = max_allowed_right
                set_silent(right_sp, right)
            else:
                max_allowed_left = max(0.0, LIMIT - right)
                left = max_allowed_left
                set_silent(left_sp, left)

    def on_change_mode(self, mode):
        self.change_mode_anypoint.emit(self.view_id, mode)
        self.set_anypoint_mode(mode)
        x = int(self.ui.anypoint_spin["x"].value())
        y = int(self.ui.anypoint_spin["y"].value())
        alpha, beta = self.moildev.get_alpha_beta(x, y, self.anypoint_mode)
        self.pause_emit_parameter = True
        self.ui.anypoint_spin['alpha'].setValue(alpha)
        self.ui.anypoint_spin['beta'].setValue(beta)
        self.pause_emit_parameter = False
        self.emit_all_params()

    def set_anypoint_mode(self, value):
        self.pause_emit_parameter = True
        if value == "maps_anypoint_mode1":
            self.ui.btn_mode_car.setStyleSheet(
                StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )
            self.ui.btn_mode_tube.setStyleSheet(
                StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
            )
            self.ui.anypoint_label['alpha'].setText("Alpha")
            self.ui.anypoint_label['alpha'].setToolTip(TooltipManager.PARAM_ALPHA)
            self.ui.anypoint_spin['alpha'].setToolTip(TooltipManager.PARAM_ALPHA)
            self.ui.anypoint_label['beta'].setText("Beta")
            self.ui.anypoint_label['beta'].setToolTip(TooltipManager.PARAM_BETA)
            self.ui.anypoint_spin['beta'].setToolTip(TooltipManager.PARAM_BETA)
            self.ui.anypoint_spin['alpha'].setRange(0, 110)
            self.ui.anypoint_spin['beta'].setRange(-359, 359)
            self.anypoint_mode = 1
        else:
            self.ui.btn_mode_car.setStyleSheet(
                StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
            )
            self.ui.btn_mode_tube.setStyleSheet(
                StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )
            self.ui.anypoint_label['alpha'].setText("Pitch")
            self.ui.anypoint_label['alpha'].setToolTip(TooltipManager.PARAM_PITCH)
            self.ui.anypoint_spin['alpha'].setToolTip(TooltipManager.PARAM_PITCH)
            self.ui.anypoint_label['beta'].setText("Yaw")
            self.ui.anypoint_label['beta'].setToolTip(TooltipManager.PARAM_YAW)
            self.ui.anypoint_spin['beta'].setToolTip(TooltipManager.PARAM_YAW)
            self.ui.anypoint_spin['alpha'].setRange(-110, 110)
            self.ui.anypoint_spin['beta'].setRange(-110, 110)
            self.anypoint_mode = 2

        self.pause_emit_parameter = False

    def update_limit_views(self, limit: int):
        cb: QComboBox = self.ui.combo_limit_anypoint
        current_id = self.view_id

        # Simpan data untuk semua view (1-9)
        all_items_data = []
        for i in range(1, 10):
            all_items_data.append((f"View {i}", i))

        # Tampilkan hanya view sesuai limit
        cb.blockSignals(True)
        cb.clear()

        # Tambahkan item sesuai limit
        for i in range(1, limit + 1):
            cb.addItem(f"View {i}", i)

        # Jika view_id saat ini masih dalam range, pertahankan
        if current_id is not None and 1 <= current_id <= limit:
            idx = self.find_index_by_id(cb, current_id)
            if idx >= 0:
                cb.setCurrentIndex(idx)
        else:
            # Jika view_id di luar range, set ke view pertama
            cb.setCurrentIndex(0)
            if cb.count() > 0:
                self.view_id = cb.itemData(0)

        cb.blockSignals(False)

    def set_view_by_number(self, view_number: int):
        cb: QComboBox = self.ui.combo_limit_anypoint

        # Pastikan view_number valid
        if not (1 <= view_number <= 9):
            logger.warning(f"Invalid view number: {view_number}")
            return

        # Cari index di combo box
        idx = self.find_index_by_id(cb, view_number)
        if idx >= 0:
            # Set combo box ke view yang diinginkan
            cb.blockSignals(True)
            cb.setCurrentIndex(idx)
            cb.blockSignals(False)

            # Update view_id
            self.view_id = view_number
            self.on_combo_changed(idx)

            logger.info(f"AnyPoint view set to: View {view_number}")
        else:
            logger.warning(f"View {view_number} not found in combo box")

            # Jika tidak ditemukan, mungkin karena limit, set ke view terakhir yang tersedia
            if cb.count() > 0:
                cb.blockSignals(True)
                cb.setCurrentIndex(cb.count() - 1)  # Set ke item terakhir
                cb.blockSignals(False)

                self.view_id = cb.itemData(cb.count() - 1)
                self.settings.set_value(self.settings_key, int(self.view_id))

    def get_alpha_beta_for_radio_mode(self, button_name):
        """
        Get alpha and beta angles for Anypoint View in radio mode.

        This method returns the alpha and beta angles based on the button name in radio mode of Anypoint View.

        Arg:
            button_name (str): The name of the button clicked in radio mode.

        Return:
            tuple: A tuple containing the alpha and beta angles.
        """
        alpha, beta = 0, 0
        if self.anypoint_mode == 1:
            if button_name == "up_button":
                alpha = 70
            elif button_name == "down_button":
                alpha = 70
                beta = 180
            elif button_name == "center_button":
                alpha, beta = 0, 0
            elif button_name == "left_button":
                alpha = 70
                beta = -90
            elif button_name == "right_button":
                alpha = 70
                beta = 90
        elif self.anypoint_mode == 2:
            if button_name == "up_button":
                alpha = 70
                beta = 0
            elif button_name == "down_button":
                alpha = -70
                beta = 0
            elif button_name == "center_button":
                alpha, beta = 0, 0
            elif button_name == "left_button":
                alpha = 0
                beta = -90
            elif button_name == "right_button":
                alpha = 0
                beta = 90
        return alpha, beta

    def onclick_anypoint_navigator(self):
        self.pause_emit_parameter = True
        sender_button = self.sender()
        if sender_button:
            button_name = sender_button.objectName()  # Dapatkan nama objek
            alpha, beta = self.get_alpha_beta_for_radio_mode(button_name)
            x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)
            self.ui.anypoint_spin['x'].setValue(x)
            self.ui.anypoint_spin['y'].setValue(y)
            self.ui.anypoint_spin['alpha'].setValue(alpha)
            self.ui.anypoint_spin['beta'].setValue(beta)

        self.pause_emit_parameter = False
        self.emit_all_params()