import datetime
import os
import platform
import shutil
from typing import Optional, Dict, Any

import cv2
import numpy as np
from PySide6.QtCore import QObject, Signal, Slot, QUrl, Signal, QEventLoop, QTimer
from PySide6.QtGui import QDesktopServices, Qt, QPixmap
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QFileDialog

from src.controller.components.right_click_main_frame_controller import RightClickMainFrameController
from src.controller.components.shortcut import setup_shortcuts

from src.models.main_model import MainModel
from src.models.generate_maps_thread_model import GenerateMapsThreadModel
from src.models.cache_model import CacheModel

from src.view.components.confirmation_dialog_view import ConfirmationDialog
from src.view.components.root_password_view import RootPasswordView

import logging

logger = logging.getLogger(__name__)


class MainController(QMainWindow):
    def __init__(self, ui_main_window, *args, **kwargs):
        QMainWindow.__init__(self, *args, **kwargs)
        self.new_width_main_frame = None
        self.new_height_main_frame = None
        self.grid_info_resized = None
        self.aspect_ratio = 0.9
        self._is_stopping = None
        self._first_load = False
        self.ui = ui_main_window
        self.model = MainModel()
        self.trigger_to_run()
        self.active_menu_left = None
        self.active_menu_right = None
        self.is_video_playing = False
        self.current_source_type = None
        self.setMinimumSize(1000, 760)

        # left menu
        self._left_menu_buttons = [
            "btn_camera",
            "btn_modes",
            "btn_camera_orientation",
            "btn_recorded",
            "btn_cache",
            "btn_documentation",
            "btn_about",
        ]
        self._left_menu_map = {
            "btn_camera": self.ui.camera_view_menu,
            "btn_modes": self.ui.modes_view_menu,
            "btn_camera_orientation": self.ui.camera_orientation_menu,
            "btn_recorded": self.ui.record_view_menu,
            "btn_cache": self.ui.cache_view_menu,
            "btn_documentation": None,
            "btn_about": self.ui.about_view_menu,
        }

        self._left_panel_widths = {
            "btn_camera": 235,
            "btn_modes": 235,
            "btn_camera_orientation": 235,
            "btn_recorded": 350,
            "btn_cache": 235,
            "btn_about": 350,
        }

        # Sembunyikan semua menu dan left panel di awal
        self.ui.left_panel.hide()
        for w in self._left_menu_map.values():
            if w is not None:
                w.hide()

        # right menu
        self._right_menu_buttons = [
            "btn_view",
            "btn_anypoint",
            "btn_panorama_config",
            "btn_transformation",
            "btn_original_config",
        ]
        self._right_menu_map = {
            "btn_view": self.ui.view_list_menu,
            "btn_anypoint": self.ui.anypoint_view_menu,
            "btn_panorama_config": self.ui.panorama_setting_menu,
            "btn_transformation": self.ui.transform_seting_menu,
            "btn_original_config": self.ui.original_view_menu,
        }

        self.right_panel_width = {
            "btn_view": 320,
            "btn_anypoint": 432,
            "btn_panorama_config": 432,
            "btn_transformation": 368,
            "btn_original_config": 368,
        }

        # Sembunyikan semua menu kanan
        for w in self._right_menu_map.values():
            if w is not None:
                w.hide()

        self._connect_signals()

    def trigger_to_run(self):
        self.ui.setup_ui(self)
        self.cache_model = CacheModel()
        self.cache_model.load_views_config()
        self.shortcuts = setup_shortcuts(self)

    def _connect_signals(self):
        """Hubungkan semua signal dari UI ke controller."""
        # Connect start camera signal

        self.ui.video_container.customContextMenuRequested.connect(self.show_video_context_menu)
        self.ui.video_container.doubleClicked.connect(self.on_double_click)
        self.ui.video_container.scrolledUp.connect(self.on_scroll_up)
        self.ui.video_container.scrolledDown.connect(self.on_scroll_down)
        self.ui.video_container.dragDropped.connect(self.on_drag_drop)
        self.ui.start_menu_view.start_camera_btn.clicked.connect(
            self.on_start_camera_clicked)
        self.ui.camera_view_menu.btn_stop.clicked.connect(
            self.on_stop_camera_clicked)
        self.ui.left_bar.btn_documentation.clicked.connect(
            self.on_documentation_clicked)

        for name in self._left_menu_buttons:
            btn = getattr(self.ui.left_bar, name)
            btn.clicked.connect(
                lambda checked=False, n=name: self.on_left_menu_clicked(n)
            )

        for name in self._right_menu_buttons:
            btn = getattr(self.ui.right_bar, name)
            btn.clicked.connect(
                lambda checked=False, n=name: self.on_right_menu_clicked(n)
            )

        self.ui.camera_view_menu_controller.pause_triggered.connect(self.pause_resume_main_frame)
        self.ui.camera_view_menu_controller.resolution_changed.connect(self.resolution_changed)

        self.ui.modes_view_menu_controller.mode_changed.connect(self.model.set_mode)
        self.ui.modes_view_menu_controller.panorama_show_changed.connect(self.model.set_panorama_show)
        self.ui.modes_view_menu_controller.switch_panorama_changed.connect(self.model.set_switch_panorama)
        self.ui.modes_view_menu_controller.show_label_changed.connect(self.model.set_view_label_show)
        self.ui.modes_view_menu_controller.reset_all_label_trigger.connect(self.model.reset_view_label)
        self.ui.modes_view_menu_controller.vertical_threshold_change.connect(self.model.set_vertical_threshold)
        self.ui.modes_view_menu_controller.horizontal_threshold_change.connect(self.model.set_horizontal_threshold)

        self.ui.record_view_menu_controller.status_recording_changed.connect(self.model.set_record_status)
        self.ui.record_view_menu_controller.status_recording_changed.connect(self.set_record_timer)

        self.ui.camera_orientation_menu_controller.orientation_changed.connect(self.on_change_camera_orientation)

        self.ui.cache_view_menu_controller.reset_cache_trigger.connect(self.reset_cache_menu)
        self.ui.cache_view_menu_controller.export_cache_trigger.connect(self.export_cache_menu)
        self.ui.cache_view_menu_controller.import_cache_trigger.connect(self.import_cache_menu)

        self.ui.view_list_menu_controller.limit_selected.connect(self.model.set_limit_view)
        self.ui.view_list_menu_controller.pause_trigger.connect(self.on_change_status_pause_view_limit)
        self.ui.view_list_menu_controller.move_trigger.connect(self.on_move_view_list)
        self.ui.view_list_menu_controller.config_view_trigger.connect(self.open_anypoint_config)

        self.ui.panorama_setting_controller.flip_horizontal_trigger.connect(self.on_flip_horizontal_trigger)
        self.ui.panorama_setting_controller.flip_vertical_trigger.connect(self.on_flip_vertical_trigger)
        self.ui.panorama_setting_controller.reset_flip_trigger.connect(self.on_reset_flip_trigger)
        self.ui.panorama_setting_controller.pano_params_changed.connect(self.on_change_panorama_params)

        self.ui.original_image_controller.rotate_original_image_changed.connect(self.on_change_value_rotation)

        self.ui.anypoint_view_controller.flip_horizontal_trigger.connect(self.on_flip_horizontal_trigger_anypoint)
        self.ui.anypoint_view_controller.flip_vertical_trigger.connect(self.on_flip_vertical_trigger_anypoint)
        self.ui.anypoint_view_controller.reset_flip_trigger.connect(self.on_reset_flip_trigger_anypoint)
        self.ui.anypoint_view_controller.anypoint_params_changed.connect(self.on_change_anypoint_params)
        self.ui.anypoint_view_controller.change_mode_anypoint.connect(self.on_change_anypoint_mode)
        self.ui.anypoint_view_controller.label_config_trigger.connect(self.on_change_label_anypoint)

        self.ui.view_list_menu_controller.limit_selected.connect(self.on_limit_view_changed)
        self.ui.view_list_menu_controller.limit_selected.connect(self.on_limit_view_changed)
        self.check_and_initialize_dropdowns()

    def resolution_changed(self, value):
        print(value)
        if value == "Extreme":
            resolusi_canvas = "3840x2160"
            resolution_maps = "3200x2400"
        elif value == "Ultra":
            resolusi_canvas = "2560x1440"
            resolution_maps = "2240x1680"
        elif value == "High":
            resolusi_canvas = "1920x1080"
            resolution_maps = "1600x1200"
        elif value == "Medium":
            resolusi_canvas = "1280x720"
            resolution_maps = "960x720"
        else:
            resolusi_canvas = "854x480"
            resolution_maps = "640x480"

        width, height = map(int, resolusi_canvas.split('x'))
        width_maps, height_maps = map(int, resolution_maps.split('x'))
        self.model.set_resolution(width, height, width_maps, height_maps)
        self.on_stop_camera_clicked(True)
        self.check_last_source(True)
        self._on_menu_clicked("btn_camera", "left")
        self._on_menu_clicked("btn_camera", "left")

    def pause_resume_main_frame(self):
        self.model.set_pause_resume_main_frame()
        status = self.model.virtual_camera_model.virtual_status
        self.ui.camera_view_menu_controller.set_style_pause_resume_button(status)

    def get_view_index_by_point(self, pos_x, pos_y):
        info = self.grid_info_resized
        col = (pos_x - info["start_x"]) // info["each_width"]
        row = (pos_y - info["start_y"]) // info["each_height"]
        index = row * info["cols"] + col
        return index

    def get_view_by_point_patrol_mode(self, pos_x, pos_y):
        # Normalisasi nilai slider ke [0, 1]
        val = float(self.model.virtual_camera_model.slider_horizontal)
        if val > 1.0:  # kalau datangnya sebagai persen (0–100)
            ratio_anypoint_width = val / 100.0
        else:  # kalau sudah rasio (0–1)
            ratio_anypoint_width = val

        # Clamp ke [0, 1] untuk mencegah nilai aneh (mis. <0 atau >1)
        ratio_anypoint_width = max(0.0, min(1.0, ratio_anypoint_width))

        target_width = int(round(self.new_width_main_frame * ratio_anypoint_width))

        # Pastikan pos dalam area kanvas
        if 0 <= pos_x < target_width and 0 <= pos_y < self.new_height_main_frame:
            return 0
        return -1

    def show_video_context_menu(self, pos):
        worker = getattr(self.model, 'virtual_camera_model', None)
        if not worker or not getattr(worker, 'isRunning', lambda: False)():
            return
        builder = RightClickMainFrameController(self, self.model.virtual_camera_model)
        menu = builder.build(pos)
        menu.exec(self.ui.video_container.mapToGlobal(pos))

    def on_double_click(self, x, y):
        worker = getattr(self.model, 'virtual_camera_model', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None
        worker = self.model.virtual_camera_model
        view_mode = worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.get_view_index_by_point(x, y)
            if worker.anypoint_on_top and index_view >= worker.limit_anypoint_show:
                index_view = -1
            if index_view < 0:
                return self.model.set_mode("global_mode")

            view_config = worker.views_config[index_view + 1]
            show_original_fisheye = view_config["show_original_fisheye"]
            if show_original_fisheye:
                self.model.set_mode("original_mode")
            else:
                self.model.set_default_view_presentation(index_view)
                self.model.set_mode("presentation_mode")
        elif view_mode == "presentation_mode":
            self.model.set_mode("discussion_mode")
        elif view_mode == "global_mode":
            self.model.set_mode("discussion_mode")
        elif view_mode is None:
            self.model.set_mode("discussion_mode")
        else:
            return None

    def on_scroll_up(self, x, y):
        worker = getattr(self.model, 'virtual_camera_model', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None
        worker = self.model.virtual_camera_model

        view_mode = worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.get_view_index_by_point(x, y)
            index_view += 1
        elif view_mode == "presentation_mode":
            index_view = worker.default_view_presentation
            index_view += 1
        elif view_mode == "patrol_mode":
            index_view = 1
        else:
            return None
        # check index anypoint
        if index_view <= 0:
            return None
        self.model.set_zoom_action(index_view, zoom_value=1)

    def on_scroll_down(self, x, y):
        worker = getattr(self.model, 'virtual_camera_model', None)
        if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
            return None
        worker = self.model.virtual_camera_model

        view_mode = worker.view_mode
        if view_mode == "discussion_mode":
            index_view = self.get_view_index_by_point(x, y)
            index_view += 1
        elif view_mode == "presentation_mode":
            index_view = worker.default_view_presentation
            index_view += 1
        elif view_mode == "patrol_mode":
            index_view = 1
        else:
            return None
        # check index anypoint
        if index_view <= 0:
            return None
        self.model.set_zoom_action(index_view, zoom_value=-1)

    def on_drag_drop(self, x_press, y_press, x_release, y_release):
        # worker = getattr(self.model, 'virtual_camera_model', None)
        # if worker is None or not hasattr(worker, 'isRunning') or not worker.isRunning():
        #     return None
        worker = self.model.virtual_camera_model

        width = self.new_width_main_frame
        height = self.new_height_main_frame

        if (x_press < 0 or x_press > width or y_press < 0 or y_press > height or
                x_release < 0 or x_release > width or y_release < 0 or y_release > height):
            logger.info("on Drag and Drop - x y out of content.")
            return None

        view_mode = worker.view_mode
        if view_mode == "discussion_mode":
            index_drag = self.get_view_index_by_point(x_press, y_press)
            index_drop = self.get_view_index_by_point(x_release, y_release)

        def calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip):
            dx = x_press - x_release
            dy = y_press - y_release
            sensitivity = 0.1

            flip_adjustments = {
                (True, False): (-dy * sensitivity, -dx * sensitivity),  # horizontal flip only
                (False, True): (dy * sensitivity, dx * sensitivity),  # vertical flip only
                (True, True): (dy * sensitivity, -dx * sensitivity),  # both flips
                (False, False): (-dy * sensitivity, dx * sensitivity),  # no flip
            }

            # Check the placement camera condition
            if worker.placement_camera in ["DOWN", "FRONT"]:
                # NORMAL (applies to DOWN or FRONT placement)
                alpha = alpha_old + flip_adjustments[(horizontal_flip, vertical_flip)][0]
                beta = beta_old + flip_adjustments[(horizontal_flip, vertical_flip)][1]
            else:
                # Reverse for other placement camera
                alpha = alpha_old - flip_adjustments[(horizontal_flip, vertical_flip)][0]
                beta = beta_old - flip_adjustments[(horizontal_flip, vertical_flip)][1]

            # Batasi nilai pitch dan yaw sesuai range
            new_alpha = max(0, min(alpha, 90))
            new_beta = beta
            return new_alpha, new_beta

        if view_mode == "discussion_mode":
            # Return none if you get index panorama

            if worker.anypoint_on_top:
                limit = worker.limit_anypoint_show
                if index_drag >= limit or index_drop >= limit:
                    return None
                elif index_drag >= limit and index_drop == 0:
                    return None
                elif index_drag >= limit and index_drop == 0:
                    return None
            else:

                if index_drag < 0 or index_drop < 0 or index_drop >= worker.limit_anypoint_show or index_drag >= worker.limit_anypoint_show:
                    return None
            # Logic for drag and drop same index for update alpha beda
            if index_drag == index_drop:
                index_anypoint = index_drag + 1
                view = worker.views_config[index_anypoint]
                alpha_old, beta_old, zoom_old = view["args"]
                horizontal_flip = view["horizontal_flip"]
                vertical_flip = view["vertical_flip"]
                new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip)
                self.model.set_arg_parameter(index_anypoint, new_alpha, new_beta, zoom_old)

            # logic for switch maps anypoint
            else:
                if self.model.virtual_camera_model:
                    print(f"index_drag : {index_drag}")
                    print(f"index_drop : {index_drop}")
                    self.model.switch_view(index_drag, index_drop)

        elif view_mode == "presentation_mode":
            index_view = worker.default_view_presentation
            index_view += 1
            view = worker.views_config[index_view]
            alpha_old, beta_old, zoom_old = view["args"]
            horizontal_flip = view["horizontal_flip"]
            vertical_flip = view["vertical_flip"]
            new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip)
            self.model.set_arg_parameter(index_view, new_alpha, new_beta, zoom_old)

        elif view_mode == "patrol_mode":
            index_drag = self.get_view_by_point_patrol_mode(x_press, x_press)
            if index_drag == 0:
                index_view = 1
                view = worker.views_config[index_view]
                alpha_old, beta_old, zoom_old = view["args"]
                horizontal_flip = view["horizontal_flip"]
                vertical_flip = view["vertical_flip"]
                new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip)
                self.model.set_arg_parameter(index_view, new_alpha, new_beta, zoom_old)
            return None
        else:
            return None

    def on_flip_vertical_trigger(self, index):
        self.model.set_flip_view(index=index, vertical_flip=True)
        self.ui.panorama_setting_controller.update_crop_labels_from_config(
            self.model.virtual_camera_model.views_config[0]
        )

    def on_flip_horizontal_trigger(self, index):
        self.model.set_flip_view(index=index, horizontal_flip=True)
        self.ui.panorama_setting_controller.update_crop_labels_from_config(
            self.model.virtual_camera_model.views_config[0]
        )

    def on_reset_flip_trigger(self, index):
        self.model.set_flip_view(index=index, reset_flip=True)
        self.ui.panorama_setting_controller.update_crop_labels_from_config(
            self.model.virtual_camera_model.views_config[0]
        )

    def on_flip_vertical_trigger_anypoint(self, index):
        self.model.set_flip_view(index=index, vertical_flip=True)
        self.ui.anypoint_view_controller.update_crop_labels_from_config(
            self.model.virtual_camera_model.views_config
        )

    def on_flip_horizontal_trigger_anypoint(self, index):
        self.model.set_flip_view(index=index, horizontal_flip=True)
        self.ui.anypoint_view_controller.update_crop_labels_from_config(
            self.model.virtual_camera_model.views_config
        )

    def on_reset_flip_trigger_anypoint(self, index):
        self.model.set_flip_view(index=index, reset_flip=True)
        self.ui.anypoint_view_controller.update_crop_labels_from_config(
            self.model.virtual_camera_model.views_config
        )

    def adjust_right_panel_width(self, width):
        """Method untuk mengatur lebar right panel secara dinamis"""
        # --- PERBAIKAN: Gunakan min/max width untuk memastikan lebar 0 dihormati ---
        self.ui.right_panel.setMinimumWidth(width)
        self.ui.right_panel.setMaximumWidth(width)
        self.ui.right_panel.setFixedWidth(width)

        # Atur lebar semua menu yang ada
        for menu_widget in [
            self.ui.view_list_menu,
            self.ui.anypoint_view_menu,
            self.ui.panorama_setting_menu,
            self.ui.transform_seting_menu,
            self.ui.original_view_menu,
        ]:
            if hasattr(menu_widget, 'setFixedWidth'):
                menu_widget.setFixedWidth(width)
                
    def _on_menu_clicked(self, btn_name: str, side: str):
        # Pilih button dan menu berdasarkan sisi (left atau right)
        bar = getattr(self.ui, f'{side}_bar')
        menu_map = getattr(self, f'_{side}_menu_map')
        active_menu = getattr(self, f'active_menu_{side}')
        
        clicked_btn = getattr(bar, btn_name)
        menu_widget = menu_map.get(btn_name)
        
        # Kalau tidak ada menu untuk tombol ini, langsung keluar saja
        if menu_widget is None:
            self._set_all_menu_buttons_checked(False)
            setattr(self, f'active_menu_{side}', None)
            
            # Untuk left menu, sembunyikan left panel
            if side == 'left':
                self.adjust_left_panel_width(0)
                self.ui.left_panel.hide()
            elif side == 'right':
                self.adjust_right_panel_width(0)
                self.ui.right_panel.hide()
            
            for w in menu_map.values():
                if w is not None:
                    w.hide()
            self.aspect_ratio = 0.9
            return
        
        # 1) Kalau tombol yg diklik adalah menu yang sedang aktif -> toggle off (hide)
        if active_menu == btn_name:
            menu_widget.hide()
            clicked_btn.setChecked(False)
            setattr(self, f'active_menu_{side}', None)
            
            # Untuk menu kiri/kanan, sembunyikan panel
            if side == 'left':
                self.adjust_left_panel_width(0)
                self.ui.left_panel.hide()
            elif side == 'right':
                self.adjust_right_panel_width(0)
                self.ui.right_panel.hide()
            
            self.aspect_ratio = 0.9
            return
        
        # 2) Kalau berbeda dengan menu aktif sebelumnya
        #    - sembunyikan menu lama
        #    - uncheck tombol lama
        if active_menu is not None:
            prev_menu_widget = menu_map.get(active_menu)
            if prev_menu_widget is not None:
                prev_menu_widget.hide()
            
            prev_btn = getattr(bar, active_menu, None)
            if prev_btn is not None:
                prev_btn.setChecked(False)
        
        # ==== 3A) Tampilkan menu baru di sisi yg diklik ====
        menu_widget.show()
        clicked_btn.setChecked(True)
        setattr(self, f'active_menu_{side}', btn_name)
        
        # ==== ATUR LEBAR DAN VISIBILITY UNTUK MENU ====
        if side == 'left':
            width = self._left_panel_widths.get(btn_name, 235)
            self.adjust_left_panel_width(width)
            self.ui.left_panel.show()
        elif side == 'right':
            width = self.right_panel_width.get(btn_name, 400)
            self.adjust_right_panel_width(width)
            self.ui.right_panel.show()
        
        # ==== 3B) Tutup menu di sisi lain ====
        other_side = 'right' if side == 'left' else 'left'
        other_menu_map = getattr(self, f'_{other_side}_menu_map')
        other_active_menu = getattr(self, f'active_menu_{other_side}')
        other_bar = getattr(self.ui, f'{other_side}_bar')
        
        if other_active_menu is not None:
            # sembunyikan widget menu di sisi lain
            other_menu_widget = other_menu_map.get(other_active_menu)
            if other_menu_widget is not None:
                other_menu_widget.hide()
            
            # uncheck tombol di sisi lain
            other_btn = getattr(other_bar, other_active_menu, None)
            if other_btn is not None:
                other_btn.setChecked(False)
            
            # reset active_menu sisi lain
            setattr(self, f'active_menu_{other_side}', None)
        
        # Sembunyikan panel sisi lain jika ada
        if other_side == 'left' and other_active_menu is not None:
            self.adjust_left_panel_width(0)
            self.ui.left_panel.hide()
        elif other_side == 'right' and other_active_menu is not None:
            self.adjust_right_panel_width(0)
            self.ui.right_panel.hide()
        
        if self.ui.content_layout:
            self.ui.content_layout.update()
        
        self.default_menu_when_open(btn_name)
        self.aspect_ratio = 0.75
        self.update()

    def adjust_left_panel_width(self, width):
        """Method untuk mengatur lebar left panel secara dinamis"""
        # --- PERBAIKAN: Gunakan min/max width untuk memastikan lebar 0 dihormati ---
        self.ui.left_panel.setMinimumWidth(width)
        self.ui.left_panel.setMaximumWidth(width)
        self.ui.left_panel.setFixedWidth(width)

        # Atur lebar semua menu yang ada
        for menu_widget in [
            self.ui.camera_orientation_menu,
            self.ui.camera_view_menu,
            self.ui.modes_view_menu,
            self.ui.record_view_menu,
            self.ui.cache_view_menu,
            self.ui.about_view_menu
        ]:
            if hasattr(menu_widget, 'setFixedWidth'):
                menu_widget.setFixedWidth(width)

    def on_left_menu_clicked(self, btn_name: str):
        self._on_menu_clicked(btn_name, 'left')

    def on_right_menu_clicked(self, btn_name: str):
        self._on_menu_clicked(btn_name, 'right')

    def _set_all_menu_buttons_checked(self, checked: bool):
        for name in self._left_menu_buttons:
            btn = getattr(self.ui.left_bar, name, None)
            if btn is not None:
                btn.setChecked(checked)

        for name in self._right_menu_buttons:
            btn = getattr(self.ui.right_bar, name, None)
            if btn is not None:
                btn.setChecked(checked)

    def get_selected_values(self):
        selected_source = self.ui.start_menu_view.media_source_combo.currentData()
        if selected_source == "camera":
            return {
                "parameter": self.ui.start_menu_view.camera_param_combo.currentText(),
                "source": "camera",
                "device": {
                    self.ui.start_menu_view.device_combo.currentData(),
                    self.ui.start_menu_view.device_combo.currentText()
                }
            }
        elif selected_source == "media":
            return {
                "parameter": self.ui.start_menu_view.camera_param_combo.currentText(),
                "source": "media",
                "device": self.ui.start_menu_view.media_path_input.text(),
            }
        elif selected_source == "camUrl":
            return {
                "parameter": self.ui.start_menu_view.camera_param_combo.currentText(),
                "source": "camUrl",
                "device": self.ui.start_menu_view.camera_url_input.text(),
            }
        return None

    def check_root(self):
        """Memeriksa apakah aplikasi dijalankan dengan akses root"""
        if os.geteuid() != 0:
            # Membuka dialog untuk memasukkan password root
            self.ui.start_menu_controller.model.load_camera_parameters_cache_from_json()
            password_linux = self.ui.start_menu_controller.model.password_linux
            dialog = RootPasswordView(self)
            if password_linux is not None:
                cek_password = dialog.validate_password(password_linux)
                if cek_password:
                    dialog.setup_v4l2loopback(password_linux)
                else:
                    dialog.exec()
            else:
                dialog.exec()

            if dialog.password_validated:
                return True
            else:
                ConfirmationDialog.error(self, """<div align='center'>
            <p><b>Root access is required to continue.</b></p>
            <p><span style='color:#00ffff;'>Please enter the correct root password.</span></p>
            </div>""", "Root Access Required")
                return False
        else:
            logger.info("Scripts running under root.")
            return True

    def is_video_file(self, file_path):
        if not isinstance(file_path, str):
            return False
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv']
        _, ext = os.path.splitext(file_path)
        return ext.lower() in video_extensions

    def check_last_source(self, skip_confirmation=False):
        if platform.system() == 'Linux':
            check = self.check_root()
            if not check:
                return None
        self.ui.start_menu_controller.model.load_camera_parameters_cache_from_json()
        latest_source = self.ui.start_menu_controller.model.latest_source
        if latest_source is not None:
            if skip_confirmation:
                response = True
            else:
                response = ConfirmationDialog().ask_yes_no(
                    self,
                    f"Do you want to use the last used resource from {latest_source}?",
                    "Use Last Resource?"
                )
            if response:
                ok, massage, device, parameters = self.ui.start_menu_controller.model.check_latest_source_available(
                    latest_source)
                if ok:
                    self.hide_ui_progress_generate_maps()
                    self.current_source_type = latest_source
                    self.is_video_playing = False
                    if latest_source == "media" and self.is_video_file(device):
                        self.is_video_playing = True
                    self.model.start_virtual_camera(latest_source, parameters, device)
                    if self.model.virtual_camera_model:
                        self.model.virtual_camera_model.record_time_updated.connect(self.update_record_timer)
                    self.process_generate_maps_thread(False)
                else:
                    ConfirmationDialog().warning(self, massage, "Resource Unavailable")
            else:
                self.ui.start_menu_controller.populate_camera_devices(refresh=True, first_time=True)
        else:
            self.ui.start_menu_controller.populate_camera_devices(refresh=True, first_time=True)

    def on_start_camera_clicked(self):
        if platform.system() == 'Linux':
            check = self.check_root()
            if not check:
                return None
        settings = self.get_selected_values()
        source = settings.get("source")
        device = settings.get("device")
        parameters = settings.get("parameter")
        if source == "camera":
            device_list = list(device)
            device = device_list[0]
        ok, massage = self.ui.start_menu_controller.model.check_source_available(source, device, parameters)
        if ok:
            self.hide_ui_progress_generate_maps()
            self.cache_model.update_cache(latest_source=source)
            self.is_video_playing = False
            if source == "media" and self.is_video_file(device):
                self.is_video_playing = True
            self.model.start_virtual_camera(source, parameters, device)
            if self.model.virtual_camera_model:
                self.model.virtual_camera_model.record_time_updated.connect(self.update_record_timer)
            self.process_generate_maps_thread(False)
        else:
            ConfirmationDialog().warning(self, massage, "Error starting camera")

    def on_change_camera_orientation(self, orientation):
        self.model.set_orientation_camera(orientation)
        self.hide_ui_progress_generate_maps()
        self.process_generate_maps_thread(False)
        self._on_menu_clicked("btn_camera_orientation", "left")
        self._on_menu_clicked("btn_camera_orientation", "left")
        self.ui.camera_orientation_menu_controller.set_orientation_from_value(orientation)

    def on_stop_camera_clicked(self, skip_confirmation=False):
        if getattr(self, '_is_stopping', False):
            return

        self._is_stopping = True
        try:
            if self.model.virtual_camera_model is None:
                return

            if not skip_confirmation:
                confirm = ConfirmationDialog.ask_yes_no(self, "Are you sure you want to stop the camera?")

                if not confirm:
                    return

            if self.model.virtual_camera_model and self.model.virtual_camera_model.isRunning():
                # Hentikan perekaman jika aktif
                if getattr(self.model, 'record_status', None) is not None:
                    event_loop = QEventLoop()
                    self.model.virtual_camera_model.recording_stopped.connect(
                        event_loop.quit)  # Tunggu sinyal 'recording_stopped'
                    self.model.virtual_camera_model.stop_recording()
                    # Tunggu sampai proses stop selesai
                    event_loop.exec()  # Mulai event loop dan tunggu sinyal

                # Hentikan worker dengan signal (lebih aman untuk thread)
                self.model.virtual_camera_model.stop()

                # Tunggu worker selesai
                self.model.virtual_camera_model.wait()

                # Reset UI setelah worker benar-benar berhenti
                # Bersihkan referensi worker
                self.model.virtual_camera_model.deleteLater()
                self.model.virtual_camera_model = None

                # Bersihkan UI terkait
                # self._first_load = False

            self.hide_ui_panels()
        except Exception as e:
            # Opsional: log error
            print(f"Error during camera stop: {e}")
        finally:
            self._is_stopping = False

    def default_menu_when_open(self, btn_name):
        if btn_name == 'btn_camera':
            self.on_camera_menu_clicked()
        if btn_name == 'btn_modes':
            self.on_modes_clicked()
        if btn_name == 'btn_camera_orientation':
            self.on_orientation_menu_clicked()
        if btn_name == 'btn_view':
            self.on_view_limit_clicked()
        if btn_name == 'btn_recorded':
            self.on_record_menu_clicked()
        if btn_name == 'btn_original_config':
            self.on_rotate_original_menu_clicked()
        if btn_name == 'btn_panorama_config':
            self.on_panorama_menu_clicked()
        if btn_name == 'btn_transformation':
            self.on_transform_clicked()
        if btn_name == 'btn_anypoint':
            self.on_anypoint_menu_clicked()

    def on_change_status_pause_view_limit(self, index_view):
        self.model.set_pause_view(index_view)
        self.on_view_limit_clicked()

    def on_move_view_list(self, view_number, direction):
        self.model.set_move_card(view_number, direction)
        self.on_view_limit_clicked()

    def on_view_limit_clicked(self):
        initial_limit = f"View Limit {self.model.virtual_camera_model.limit_anypoint_show}"
        view_config = self.model.virtual_camera_model.views_config
        self.ui.view_list_menu_controller.set_initial_limit(initial_limit, view_config)

    def on_camera_menu_clicked(self):
        status = self.model.virtual_camera_model.virtual_status
        self.ui.camera_view_menu_controller.set_style_pause_resume_button(status)

        width = self.model.virtual_camera_model.new_width
        height = self.model.virtual_camera_model.new_height
        resolution = f"{width}x{height}"
        self.ui.camera_view_menu_controller.set_combo_box_default(resolution)

    def on_modes_clicked(self):
        self.ui.modes_view_menu_controller.set_mode_from_value(self.model.virtual_camera_model.view_mode)
        self.ui.modes_view_menu_controller.set_panorama_show(self.model.virtual_camera_model.set_panorama_show)
        self.ui.modes_view_menu_controller.set_show_view_label(self.model.virtual_camera_model.set_identify_show)
        self.ui.modes_view_menu_controller.set_default_value_vertical_threshold(
            self.model.virtual_camera_model.slider_vertical)
        self.ui.modes_view_menu_controller.set_default_value_horizontal_threshold(
            self.model.virtual_camera_model.slider_horizontal)

    def on_orientation_menu_clicked(self):
        self.ui.camera_orientation_menu_controller.set_orientation_from_value(
            self.model.virtual_camera_model.placement_camera)

    def on_record_menu_clicked(self):
        self.ui.record_view_menu_controller.set_status_recording(self.model.virtual_camera_model.record_status)

    def on_anypoint_menu_clicked(self):
        self.update_current_data_anypoint()

    def on_panorama_menu_clicked(self):
        self.ui.panorama_setting_controller.set_original_panorama_image(
            self.model.virtual_camera_model.frame_fisheye,
            self.model.virtual_camera_model.maps_pano[0]
        )
        self.ui.panorama_setting_controller.set_panorama_settings(
            self.model.virtual_camera_model.views_config[0]
        )

    def on_transform_clicked(self):
        self.ui.trasform_setting_controller.load_perspective_view(
            self.model.virtual_camera_model.frame_fisheye,
            self.model.virtual_camera_model.maps,
            self.model.virtual_camera_model.views_config
        )

        # Update dropdown sesuai limit view saat ini
        current_limit = self.model.virtual_camera_model.limit_anypoint_show
        self.ui.trasform_setting_controller.update_limit_views(current_limit)

    def on_rotate_original_menu_clicked(self):
        self.ui.original_image_controller.set_value_rotation(
            self.model.virtual_camera_model.rotation_angle_original_frame)
        self.ui.original_image_controller.set_original_image(
            self.model.virtual_camera_model.frame_fisheye_before_rotate
        )

    def on_change_value_rotation(self, value):
        self.model.set_rotation_original_image(value)
        self.ui.original_image_controller.set_original_image(
            self.model.virtual_camera_model.frame_fisheye_before_rotate
        )

    def on_change_panorama_params(self, value: dict):
        self.model.set_params_panorama(value)
        self.ui.panorama_setting_controller.set_original_panorama_image(
            self.model.virtual_camera_model.frame_fisheye,
            self.model.virtual_camera_model.maps_pano[0]
        )

    def on_change_anypoint_params(self, index: int, value: dict):
        # update json + maps
        self.model.set_params_anypoint(index, value)

        # refresh thumbnail/preview
        self.update_current_data_anypoint()

    def on_change_anypoint_mode(self, index: int, mode: str):
        self.model.set_anypoint_mode(index, mode)
        self.update_current_data_anypoint()

    def on_change_label_anypoint(self, index: int, label: str, font_size: int, position: str):
        self.model.set_anypoint_label(index, label, font_size, position)
        self.update_current_data_anypoint()

    def update_current_data_anypoint(self):
        current_limit = self.model.virtual_camera_model.limit_anypoint_show
        self.ui.anypoint_view_controller.update_limit_views(current_limit)

        self.ui.anypoint_view_controller.set_anypoint_settings(
            self.model.virtual_camera_model.views_config
        )
        self.ui.anypoint_view_controller.set_original_fisheye_image(
            self.model.virtual_camera_model.frame_fisheye,
            self.model.virtual_camera_model.views_config,
            self.model.virtual_camera_model.maps,
            self.model.virtual_camera_model.generate8K,
            self.model.virtual_camera_model.moildev,
            self.model.virtual_camera_model.moildev_tmp
        )

    def on_view_clicked(self):
        self.ui.right_panel.show()
        self.ui.left_bar.show()
        self.ui.right_bar.show()
        self.ui.right_layout.setContentsMargins(100, 100, 100, 100)

    def open_anypoint_config(self, index=None):
        if index is not None:
            self.update_current_data_anypoint()
            self.ui.anypoint_view_controller.set_view_by_number(index)
        if self.active_menu_right != "btn_anypoint":
            self._on_menu_clicked("btn_anypoint", "right")

    def open_panorama_config(self):
        if self.active_menu_right != "btn_panorama_config":
            self._on_menu_clicked("btn_panorama_config", "right")

    @staticmethod
    def on_documentation_clicked():
        url = QUrl(
            "https://perseverance-tech-tw.github.io/video-conference-app-release")
        QDesktopServices.openUrl(url)

    def process_generate_maps_thread(self, worker_run=True):
        self._first_load = False
        if worker_run:
            self.model.virtual_camera_model.frame_processed.disconnect()
        self.model.virtual_camera_model.validate_resolution_maps()
        self.ui.video_container.hide()
        self.ui.dialog_loading.progress_bar.setValue(0)
        self.generate_maps_thread = GenerateMapsThreadModel(self.model.virtual_camera_model)
        self.generate_maps_thread.progress.connect(self.ui.dialog_loading.update_progress)
        self.generate_maps_thread.finished.connect(self.on_generate_finished)
        self.ui.dialog_loading.show()
        self.generate_maps_thread.start()

    def on_generate_finished(self):
        self.model.virtual_camera_model.frame_processed.connect(self.update_video_container)
        self.model.virtual_camera_model.check_pause_8K_first()
        if not hasattr(self, 'model') or not self.model.virtual_camera_model.isRunning():
            self.model.virtual_camera_model.error_signal.connect(self.handle_error)
            self.model.virtual_camera_model.start()

        if self.generate_maps_thread is not None:
            self.generate_maps_thread.deleteLater()
            self.generate_maps_thread = None

    def handle_error(self, error_message):
        """Handle errors emitted from the worker (e.g., camera unplug)."""
        print(error_message)
        logger.error(f"Error from worker: {error_message}")

        worker = self.model.virtual_camera_model

        # Stop worker safely if still running
        if worker is not None:
            try:
                if worker.isRunning():
                    worker.stop()
                    worker.wait()
            except Exception as e:
                logger.error(f"Error while stopping worker in handle_error: {e}")
            finally:
                try:
                    worker.deleteLater()
                except Exception:
                    pass
                self.model.virtual_camera_model = None

        self._first_load = True
        self.hide_ui_panels()

    def update_video_container(self, pixmap):
        """Update the QLabel with the processed frame."""  # Ambil ukuran center panel
        pixmap = self.resize_pixmap(pixmap)
        # Set pixmap ke video container
        self.ui.video_container.setPixmap(pixmap)
        self.ui.dialog_loading.hide()
        if not hasattr(self, "_first_load") or not self._first_load:
            if self.model.virtual_camera_model is not None:
                self.show_ui_panels()
                self._first_load = True

    def show_ui_panels(self):
        self.ui.start_panel.hide()
        self.ui.left_bar.show()
        self.ui.right_bar.show()
        self.ui.welcome_screen.hide()
        self.ui.video_container.show()
        self.ui.video_playback_container.show()
        if self.is_video_playing:
            self.ui.playback_container.show()
            self.ui.playback_control.show()
        else:
            self.ui.playback_container.hide()
        self.ui.video_container.show()

    def hide_ui_panels(self):
        self.ui.start_panel.show()
        self.ui.left_bar.hide()
        self.ui.right_bar.hide()
        self.ui.left_panel.hide()
        self.ui.right_panel.hide()
        self.ui.welcome_screen.show()
        self.ui.video_container.hide()
        self.ui.record_timer_overlay.hide()
        self.ui.video_playback_container.hide()
        self.ui.video_container.hide()
        self.new_width_main_frame = None
        self.new_height_main_frame = None
        self.grid_info_resized = None
        self.aspect_ratio = 0.9
        self._is_stopping = None
        self._first_load = False
        self.active_menu_left = None
        self.active_menu_right = None
        self.is_video_playing = False
        self.current_source_type = None
        self._set_all_menu_buttons_checked(False)

    def hide_ui_progress_generate_maps(self):
        self.ui.start_panel.hide()
        self.ui.left_bar.hide()
        self.ui.right_bar.hide()
        self.ui.right_panel.hide()
        self.ui.left_panel.hide()
        self.ui.welcome_screen.hide()
        self.ui.video_container.hide()

    def reset_cache_menu(self, confirm):
        if confirm:
            self.model.reset_cache()
            self.process_generate_maps_thread()

    def export_cache_menu(self):
        # Get the path to the config file
        cache_path = self.model.virtual_camera_model.cache_file
        cache_choosen_path = self.model.virtual_camera_model.choose_path_frame

        # === Ambil folder Downloads OS ===
        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")

        # Timestamp filename
        current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        destination_filename = f"view_config_{cache_choosen_path}_{current_time}.json"

        # Full default path = ~/Downloads/nama_file.json
        default_full_path = os.path.join(downloads_folder, destination_filename)
        # === File dialog dengan default folder Downloads ===
        destination_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Configuration",
            default_full_path,
            "JSON Files (*.json);;All Files (*)"
        )

        if destination_path:
            try:
                shutil.copy(cache_path, destination_path)
                ConfirmationDialog.success(self, "Configuration exported successfully!", "Export Success")
                return True
            except Exception as e:
                ConfirmationDialog.warning(self, f"Failed to export configuration: {str(e)}", "Export Error")
                return False
        else:
            return False

    def import_cache_menu(self):
        cache_path = self.model.virtual_camera_model.cache_file
        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        import_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Configuration",
            downloads_folder,
            "JSON Files (*.json);;All Files (*)"
        )

        if import_path:
            if not self.model.virtual_camera_model.cache_model.check_cache_validity(cache_path=import_path,
                                                                                    file_import=True):
                return ConfirmationDialog.warning(self, f"Failed to import configuration: invalid or outdated version.",
                                                  "Error")
            try:
                # Check if the old config exists and delete it
                if os.path.exists(cache_path):
                    os.remove(cache_path)

                # Rename the selected file to views_config.json in the cache directory
                shutil.copy(import_path, cache_path)

                self.model.virtual_camera_model.reload_views_config()

                self.process_generate_maps_thread()

                # Inform the user of success
                ConfirmationDialog.success(self, "Configuration imported successfully!", "Success")
            except Exception as e:
                # In case of an error
                ConfirmationDialog.warning(self, f"Failed to import configuration: {str(e)}", "Error")

    def _scale_grid_info(self, info: dict, sx: float, sy: float, offset_x: int = 0, offset_y: int = 0) -> dict:
        out = dict(info)
        out["each_width"] = max(1, int(round(info["each_width"] * sx)))
        out["each_height"] = max(1, int(round(info["each_height"] * sy)))
        out["start_x"] = int(round(info["start_x"] * sx)) + offset_x
        out["start_y"] = int(round(info["start_y"] * sy)) + offset_y
        # rows/cols/views_count tetap sama
        return out

    def resize_pixmap(self, pixmap: QPixmap) -> QPixmap:
        center_width = self.ui.center_panel.width()
        center_height = self.ui.center_panel.height()

        original_width = pixmap.width()
        original_height = pixmap.height()

        # Hitung aspek rasio (punyamu)
        aspect_ratio = original_width / original_height
        aspect_ratio = aspect_ratio * self.aspect_ratio

        self.new_width_main_frame = center_width
        self.new_height_main_frame = int(self.new_width_main_frame / aspect_ratio)

        if self.new_height_main_frame > center_height:
            new_height = center_height
            self.new_width_main_frame = int(new_height * aspect_ratio)

        resized_image = pixmap.toImage().scaled(
            self.new_width_main_frame, self.new_height_main_frame,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        resized_pixmap = QPixmap.fromImage(resized_image)

        # === hitung skala aktual berdasarkan hasil resize ===
        rw = resized_pixmap.width()
        rh = resized_pixmap.height()

        sx = rw / original_width
        sy = rh / original_height

        # (Opsional) kalau pixmap ditampilkan center di center_panel (ada padding)
        offset_x = (center_width - rw) // 2
        offset_y = (center_height - rh) // 2

        # === update grid_info baru setelah resize ===
        if hasattr(self.model.virtual_camera_model, "grid_info") and self.model.virtual_camera_model.grid_info:
            # grid dalam koordinat "gambar resized" saja:
            self.grid_info_resized = self._scale_grid_info(self.model.virtual_camera_model.grid_info, sx, sy)

            # atau kalau koordinat grid mau langsung cocok dengan koordinat klik di widget (pakai offset):
            # self.grid_info_resized = self._scale_grid_info(self.grid_info, sx, sy, offset_x, offset_y)

        return resized_pixmap

    def update_record_timer(self, time_str):
        """Slot untuk memperbarui waktu di overlay timer"""
        if hasattr(self.ui, 'record_timer_overlay'):
            self.ui.record_timer_overlay.setText(f"● REC {time_str}")

    def set_record_timer(self, value):
        if hasattr(self.ui, 'record_timer_overlay'):
            if value == "stop":
                self.ui.record_timer_overlay.hide()
            elif value == "record":
                self.ui.record_timer_overlay.show()
                self.ui.record_timer_overlay.move(20, 20)

    def _download_current_frame_with_resolution(self, resolution):
        """Handle the image saving based on the selected resolution and view index."""

        # Get the current image (pixmap) from the video label
        pixmap = self.ui.video_container.pixmap()
        if pixmap is None or pixmap.isNull():
            pixmap = self.ui.video_container.grab()  # Take a screenshot if no pixmap available

        if pixmap and not pixmap.isNull():
            # Resize the image according to the selected resolution
            width, height = map(int, resolution.split('x'))
            resized_pixmap = pixmap.scaled(width, height, Qt.KeepAspectRatio)  # Keep aspect ratio

            now = datetime.datetime.now()
            default_name = now.strftime("moil_meeting_%d_%m_%Y_%H_%M_%S.png")
            home = os.path.expanduser("~")
            downloads_folder = os.path.join(home, "Downloads")
            default_full_path = os.path.join(downloads_folder, default_name)
            # Ask user for the file path to save the resized image
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_full_path,
                                                       "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)")

            # If user selects a file path, save the image
            if file_path:
                resized_pixmap.save(file_path)  # Save the resized image
                ConfirmationDialog.success(self, f"Image saved as {file_path}", "Image Saved")
            else:
                ConfirmationDialog.warning(self, "Image saving was cancelled.", "Save Cancelled")
        else:
            ConfirmationDialog.warning(self, "No image available to save.", "No Image")

    def _download_original_frame(self):
        img = getattr(self.model.virtual_camera_model, "current_frame", None)
        if img is None:
            # handle gracefully
            logger.error("No Original Fisheye to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("original_fisheye_%d_%m_%Y_%H_%M_%S.png")

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Original Fisheye as",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if ok:
            ConfirmationDialog.success(self, f"Saved: {fn}", "Download Success")
        else:
            ConfirmationDialog.warning(self, f"Failed Save : {fn}", "Download Failed")

    def _download_adjust_panorama(self):
        img = getattr(self.model.virtual_camera_model, "panorama_image_adjust", None)
        if img is None:
            # handle gracefully
            logger.error("No panorama image to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("adjust_panorama_%d_%m_%Y_%H_%M_%S.png")

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Adjust Panorama As",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if ok:
            ConfirmationDialog.success(self, f"Saved: {fn}", "Download Adjusted Panorama")
        else:
            ConfirmationDialog.warning(self, f"Failed Save: {fn}", "Download Adjusted Panorama")

    def _download_panorama(self):
        img = getattr(self.model.virtual_camera_model, "panorama_image", None)
        if img is None:
            # handle gracefully
            logger.error("No panorama image to save.")
            return

        now = datetime.datetime.now()
        default_name = now.strftime("original_panorama_%d_%m_%Y_%H_%M_%S.png")

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Adjust Panorama As",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return  # user canceled

        # Ensure file has an extension that matches the selected filter
        ext_map = {
            "PNG": ".png",
            "JPEG": ".jpg",
            "BMP": ".bmp",
        }
        if os.path.splitext(fn)[1].lower() == "":
            for k, v in ext_map.items():
                if selected_filter.startswith(k):
                    fn += v
                    break

        # OpenCV expects BGR; saving directly is fine
        ok = cv2.imwrite(fn, img)
        if ok:
            ConfirmationDialog.success(self, f"Saved: {fn}", "Download Panorama")
        else:
            ConfirmationDialog.warning(self, f"Failed Save: {fn}", "Download Panorama")

    def _download_anypoint_single(self, index_1_based: int):
        """
        Simpan satu anypoint image sesuai index (1..8) dari worker.anypoint_image.
        """
        # pastikan state ada
        if getattr(self.model.virtual_camera_model, "anypoint_image", None) is None or getattr(self.model.virtual_camera_model, "grid_info", None) is None:
            ConfirmationDialog.warning(self, "Canvas/grid is not ready.", "Download Anypoint")
            return

        gi = self.model.virtual_camera_model.grid_info
        rows = int(gi["rows"])
        cols = int(gi["cols"])
        ew = int(gi["each_width"])
        eh = int(gi["each_height"])
        sx = int(gi.get("start_x", 0))
        sy = int(gi.get("start_y", 0))
        views_count = int(gi.get("views_count", rows * cols))

        # konversi 1-based → 0-based
        idx0 = int(index_1_based)

        # hitung baris/kolom (row-major)
        r = idx0 // cols
        c = idx0 % cols

        x1 = sx + c * ew
        y1 = sy + r * eh
        x2 = x1 + ew
        y2 = y1 + eh

        canvas = self.model.virtual_camera_model.anypoint_image
        H, W = canvas.shape[:2]
        # clamp supaya aman
        x1c, y1c = max(0, x1), max(0, y1)
        x2c, y2c = min(W, x2), min(H, y2)
        if x1c >= x2c or y1c >= y2c:
            ConfirmationDialog.warning(self, "ROI out of canvas!", "Download Anypoint")
            return

        # crop (copy saat save untuk menghindari perubahan saat loop terus jalan)
        cell = canvas[y1c:y2c, x1c:x2c].copy()

        # dialog simpan
        ts = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
        default_name = f"adjust_anypoint_{index_1_based}_{ts}.png"

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Simpan Anypoint View",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return

        ext = os.path.splitext(fn)[1].lower()
        if ext == "":
            if selected_filter.startswith("PNG"):
                fn += ".png"
            elif selected_filter.startswith("JPEG"):
                fn += ".jpg"
            elif selected_filter.startswith("BMP"):
                fn += ".bmp"
            else:
                fn += ".png"

        # pastikan uint8 BGR untuk OpenCV
        if cell.dtype != np.uint8:
            cell = np.clip(cell, 0, 255).astype(np.uint8)
        # kalau sumbernya RGB, convert: cell = cv2.cvtColor(cell, cv2.COLOR_RGB2BGR)

        ok = cv2.imwrite(fn, cell)
        if ok:
            ConfirmationDialog.success(self, f"Saved: {fn}", "Download Success")
        else:
            ConfirmationDialog.warning(self, f"Failed Save : {fn}", "Download Failed")

    def _download_anypoint_single_patrol(self, index_1_based: int):
        if getattr(self.model.virtual_camera_model, "anypoint_image", None) is None:
            ConfirmationDialog.warning(self, "Canvas is not ready", "Download Anypoint")
            return

        base = getattr(self.model.virtual_camera_model, "anypoint_image")

        H, W = base.shape[:2]

        ratio_anypoint_width = self.model.virtual_camera_model.slider_horizontal
        ratio_anypoint_width = round(ratio_anypoint_width, 2)
        target_width = int(W * ratio_anypoint_width)

        left_image = base[0:H, 0:target_width].copy()

        ts = datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")
        default_name = f"adjust_patrol_anypoint_{index_1_based}_{ts}.png"

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        fn, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Simpan Patrol Anypoint View",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )
        if not fn:
            return

        # Tentukan ekstensi
        ext = os.path.splitext(fn)[1].lower()
        if ext == "":
            if selected_filter.startswith("PNG"):
                fn += ".png"
            elif selected_filter.startswith("JPEG"):
                fn += ".jpg"
            elif selected_filter.startswith("BMP"):
                fn += ".bmp"
            else:
                fn += ".png"

        # Pastikan tipe & format
        if left_image.dtype != np.uint8:
            left_image = np.clip(left_image, 0, 255).astype(np.uint8)

        ok = cv2.imwrite(fn, left_image)
        if ok:
            ConfirmationDialog.success(self, f"Saved: {fn}", "Download Patrol Anypoint")
        else:
            ConfirmationDialog.warning(self, f"Failed Save: {fn}", "Download Patrol Anypoint")

    def delete_cache_when_reset(self, index):
        confirm = ConfirmationDialog.ask_yes_no(self, "Are you sure you want to reset perspective configuration?", "Confirm Reset")
        if confirm:
            self.model.set_point_transformation(index + 1, [])

    def closeEvent(self, event):
        """Menangani penutupan aplikasi dengan konfirmasi wajib."""

        if getattr(self, "_closing_in_progress", False):
            event.accept()
            return

        # Periksa apakah ada media
        has_media = (
                hasattr(self.model, 'virtual_camera_model') and
                self.model.virtual_camera_model is not None and
                getattr(self.model.virtual_camera_model, 'choose_path_frame', None) is not None and
                self.model.virtual_camera_model.choose_path_frame != ""
        )
        # Tampilkan dialog konfirmasi
        action = ConfirmationDialog.ask_exit_action(parent=self, has_media=has_media)

        if action == "cancel":
            logger.info("Close operation cancelled by user")
            event.ignore()
            return

        elif action == "export":
            logger.info("User selected Export option")
            try:
                success = self.export_cache_menu()  # pastikan ini mengembalikan bool
                if not success:
                    logger.warning("Export failed - preventing application close")
                    event.ignore()
                    return
                logger.info("Export completed successfully")
            except Exception as e:
                logger.error("Export error: %s", e)
                QMessageBox.warning(self, "Export Error", "Failed to export settings. Please try again.")
                event.ignore()
                return

        elif action == "auto":
            logger.info("User selected Auto Save option")
            try:
                logger.info("Auto save completed successfully")
            except Exception as e:
                logger.error("Auto save error: %s", e)
        event.accept()

    def on_limit_view_changed(self, limit: int):
        if hasattr(self.ui, 'anypoint_view_controller'):
            self.ui.anypoint_view_controller.update_limit_views(limit)

        if hasattr(self.ui, 'trasform_setting_controller'):
            self.ui.trasform_setting_controller.update_limit_views(limit)

    def check_and_initialize_dropdowns(self):
        if hasattr(self.model, 'virtual_camera_model') and self.model.virtual_camera_model:
            current_limit = self.model.virtual_camera_model.limit_anypoint_show
            self.on_limit_view_changed(current_limit)