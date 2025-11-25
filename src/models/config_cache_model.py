import glob
import json
import logging
from src.models.cache_model import get_cache_dir
import os
import tempfile
import threading

logger = logging.getLogger(__name__)


class ConfigCacheModel:
    def __init__(self, cache_path=os.path.join(get_cache_dir(), "cache/views_config.json")):
        self._cfg_lock = threading.Lock()
        self.side_bar_show = None
        self.scale_environment = None
        self.placement_camera = None
        self.rotation_angle_original_frame = None
        self.limit_view = None
        self.cache_path = cache_path
        self.vertical_slider = None
        self.horizontal_slider = None
        self.show_panorama_discussion_mode = None
        self.index_default_view_presentation_mode = None
        self.anypoint_on_top = None
        self.mode_view = None
        self.load_config()

    def load_config(self):
        """Load resolution from the cache file."""
        try:
            with open(self.cache_path, 'r') as file:
                data = json.load(file)
                self.scale_environment = data["scale_environment"]
                self.placement_camera = data["placement_camera"]
                self.vertical_slider = data[self.placement_camera]["vertical_slider"]
                self.horizontal_slider = data[self.placement_camera]["horizontal_slider"]
                self.show_panorama_discussion_mode = data[self.placement_camera]["show_panorama_discussion_mode"]
                self.index_default_view_presentation_mode = data[self.placement_camera]["index_default_view_presentation_mode"]
                self.limit_view = data[self.placement_camera]["limit_view"]
                self.rotation_angle_original_frame = data[self.placement_camera]["rotation_angle_original_frame"]
                self.anypoint_on_top = data[self.placement_camera]["anypoint_on_top"]
                self.mode_view = data[self.placement_camera]["mode_view"]
                self.side_bar_show = data[self.placement_camera]["side_bar_show"]
        except (FileNotFoundError, json.JSONDecodeError, ValueError) as e:
            logger.error(f"Error loading config data: {e}")

    def get_scale_environment(self):
        if self.scale_environment is not None:
            return self.scale_environment
        return None

    def get_placement_camera(self):
        if self.placement_camera is not None:
            return self.placement_camera
        return None

    def get_vertical_slider(self):
        if self.vertical_slider is not None:
            return self.vertical_slider
        return None

    def get_horizontal_slider(self):
        if self.horizontal_slider is not None:
            return self.horizontal_slider
        return None

    def get_show_panorama_discussion_mode(self):
        if self.show_panorama_discussion_mode is not None:
            return self.show_panorama_discussion_mode
        return None

    def get_index_default_view_presentation_mode(self):
        if self.index_default_view_presentation_mode is not None:
            return self.index_default_view_presentation_mode
        return None

    def get_limit_view(self):
        if self.limit_view is not None:
            return self.limit_view
        return None

    def get_rotation_angle_original_frame(self):
        if self.rotation_angle_original_frame is not None:
            return self.rotation_angle_original_frame
        return None

    def get_anypoint_on_top(self):
        if self.anypoint_on_top is not None:
            return self.anypoint_on_top
        return None

    def get_mode_view(self):
        return self.mode_view

    def get_side_bar_show(self):
        if self.side_bar_show is not None:
            return self.side_bar_show
        return None

    def update_data_config(self, vertical_slider=None, horizontal_slider=None, show_panorama_discussion_mode=None,
                           index_default_view_presentation_mode=None, limit_view=None, anypoint_on_top=None, mode_view=None, side_bar_show=None):
        """Update the config and save it to the cache file (safe)."""
        with self._cfg_lock:  # cegah tabrakan call cepat/bersamaan

            # -------- LOAD JSON SAFELY --------
            try:
                with open(self.cache_path, "r") as f:
                    data = json.load(f)
                    if not isinstance(data, dict):
                        data = {}
            except (FileNotFoundError, json.JSONDecodeError):
                data = {}

            # -------- ENSURE REQUIRED KEYS --------
            self.placement_camera = data.get("placement_camera")

            if not self.placement_camera:
                # fallback default (ubah sesuai kebutuhanmu)
                self.placement_camera = "default"
                data["placement_camera"] = self.placement_camera

            if self.placement_camera not in data or not isinstance(data[self.placement_camera], dict):
                data[self.placement_camera] = {}

            placement_data = data[self.placement_camera]

            # -------- UPDATE FIELDS IF PROVIDED --------
            if vertical_slider is not None:
                self.vertical_slider = vertical_slider
                placement_data["vertical_slider"] = vertical_slider

            if horizontal_slider is not None:
                self.horizontal_slider = horizontal_slider
                placement_data["horizontal_slider"] = horizontal_slider

            if show_panorama_discussion_mode is not None:
                self.show_panorama_discussion_mode = show_panorama_discussion_mode
                placement_data["show_panorama_discussion_mode"] = show_panorama_discussion_mode

            if index_default_view_presentation_mode is not None:
                self.index_default_view_presentation_mode = index_default_view_presentation_mode
                placement_data["index_default_view_presentation_mode"] = index_default_view_presentation_mode

            if limit_view is not None:
                self.limit_view = limit_view
                placement_data["limit_view"] = limit_view

            if anypoint_on_top is not None:
                self.anypoint_on_top = anypoint_on_top
                placement_data["anypoint_on_top"] = anypoint_on_top

            if side_bar_show is not None:
                self.side_bar_show = side_bar_show
                placement_data["side_bar_show"] = side_bar_show

            self.mode_view = mode_view
            placement_data["mode_view"] = mode_view

            # -------- ATOMIC SAVE --------
            try:
                dir_name = os.path.dirname(self.cache_path) or "."
                fd, tmp_path = tempfile.mkstemp(prefix="cfg_", suffix=".json", dir=dir_name)
                with os.fdopen(fd, "w") as tmp_file:
                    json.dump(data, tmp_file, indent=4)

                os.replace(tmp_path, self.cache_path)  # atomic replace
                logger.info("Config updated and saved to cache safely.")
                for cfg_path in glob.glob(os.path.join(dir_name, "cfg_*.json")):
                    # pastikan bukan file final kita (views_config.json, dsb.)
                    if os.path.abspath(cfg_path) != os.path.abspath(self.cache_path):
                        try:
                            os.remove(cfg_path)
                            logger.debug(f"Old temp cfg removed: {cfg_path}")
                        except OSError as e:
                            logger.warning(f"Failed to remove temp cfg file {cfg_path}: {e}")
            except Exception as e:
                logger.error(f"Error saving updated config to cache: {e}")
                try:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
                except OSError:
                    pass
