from PySide6.QtWidgets import QMenu, QMessageBox, QWidget
from sympy.utilities.iterables import rotate_right

from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class RightClickMainFrameController:
    def __init__(self, parent, worker):
        self.parent = parent       # usually UiMainWindow
        self.worker = worker
        self.resolutions = [
            ("640 x 480 (Very Low)", "640x480"),
            ("960 x 720 (Low)", "960x720"),
            ("1280 x 960 (Medium)", "1280x960"),
            ("1600 x 1200 (High)", "1600x1200"),
            ("1920 x 1440 (Very High)", "1920x1440"),
            ("2240 x 1680 (Ultra High)", "2240x1680"),
            ("2560 x 1920 (Extreme)", "2560x1920"),
            ("2880 x 2160 (Super Extreme)", "2880x2160"),
            ("3200 x 2400 (Max)", "3200x2400"),
            ("3520 x 2640 (Ultra Max)", "3520x2640")
        ]

    def build(self, pos):
        context_menu = QMenu(self.parent)
        context_menu.setStyleSheet(StyleManager.CONTEXT_MENU_STYLE)

        x, y = pos.x(), pos.y()
        view_mode, index_view = self._determine_view_and_index(x, y)

        # Core sections
        self._add_camera_info(context_menu, index_view)
        self._add_save_actions(context_menu, view_mode, index_view)
        self._add_view_options(context_menu, view_mode, index_view)
        self._add_transform_options(context_menu, index_view)
        self._add_zoom_options(context_menu, view_mode, index_view)
        self._add_rotate_original_options(context_menu, view_mode, index_view)
        self._add_rotate_anypoint_options(context_menu, view_mode, index_view)
        self._add_flip_options(context_menu, view_mode, index_view)

        return context_menu

    # -----------------------------
    # Private helpers
    # -----------------------------
    def get_view_index_by_point(self, pos_x, pos_y):
        info = self.parent.grid_info_resized
        col = (pos_x - info["start_x"]) // info["each_width"]
        row = (pos_y - info["start_y"]) // info["each_height"]
        index = row * info["cols"] + col
        return index

    def get_view_by_point_patrol_mode(self, pos_x, pos_y):
        # Normalisasi nilai slider ke [0, 1]
        val = float(self.worker.slider_horizontal)
        if val > 1.0:  # kalau datangnya sebagai persen (0–100)
            ratio_anypoint_width = val / 100.0
        else:  # kalau sudah rasio (0–1)
            ratio_anypoint_width = val

        # Clamp ke [0, 1] untuk mencegah nilai aneh (mis. <0 atau >1)
        ratio_anypoint_width = max(0.0, min(1.0, ratio_anypoint_width))
        target_width = int(round(self.parent.new_width_main_frame * ratio_anypoint_width))

        # Pastikan pos dalam area kanvas
        if 0 <= pos_x < target_width and 0 <= pos_y < self.parent.new_height_main_frame:
            return 0
        return -1

    def _determine_view_and_index(self, x, y):
        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.get_view_index_by_point(x, y)
        elif view_mode == "presentation_mode":
            index_view = self.worker.default_view_presentation
        elif view_mode == "patrol_mode":
            index_view = self.worker.get_view_by_point_patrol_mode(x, y)
        else:
            index_view = -1
        return view_mode, index_view

    def _add_camera_info(self, menu, index_view):
        action = menu.addAction(get_icon("info"), "View Information")
        if self.worker.anypoint_on_top and index_view >= self.worker.limit_anypoint_show:
            index_view = -1
        # action.triggered.connect(
        #     lambda _, idx=index_view: self.parent.show_camera_information_each_view(idx)
        # )
        action.triggered.connect(lambda: self.parent._on_menu_clicked("btn_about", "left"))

    def _add_save_actions(self, menu, view_mode, index_view):
        save_menu = menu.addMenu(get_icon("download"), "Save Image")

        # Save all views with resolution options
        resolution_menu = save_menu.addMenu("Save All Views As…")
        for label, res in self.resolutions:
            action = resolution_menu.addAction(label)
            action.triggered.connect(
                lambda _, r=res: self.parent._download_current_frame_with_resolution(r)
            )

        if view_mode is None:
            act = save_menu.addAction("Save Original Fisheye")
            act.triggered.connect(self.parent._download_original_frame)
            return

        save_idx = index_view + 1
        if self.worker.anypoint_on_top and index_view >= self.worker.limit_anypoint_show:
            save_idx = -1
        if save_idx <= 0:
            panorama_ori = save_menu.addAction("Save Panorama View As")
            panorama_ori.triggered.connect(self.parent._download_panorama)

            panorama_adj = save_menu.addAction("Save Adjust Panorama View As")
            panorama_adj.triggered.connect(self.parent._download_adjust_panorama)
        else:
            name = f"Anypoint View {save_idx}"
            view_menu = save_menu.addMenu(f"Save {name}")
            for label, res in self.resolutions:
                act = view_menu.addAction(label)
                act.triggered.connect(
                    lambda _, idx=index_view, r=res: self.parent.save_video_image_as(idx, r)
                )

            if view_mode != "presentation_mode" and view_mode != "patrol_mode":
                adj = save_menu.addAction(f"Save Adjust {name} As")
                adj.triggered.connect(
                    lambda _, idx=index_view: self.parent._download_anypoint_single(idx)
                )
            if view_mode == "patrol_mode":
                adj = save_menu.addAction(f"Save Adjust {name} As")
                adj.triggered.connect(
                    lambda _, idx=index_view: self.parent._download_anypoint_single_patrol(idx)
                )

    def _add_view_options(self, menu, view_mode, index_view):
        if index_view < 0:
            index_view = -1
        if self.worker.anypoint_on_top and index_view >= self.worker.limit_anypoint_show:
            index_view = -1
        view_cfg = self.worker.views_config[index_view + 1]
        pause_view = view_cfg["pause_view"]
        show_original = view_cfg["show_original_fisheye"]

        if view_mode in ("discussion_mode", "patrol_mode") and index_view >= 0:
            if show_original:
                act = menu.addAction(get_icon("hide_image"), "Hide Original Image")
                act.triggered.connect(lambda: self.parent.model.set_show_original_fisheye_view(index_view + 1))
            else:
                act = menu.addAction(get_icon("image"), "Show Original Image")
                act.triggered.connect(lambda: self.parent.model.set_show_original_fisheye_view(index_view + 1))

        act = menu.addAction(get_icon("image"), "Show Original View Window")
        act.triggered.connect(lambda: self.parent._on_menu_clicked("btn_original_config", "right"))

        if view_mode:
            if pause_view:
                act = menu.addAction(get_icon("start"), "Resume View")
                act.triggered.connect(lambda _, idx=index_view: self.parent.model.set_pause_view(idx + 1))
            else:
                act = menu.addAction(get_icon("pause_png"), "Pause View")
                act.triggered.connect(lambda _, idx=index_view: self.parent.model.set_pause_view(idx + 1))
            if not show_original:
                cfg = menu.addAction(get_icon("configuration"), "Configuration View Setting")
                cfg.triggered.connect(lambda _, idx=index_view: self.parent._on_menu_clicked("btn_anypoint", "right"))

    def _add_transform_options(self, menu, index_view):
        if index_view < 0:
            return
        elif self.worker.anypoint_on_top and index_view >= self.worker.limit_anypoint_show:
            return
        else:
            view_cfg = self.worker.views_config[index_view + 1]
        if view_cfg["show_original_fisheye"]:
            return

        if 0 <= index_view < self.worker.limit_anypoint_show:
            act = menu.addAction(get_icon("transform"), "Adjust Perspective Transformation")
            act.triggered.connect(lambda _, idx=index_view: self.parent._on_menu_clicked("btn_transformation", "right"))

            if view_cfg["selected_point_transformation"]:
                act = menu.addAction(get_icon("refresh"), "Reset Perspective Transformation")
                act.triggered.connect(lambda _: self.parent.delete_cache_when_reset(index_view))

    def _add_flip_options(self, menu, view_mode, index_view):
        if not view_mode:
            return
        if index_view < 0:
            index_view = -1
            view_cfg = self.worker.views_config[index_view]
        elif self.worker.anypoint_on_top and index_view >= self.worker.limit_anypoint_show:
            index_view = -1
            view_cfg = self.worker.views_config[index_view]
        else:
            view_cfg = self.worker.views_config[index_view + 1]
        if view_cfg["show_original_fisheye"]:
            return
        flip_menu = StickyMenu(menu)
        flip_menu.setTitle("Flip Image")
        flip_menu.setIcon(get_icon("flip_h"))
        menu.addMenu(flip_menu)
        flip_menu.addAction(get_icon("flip_h"), "Flip Horizontally").triggered.connect(
            lambda _, idx=index_view: self.parent.model.set_flip_view(idx+1, horizontal_flip=True)
        )
        flip_menu.addAction(get_icon("flip_v"), "Flip Vertically").triggered.connect(
            lambda _, idx=index_view: self.parent.model.set_flip_view(idx+1, vertical_flip=True)
        )
        act = flip_menu.addAction(get_icon("refresh"), "Reset Image Orientation")
        act.triggered.connect(lambda _, idx=index_view: self.parent.model.set_flip_view(idx+1, reset_flip=True))

    def _add_zoom_options(self, menu, view_mode, index_view):
        if view_mode is not None and view_mode != "global_mode" and index_view >= 0:
            if 0 <= index_view < self.worker.limit_anypoint_show:
                zoom = StickyMenu(menu)
                zoom.setTitle("Zoom View")
                zoom.setIcon(get_icon("zoom_out"))
                menu.addMenu(zoom)
                zoom_in = zoom.addAction(get_icon("zoom_in"), " Zoom In")
                zoom_in.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_zoom_action(idx, 1, False)
                )
                zoom_out = zoom.addAction(get_icon("zoom_out"), " Zoom Out")
                zoom_out.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_zoom_action(idx, -1, False)
                )
                reset_zoom = zoom.addAction(get_icon("reset_all"), " Reset Zoom")
                reset_zoom.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_zoom_action(idx, 0, True)
                )

    def _add_rotate_original_options(self, menu, view_mode, index_view):
        if view_mode is not None and view_mode != "global_mode" and index_view >= 0:
            if 0 <= index_view < self.worker.limit_anypoint_show:
                rotate_original = StickyMenu(menu)
                rotate_original.setTitle("Rotate Original")
                rotate_original.setIcon(get_icon("rotate_ori"))
                menu.addMenu(rotate_original)
                rotate_left = rotate_original.addAction(get_icon("rotate_left"), " Rotate Left")
                rotate_left.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_rotate_original_view(idx, 10, False)
                )
                rotate_to_right = rotate_original.addAction(get_icon("rotate_right"), " Rotate Right")
                rotate_to_right.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_rotate_original_view(idx, -10, False)
                )
                reset_rotate = rotate_original.addAction(get_icon("reset_all"), " Reset Rotate")
                reset_rotate.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_rotate_original_view(idx, 0, True)
                )

    def _add_rotate_anypoint_options(self, menu, view_mode, index_view):
        if view_mode is not None and view_mode != "global_mode" and index_view >= 0:
            if 0 <= index_view < self.worker.limit_anypoint_show:
                rotate_original = StickyMenu(menu)
                rotate_original.setTitle("Rotate Anypoint")
                rotate_original.setIcon(get_icon("rotate_anypoint"))
                menu.addMenu(rotate_original)
                rotate_left = rotate_original.addAction(get_icon("rotate_left"), " Rotate Left")
                rotate_left.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_rotate_anypoint_view(idx, 10, False)
                )
                rotate_to_right = rotate_original.addAction(get_icon("rotate_right"), " Rotate Right")
                rotate_to_right.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_rotate_anypoint_view(idx, -10, False)
                )
                reset_rotate = rotate_original.addAction(get_icon("reset_all"), " Reset Rotate")
                reset_rotate.triggered.connect(
                    lambda checked=False, idx=index_view+1: self.parent.model.set_rotate_anypoint_view(idx, 0, True)
                )
            else:
                return


class StickyMenu(QMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def mouseReleaseEvent(self, event):
        action = self.actionAt(event.pos())
        if action:
            action.trigger()
            return
        super().mouseReleaseEvent(event)

    def leaveEvent(self, event):
        # Ketika mouse keluar area menu, close
        self.close()
        super().leaveEvent(event)