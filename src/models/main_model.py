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


