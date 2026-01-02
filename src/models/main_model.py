import datetime
import logging
import os

from PySide6.QtWidgets import QFileDialog

from src.models.virtual_camera_thread_model import VirtualCameraThreadModel
logger = logging.getLogger(__name__)


class MainModel:
    def __init__(self):
        self.virtual_camera_model = None

    def start_virtual_camera(self, source, camera_parameter, device,):
        self.virtual_camera_model = VirtualCameraThreadModel(source, camera_parameter, device,)

    def set_resolution(self, width, height, width_maps, height_maps):
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           resolution_canvas=(width, height),
                                                           resolution_maps=(width_maps, height_maps))

    def set_pause_resume_main_frame(self):
        self.virtual_camera_model.virtual_status = not self.virtual_camera_model.virtual_status
        self.virtual_camera_model.save_delete_image(-1, not self.virtual_camera_model.virtual_status)
        if self.virtual_camera_model.virtual_status:
            if self.virtual_camera_model.record_status == "pause":
                self.virtual_camera_model.resume_recording()
        else:
            if self.virtual_camera_model.record_status == "record":
                self.virtual_camera_model.pause_recording()
        return self.virtual_camera_model.virtual_status

    def set_mode(self, mode):
        self.virtual_camera_model.view_mode = mode
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           mode_view=mode)
        self.virtual_camera_model.view_parameters_dirty = True

    def set_panorama_show(self):
        self.virtual_camera_model.set_panorama_show = not self.virtual_camera_model.set_panorama_show
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           show_panorama_discussion_mode=self.virtual_camera_model.set_panorama_show)
        self.virtual_camera_model.view_parameters_dirty = True

    def set_switch_panorama(self):
        self.virtual_camera_model.anypoint_on_top = not self.virtual_camera_model.anypoint_on_top
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           anypoint_on_top=self.virtual_camera_model.anypoint_on_top)
        self.virtual_camera_model.view_parameters_dirty = True

    def set_switch_panorama_with_value(self, value: bool):
        self.virtual_camera_model.anypoint_on_top = value
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           anypoint_on_top=self.virtual_camera_model.anypoint_on_top)
        self.virtual_camera_model.view_parameters_dirty = True

    def set_view_label_show(self):
        self.virtual_camera_model.set_identify_show = not self.virtual_camera_model.set_identify_show
        self.virtual_camera_model.view_parameters_dirty = True

    def reset_view_label(self, confirm):
        if confirm:
            for index in range(8):
                self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                               label=(index, None, 16, "Center"))
            self.virtual_camera_model.reload_views_config()

    def set_vertical_threshold(self, value):
        self.virtual_camera_model.slider_vertical = value
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           vertical_slider=value)
        self.virtual_camera_model.view_parameters_dirty = True

    def set_horizontal_threshold(self, value):
        self.virtual_camera_model.slider_horizontal = value
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           horizontal_slider=value)
        self.virtual_camera_model.view_parameters_dirty = True

    def set_orientation_camera(self, orientation):
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           placement_camera=orientation)

    def reset_cache(self):
        self.virtual_camera_model.cache_model.reset_cache(self.virtual_camera_model.cache_file)
        self.virtual_camera_model.reload_views_config()

    def set_limit_view(self, limit):
        self.virtual_camera_model.limit_anypoint_show = limit
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           limit_view=limit)
        self.virtual_camera_model.view_parameters_dirty = True

    def set_record_status(self, value):
        if value == "stop":
            self.virtual_camera_model.stop_recording()
        elif value == "record":
            self.virtual_camera_model.start_recording()
        elif value == "pause":
            self.virtual_camera_model.pause_recording()
        elif value == "resume":
            self.virtual_camera_model.resume_recording()

    def set_move_card(self, view_number, direction):

        new_index = view_number + direction
        if 0 <= new_index < self.virtual_camera_model.limit_anypoint_show:
             if self.virtual_camera_model:
                self.virtual_camera_model.maps[view_number], self.virtual_camera_model.maps[new_index] = self.virtual_camera_model.maps[new_index], \
                    self.virtual_camera_model.maps[view_number]
                self.virtual_camera_model.swap_cache_and_files_images(view_number + 1, new_index + 1)
                self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                                   move_view_config=(view_number + 1, new_index + 1))
                self.virtual_camera_model.reload_views_config()
                self.virtual_camera_model.check_pause_8K_first()

    def switch_view(self, index_drag, index_drop):
        self.virtual_camera_model.maps[index_drag], self.virtual_camera_model.maps[index_drop] = \
            self.virtual_camera_model.maps[index_drop], self.virtual_camera_model.maps[index_drag]
        self.virtual_camera_model.swap_cache_and_files_images(index_drag + 1, index_drop + 1)
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           move_view_config=(index_drag + 1, index_drop + 1))
        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.check_pause_8K_first()

    def set_pause_view(self, view_number):
        view_config = self.virtual_camera_model.views_config[view_number]
        pause_status = view_config.get("pause_view", True)
        new_status = not pause_status
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_status_pause=(view_number, new_status, self.virtual_camera_model.camera_parameter))

        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.save_delete_image(view_number, new_status)
        self.virtual_camera_model.generate_specific_map(view_number)
        self.virtual_camera_model.check_pause_8K_first()

    def set_rotation_original_image(self, value):
        self.virtual_camera_model.rotation_angle_original_frame = value
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           rotation_angle_original_frame=value)

    def set_params_panorama(self, value):
        alpha = float(value.get("alpha", 0.0))
        alpha_max = float(value.get("alpha_max", 0.0))
        beta = float(value.get("beta", 0.0))
        top = float(value.get("crop_top", 0.0))
        btm = float(value.get("crop_bottom", 0.0))
        left = float(value.get("crop_left", 0.0))
        right = float(value.get("crop_right", 0.0))
        self.virtual_camera_model.update_json_and_generate_map_pano(0, alpha_max, alpha, beta, top, btm, right, left)

    def set_params_anypoint(self, index: int, value: dict):
        alpha = float(value.get("alpha", 0.0))
        beta = float(value.get("beta", 0.0))
        zoom = float(value.get("zoom", 5.0))

        top = float(value.get("crop_top", 0.0))
        btm = float(value.get("crop_bottom", 0.0))
        left = float(value.get("crop_left", 0.0))
        right = float(value.get("crop_right", 0.0))

        rotation_angle = float(value.get("rotate_original", 0.0))
        rotation_anypoint = float(value.get("rotate_anypoint", 0.0))

        x = float(value.get("x", 0.0))
        y = float(value.get("y", 0.0))

        self.virtual_camera_model.update_json_and_generate_map(
            index,
            alpha, beta, zoom,
            rotation_angle = rotation_angle,
            top=top, btm=btm, right=right, left=left,
            rotation_anypoint=rotation_anypoint,
            x_input=x, y_input=y
        )

    def set_anypoint_mode(self, index: int, mode: str):
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_method_maps=(index, mode))

        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.generate_specific_map(index)

    def set_anypoint_label(self, index: int, label: str, font_size: int, position: str):
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           label=(index, label, font_size, position))

        self.virtual_camera_model.reload_views_config()

    def set_show_original_fisheye_view(self, view_number):
        view_config = self.virtual_camera_model.views_config[view_number]
        status = view_config.get("show_original_fisheye", True)
        new_status = not status
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_status_show_original_fisheye=(view_number, new_status))

        self.virtual_camera_model.reload_views_config()

    def set_point_transformation(self, view_number, point):
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_point_transformation=(view_number, point))
        self.virtual_camera_model.reload_views_config()

    def set_zoom_action(self, index_view, zoom_value, reset=False):
        if index_view <= 0:
            return None
        view = self.virtual_camera_model.views_config[index_view]
        alpha, beta, zoom = view["args"]
        if reset:
            zoom = 8
        else:
            zoom += zoom_value
        if zoom < 1:
            zoom = 1
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_args=(index_view, alpha, beta, zoom))

        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.generate_specific_map(index_view)

    def set_rotate_original_view(self, index_view, rotate_degree, reset=False):
        if index_view <= 0:
            return None
        view = self.virtual_camera_model.views_config[index_view]
        rotation_angle = view.get("rotation_angle", 0)
        if reset:
            rotation_angle = 0
        else:
            rotation_angle += rotate_degree

        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_rotation_original_view=(index_view, rotation_angle))
        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.generate_specific_map(index_view)

    def set_rotate_anypoint_view(self, index_view, rotate_degree, reset=False):
        if index_view <= 0:
            return None
        view = self.virtual_camera_model.views_config[index_view]
        rotation_anypoint = view.get("rotation_angle_result_anypoint", 0)
        if reset:
            rotation_anypoint = 0
        else:
            rotation_anypoint += rotate_degree

        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_rotation_anypoint_view=(index_view, rotation_anypoint))
        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.generate_specific_map(index_view)

    def set_flip_view(self, index, vertical_flip=None, horizontal_flip=None, reset_flip=None):
        current_vertical_flip = self.virtual_camera_model.views_config[index].get("vertical_flip", False)
        current_horizontal_flip = self.virtual_camera_model.views_config[index].get("horizontal_flip", False)

        if vertical_flip is not None:
            current_vertical_flip = not current_vertical_flip  # Toggle the value

        if horizontal_flip is not None:
            current_horizontal_flip = not current_horizontal_flip  # Toggle the value

        if reset_flip is not None:
            current_vertical_flip = False
            current_horizontal_flip = False

        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           change_vertical_flip=(index, current_vertical_flip),
                                                           change_horizontal_flip=(index, current_horizontal_flip))
        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.generate_specific_map(index)

    def set_default_view_presentation(self, index_view):
        self.virtual_camera_model.default_view_presentation = index_view
        self.virtual_camera_model.cache_model.update_cache(cache_path=self.virtual_camera_model.cache_file,
                                                           index_default_view_presentation_mode=index_view)

    def set_arg_parameter(self, index, alpha, beta, zoom):
        self.virtual_camera_model.cache_model.update_cache(
            cache_path=self.virtual_camera_model.cache_file,
            change_args=(index, alpha, beta, zoom))
        self.virtual_camera_model.reload_views_config()
        self.virtual_camera_model.generate_specific_map(index)