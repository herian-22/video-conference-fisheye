from PySide6.QtWidgets import QMenu, QMessageBox
from src.models.config import get_icon
from src.models.styles import StyleManager


class VideoContextMenuBuilder:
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
        self._add_flip_options(context_menu, view_mode, index_view)

        return context_menu

    # -----------------------------
    # Private helpers
    # -----------------------------

    def _determine_view_and_index(self, x, y):
        view_mode = self.worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.worker.get_view_index_by_point(x, y)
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
        action.triggered.connect(
            lambda _, idx=index_view: self.parent.show_camera_information_each_view(idx)
        )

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
                act.triggered.connect(lambda: self.parent.show_hide_original_view(index_view + 1, False))
            else:
                act = menu.addAction(get_icon("image"), "Show Original Image")
                act.triggered.connect(lambda: self.parent.show_hide_original_view(index_view + 1, True))

        act = menu.addAction(get_icon("image"), "Show Original View Window")
        act.triggered.connect(self.parent.show_window_original_view)

        if view_mode:
            if pause_view:
                act = menu.addAction(get_icon("start"), "Resume View")
                if self.worker.generate8K[index_view+1]:
                    act.triggered.connect(
                        lambda: QMessageBox.information(self.parent, "Information", "Can't resume video in 8K mode")
                    )
                else:
                    act.triggered.connect(lambda _, idx=index_view: self.parent.pause_resume_specific_view(idx, False))
            else:
                act = menu.addAction(get_icon("pause"), "Pause View")
                act.triggered.connect(lambda _, idx=index_view: self.parent.pause_resume_specific_view(idx, True))
            if not show_original:
                cfg = menu.addAction(get_icon("configuration"), "Configuration View Setting")
                cfg.triggered.connect(lambda _, idx=index_view: self.parent.show_camera_setting_action(idx))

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
            act.triggered.connect(lambda _, idx=index_view: self.parent.show_transformation_dialog(idx))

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
        menu.addAction(get_icon("flip_h"), "Flip Horizontally").triggered.connect(
            lambda _, idx=index_view: self.parent.flip_horizontal(idx)
        )
        menu.addAction(get_icon("flip_v"), "Flip Vertically").triggered.connect(
            lambda _, idx=index_view: self.parent.flip_vertical(idx)
        )

        if self.worker.anypoint_on_top and index_view >= self.worker.limit_anypoint_show:
            index_view = -1
        elif index_view < 0:
            index_view = -1
        flip_cfg = self.worker.views_config[index_view + 1]
        if flip_cfg["horizontal_flip"] or flip_cfg["vertical_flip"]:
            act = menu.addAction(get_icon("refresh"), "Reset Image Orientation")
            act.triggered.connect(lambda _, idx=index_view: self.parent.reset_flip(idx))
