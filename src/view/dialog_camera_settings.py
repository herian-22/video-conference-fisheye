import json
import os
import sys
from datetime import datetime
from functools import partial

import cv2
from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QDoubleSpinBox, QPushButton, QGridLayout, QSpacerItem, QSizePolicy, QDialog, QMenu,
    QFileDialog, QComboBox, QLabel, QMessageBox, QAbstractSpinBox, QWidget
)
from src.models.util.moilutils import MoilUtils
from src.models.process_frame_model import ProcessFrameModel
from src.models.config import get_icon
from src.models.cache_model import CacheModel
from PySide6.QtGui import QPixmap, QImage, QCloseEvent, QMouseEvent, QShortcut, QKeySequence
from PySide6.QtCore import Qt, QSize, QTimer, QSignalBlocker, QPoint, Signal
import logging
from src.models.styles import StyleManager
from src.view.InteractiveVideoLabel import InteractiveVideoLabel
from src.view.dialog_transformation import DialogTransformation
from src.view.dialog_camera_label import DialogCameraLabel
from src.controller.mouse_dialog_setting_controller import ClickableLabel
from src.models.config import get_icon, resource_path
from src.models.util.moildev import Moildev

logger = logging.getLogger(__name__)
LEFT_BUTTON = Qt.MouseButton.LeftButton 

class DraggableLabel(QLabel):
    dragging = Signal(QPoint)
    dragEnded = Signal()

    def __init__(self, *args, target=None, **kwargs):
        """
        target: QWidget yang MAU dipindah (contoh: instance QDialog).
        """
        super().__init__(*args, **kwargs)
        self._target = target         # <— penting
        self._dragging = False
        self._press_pos = QPoint()
        self._win_start = QPoint()
        try:
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        except AttributeError:
            self.setCursor(Qt.OpenHandCursor)

    def _local_pos(self, event):
        try:
            return event.position().toPoint()  # Qt6
        except AttributeError:
            return event.pos()                 # Qt5

    def _move_target(self, pos: QPoint):
        # Gerakkan HANYA target yang ditentukan
        w = self._target if self._target is not None else self.window()
        w.move(pos)

    def _target_widget(self):
        return self._target if self._target is not None else self.window()

    def mousePressEvent(self, event):
        if event.button() == LEFT_BUTTON:
            tw = self._target_widget()

            # Coba system-move pada TARGET (Wayland-friendly)
            wh = tw.windowHandle() if tw is not None else None
            if wh is not None:
                try:
                    if wh.startSystemMove():
                        event.accept()
                        return
                except TypeError:
                    # Overload lain
                    try:
                        from PySide6.QtGui import QCursor
                        wh.startSystemMove(QCursor.pos())
                        event.accept()
                        return
                    except Exception:
                        pass

            # Fallback manual (delta lokal, hanya ke target)
            self._dragging = True
            self._press_pos = self._local_pos(event)
            self._win_start = tw.pos()
            try:
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
            except AttributeError:
                self.setCursor(Qt.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging and (event.buttons() & LEFT_BUTTON):
            delta = self._local_pos(event) - self._press_pos
            self._move_target(self._win_start + delta)
            # opsional: masih emit posisi global (jika ada listener lain)
            try:
                from PySide6.QtGui import QCursor
                self.dragging.emit(QCursor.pos())
            except Exception:
                pass
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == LEFT_BUTTON:
            self._dragging = False
            try:
                self.setCursor(Qt.CursorShape.OpenHandCursor)
            except AttributeError:
                self.setCursor(Qt.OpenHandCursor)
            self.dragEnded.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)

class CameraSettingsForm(QDialog):
    def __init__(self, index=None, worker=None, ):
        super().__init__()
        self.setWindowFlags(Qt.WindowCloseButtonHint| Qt.FramelessWindowHint | Qt.CustomizeWindowHint)
        self.setStyleSheet("""
            QDialog {
                background-color: #222831;
                border: 2px solid #444;
                border-radius: 12px;
            }""" + StyleManager.TOOLTIP_STYLE)

        self.selected_resolution = False
        self.not_update_maps_directly = False
        self._drag_pos = None
        self.method = None
        self.is_h_flipped = None
        self.is_v_flipped = None
        self._previewing = None
        self.frame_rotation = None
        self.rotation_frame_exc = True
        self.views_config = None
        self.worker = worker  # Simpan worker
        self.index = index  # Simpan index dari DeviceCard
        self.maps = None
        self.current_frame = None
        self.is_handling_click = False
        self.is_dragging = False
        self.is_event_hover = None
        if self.worker.generate8K[self.index]:
            self.moildev = self.worker.moildev_tmp
        else:
            self.moildev = self.worker.moildev
        self.anypoint_mode = 1

        self.cache_model = CacheModel()
        self.view_config = self.worker.views_config[index]
        self.pause_view = self.view_config["pause_view"]
        self._drag_timer = QTimer(self)
        self._drag_timer.setSingleShot(True)
        self._drag_timer.timeout.connect(self._apply_drag_update)
        self._pending_drag = None
        self.resolutions = [
            ("Current Resolution", None),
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
        self.imageWidth, self.imageHeight = 4000, 3000
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.alpha_limit = 110
        self.x_limit = self.moildev.image_width
        self.y_limit = self.moildev.image_height

        # Layout utama
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 0, 20, 20)
        main_layout.setSpacing(10)

        # Judul
        self.title_label = DraggableLabel(f"View {index} Settings", parent=self, target=self)     # <— target yang akan dipindah: DIALOG ini, bukan main window)
        self.title_label.setStyleSheet("""
            QLabel {
                background-color: transparent;
                color: white;
                font-size: 18px;
                font-weight: bold;
                text-align: center;
                border-radius: 12px;
            }
        """)
        self.title_label.setFixedHeight(70)
        self.title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.title_label)

        # Layout untuk tampilan video
        video_layout = QHBoxLayout()
        video_layout.setSpacing(40)  # Atur jarak antar video

        # Anypoint View
        anypoint_layout = QVBoxLayout()
        anypoint_layout.setSpacing(5)

        anypoint_label = QLabel("Anypoint View")
        anypoint_label.setStyleSheet("""color: white; font-size: 14px; font-weight: bold;""")
        anypoint_label.setAlignment(Qt.AlignCenter)
        anypoint_label.setFixedHeight(30)

        self.anypoint_video = QLabel("Anypoint View Placeholder")
        self.anypoint_video = InteractiveVideoLabel(self)
        self.anypoint_video.setStyleSheet("""rgba(211, 211, 211, 0); border: 1px solid #000;""")
        self.anypoint_video.setFixedSize(640, 480)
        self.anypoint_video.setAlignment(Qt.AlignCenter)

        # Set a placeholder image (if needed)
        self.anypoint_video.setPixmap(QPixmap("path_to_image.jpg"))  # Example of setting an image

        # Connect the custom context menu event
        self.anypoint_video.setContextMenuPolicy(Qt.CustomContextMenu)
        self.anypoint_video.customContextMenuRequested.connect(self.show_context_menu)

        self.anypoint_video.scrolledUp.connect(self.on_scroll_up)
        self.anypoint_video.scrolledDown.connect(self.on_scroll_down)
        self.anypoint_video.dragDropped.connect(self.on_drag_drop)

        anypoint_layout.addWidget(anypoint_label)
        anypoint_layout.addWidget(self.anypoint_video)
        anypoint_layout.addStretch()
        video_layout.addLayout(anypoint_layout)

        # Original View
        original_layout = QVBoxLayout()
        original_layout.setSpacing(10)

        original_label = QLabel("Original View")
        original_label.setStyleSheet("""color: white; font-size: 14px; font-weight: bold;""")
        original_label.setAlignment(Qt.AlignCenter)
        original_label.setContentsMargins(0, 0, 0, 0)
        original_label.setFixedHeight(20)

        original_image_layout = QHBoxLayout()
        self.original_video = QLabel("Original View Placeholder")
        self.original_video = ClickableLabel()  # Menggunakan QLabel yang bisa diklik
        self.original_video.setStyleSheet("""background-color: #d3d3d3; border: 1px solid #000;""")
        self.original_video.setFixedSize(400, 300)
        self.original_video.setAlignment(Qt.AlignCenter)
        self.original_video.setScaledContents(True)
        # Hubungkan klik ke fungsi
        self.original_video.scrolledUp.connect(self.on_scroll_up)
        self.original_video.scrolledDown.connect(self.on_scroll_down)
        self.original_video.clicked.connect(self.handle_click_on_video)
        self.original_video.mouseDoubleClick.connect(self.on_double_click)
        self.original_video.mouseMoved.connect(self.handle_mouse_move)
        self.original_video.dragging.connect(self.on_dragging)
        self.original_video.mouseLeft.connect(self.reset_preview_inputs)
        original_image_layout.addStretch()
        original_image_layout.addWidget(self.original_video)
        original_image_layout.addStretch()

        original_layout.addWidget(original_label)
        # original_layout.addWidget(self.original_video)
        original_layout.addLayout(original_image_layout)
        video_layout.addLayout(original_layout)

        # Tambahkan layout video ke layout utama
        main_layout.addLayout(video_layout)

        # Layout bawah (kontrol dan navigasi)
        bottom_layout = QHBoxLayout()
        # bottom_layout.setSpacing(20)

        # Kontrol Parameter
        control_layout = QVBoxLayout()
        control_layout.setSpacing(5)
        full_controll_layout = QVBoxLayout()
        control_split_layout = QHBoxLayout()
        control_split_layout.setSpacing(20)
        control_split_layout.setContentsMargins(0, 0, 0, 0)
        control_left_layout = QVBoxLayout()
        control_right_layout = QVBoxLayout()
        control_left_layout.setSpacing(8)
        control_right_layout.setSpacing(8)
        control_split_layout.addLayout(control_left_layout)
        control_split_layout.addLayout(control_right_layout)
        control_split_layout.setStretch(0, 1)
        control_split_layout.setStretch(1, 1)
        full_controll_layout.addLayout(control_split_layout)
        control_split_layout.setStretchFactor(control_left_layout, 1)
        control_split_layout.setStretchFactor(control_right_layout, 1)

        # X input
        self.x_input = QDoubleSpinBox()  # Menyimpan referensi ke alpha_input
        self.x_input.setToolTip(    "X Coordinate (Horizontal Position)\n\n"
                                    "• Represents the horizontal pixel coordinate in the original image\n"
                                    "• Range: 0 to {self.x_limit} pixels\n"
                                    "• Corresponds to the horizontal position in the source image\n"
                                    "• Changing this value will automatically update Alpha and Beta angles\n"
                                    "• Click on the original view to set X coordinate directly")
        x_layout = QHBoxLayout()
        x_layout.setSpacing(5)  # Kurangi jarak antar elemen
        x_label = QLabel("x:")
        x_label.setToolTip(    "X Coordinate (Horizontal Position)\n\n"
                                "• Represents the horizontal pixel coordinate in the original image\n"
                                "• Range: 0 to {self.x_limit} pixels\n"
                                "• Corresponds to the horizontal position in the source image\n"
                                "• Changing this value will automatically update Alpha and Beta angles\n"
                                "• Click on the original view to set X coordinate directly")
        x_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        x_label.setMaximumWidth(50)
        self.x_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.x_input.setFixedWidth(80)
        self.x_input.setFixedHeight(30)
        self.x_input.setDecimals(2)  # Atur jumlah angka desimal
        self.x_input.setSingleStep(1)  # Langkah kenaikan/penurunan
        self.x_input.setStyleSheet(StyleManager.generate_spinbox_style())
        self.x_input.setRange(0, self.x_limit)
        x_layout.addWidget(x_label)
        x_layout.addWidget(self.x_input)
        control_left_layout.addLayout(x_layout)

        # Y input
        self.y_input = QDoubleSpinBox()  # Menyimpan referensi ke alpha_input
        self.y_input.setToolTip(    "Y Coordinate (Vertical Position)\n\n"
                                    "• Represents the vertical pixel coordinate in the original image\n"
                                    "• Range: 0 to {self.y_limit} pixels\n"
                                    "• Corresponds to the vertical position in the source image\n"
                                    "• Changing this value will automatically update Alpha and Beta angles\n"
                                    "• Click on the original view to set Y coordinate directly")
        y_layout = QHBoxLayout()
        y_layout.setSpacing(5)  # Kurangi jarak antar elemen
        y_label = QLabel("y:")
        y_label.setToolTip(    "Y Coordinate (Vertical Position)\n\n"
                                "• Represents the vertical pixel coordinate in the original image\n"
                                "• Range: 0 to {self.y_limit} pixels\n"
                                "• Corresponds to the vertical position in the source image\n"
                                "• Changing this value will automatically update Alpha and Beta angles\n"
                                "• Click on the original view to set Y coordinate directly")
        y_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        y_label.setMaximumWidth(50)
        self.y_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.y_input.setFixedWidth(80)
        self.y_input.setFixedHeight(30)
        self.y_input.setDecimals(2)
        self.y_input.setSingleStep(1)
        self.y_input.setStyleSheet(StyleManager.generate_spinbox_style())
        self.y_input.setRange(0, self.y_limit)
        y_layout.addWidget(y_label)
        y_layout.addWidget(self.y_input)
        control_left_layout.addLayout(y_layout)

        # Alpha
        self.alpha_input = QDoubleSpinBox()  # Menyimpan referensi ke alpha_input
        self.alpha_input.setToolTip(    "Alpha Angle (Field of View Direction)\n\n"
                                        "• Controls the vertical viewing direction in Tube Mode\n"
                                        "• Range: 0° to 110° from the optical center\n"
                                        "• 0°: Looking straight forward\n"
                                        "• 90°: Looking directly upward/downward\n"
                                        "• Higher values provide more extreme viewing angles")
        alpha_layout = QHBoxLayout()
        alpha_layout.setSpacing(5)  # Kurangi jarak antar elemen
        self.alpha_label = QLabel("alpha:")
        self.alpha_label.setToolTip(    "Alpha Angle (Field of View Direction)\n\n"
                                        "• Controls the vertical viewing direction in Tube Mode\n"
                                        "• Range: 0° to 110° from the optical center\n"
                                        "• 0°: Looking straight forward\n"
                                        "• 90°: Looking directly upward/downward\n"
                                        "• Higher values provide more extreme viewing angles")
        self.alpha_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        self.alpha_label.setMaximumWidth(50)
        self.alpha_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.alpha_input.setFixedWidth(80)
        self.alpha_input.setFixedHeight(30)
        self.alpha_input.setDecimals(2)  # Atur jumlah angka desimal
        if self.anypoint_mode == 1:
            self.alpha_input.setRange(0, self.alpha_limit)
        elif self.anypoint_mode == 2:
            self.alpha_input.setRange(-self.alpha_limit, self.alpha_limit)
        self.alpha_input.setSingleStep(1)  # Langkah kenaikan/penurunan
        self.alpha_input.setStyleSheet(StyleManager.generate_spinbox_style())
        alpha_layout.addWidget(self.alpha_label)
        alpha_layout.addWidget(self.alpha_input)
        control_left_layout.addLayout(alpha_layout)

        # Beta
        self.beta_input = QDoubleSpinBox()  # Menyimpan referensi ke beta_input
        self.beta_input.setToolTip(    "Beta Angle (Panoramic Rotation)\n\n"
                                        "• Controls the horizontal rotation around the optical center\n"
                                        "• Range: -359° to +359° (full circle)\n"
                                        "• 0°: Forward direction\n"
                                        "• 90°: Right side\n"
                                        "• 180°: Backward direction\n"
                                        "• -90°: Left side")
        beta_layout = QHBoxLayout()
        beta_layout.setSpacing(5)
        self.beta_label = QLabel("beta:")
        self.beta_label.setToolTip(    "Beta Angle (Panoramic Rotation)\n\n"
                                        "• Controls the horizontal rotation around the optical center\n"
                                        "• Range: -359° to +359° (full circle)\n"
                                        "• 0°: Forward direction\n"
                                        "• 90°: Right side\n"
                                        "• 180°: Backward direction\n"
                                        "• -90°: Left side")
        self.beta_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        self.beta_label.setMaximumWidth(50)
        self.beta_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.beta_input.setFixedWidth(80)
        self.beta_input.setFixedHeight(30)
        if self.anypoint_mode == 1:
            self.beta_input.setRange(-359, 359)  # Rentang nilai
        elif self.anypoint_mode == 2:
            self.beta_input.setRange(-self.alpha_limit, self.alpha_limit)
        self.beta_input.setDecimals(2)
        self.beta_input.setSingleStep(1)
        self.beta_input.setStyleSheet(StyleManager.generate_spinbox_style())
        beta_layout.addWidget(self.beta_label)
        beta_layout.addWidget(self.beta_input)
        control_left_layout.addLayout(beta_layout)

        self._x_backup = self.x_input.value()
        self._y_backup = self.y_input.value()
        self._alpha_backup = self.alpha_input.value()
        self._beta_backup = self.beta_input.value()

        # Zoom
        self.zoom_input = QDoubleSpinBox()
        self.zoom_input.setToolTip(    "Zoom Level (Magnification)\n\n"
                                        "• Controls the magnification of the anypoint view\n"
                                        "• Range: 1.0 to maximum (higher values = more zoom)\n"
                                        "• 1.0: No zoom (original size)\n"
                                        "• 2.0: 2x magnification\n"
                                        "• Higher values show more detail but smaller field of view\n"
                                        "• Use mouse wheel on anypoint view for quick adjustment")
        zoom_layout = QHBoxLayout()
        zoom_layout.setSpacing(5)
        zoom_label = QLabel("zoom:")
        zoom_label.setToolTip(    "Zoom Level (Magnification)\n\n"
                                "• Controls the magnification of the anypoint view\n"
                                "• Range: 1.0 to maximum (higher values = more zoom)\n"
                                "• 1.0: No zoom (original size)\n"
                                "• 2.0: 2x magnification\n"
                                "• Higher values show more detail but smaller field of view\n"
                                "• Use mouse wheel on anypoint view for quick adjustment")
        zoom_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        zoom_label.setMaximumWidth(50)
        self.alpha_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.zoom_input.setFixedWidth(80)
        self.zoom_input.setFixedHeight(30)
        self.zoom_input.setDecimals(2)
        self.zoom_input.setRange(1, sys.float_info.max)
        self.zoom_input.setSingleStep(0.5)
        self.zoom_input.setStyleSheet(StyleManager.generate_spinbox_style())

        zoom_layout.addWidget(zoom_label)
        zoom_layout.addWidget(self.zoom_input)
        control_left_layout.addLayout(zoom_layout)

        # Resolution
        resolution_layout = QHBoxLayout()
        self.resolution_label = QLabel("Resolution:")
        self.resolution_label.setToolTip("Set Resolution")
        self.resolution_label.setStyleSheet("color: white; font-size: 12px;")
        self.resolution_dropdown = QComboBox()
        self.resolution_dropdown.setToolTip("Set Resolution")
        self.resolution_dropdown.addItems([str(i) for i in ["4K", "8K"]])
        self.resolution_dropdown.setFixedWidth(50)
        self.resolution_dropdown.setToolTip("Set Resolution")
        self.resolution_dropdown.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        resolution_layout.addWidget(self.resolution_label)
        resolution_layout.addWidget(self.resolution_dropdown)
        control_left_layout.addLayout(resolution_layout)
        # Set default selected resolution based on worker state
        self.resolution_label.hide()
        self.resolution_dropdown.hide()
        # if getattr(self.worker, "generate8K", None) and self.worker.generate8K[self.index]:
        #     idx = self.resolution_dropdown.findText("8K")
        #     if idx != -1:
        #         self.resolution_dropdown.setCurrentIndex(idx)
        # else:
        #     idx = self.resolution_dropdown.findText("4K")
        #     if idx != -1:
        #         self.resolution_dropdown.setCurrentIndex(idx)
        # # Show/hide resolution selector based on eightKResolution flag
        # if getattr(self.worker, "eightKResolution", False):
        #     self.resolution_label.show()
        #     self.resolution_dropdown.show()
        # else:
        #     self.resolution_label.hide()
        #     self.resolution_dropdown.hide()


        # Crop Top
        self.crop_top_input = QDoubleSpinBox()
        self.crop_top_input.setToolTip(    "Crop Top (Remove from Top Edge)\n\n"
                                            "• Removes pixels from the top of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from top\n"
                                            "• 50%: Remove half of image height from top\n"
                                            "• Useful for removing unwanted areas or borders")
        self.crop_top_layout = QHBoxLayout()
        self.crop_top_layout.setSpacing(5)
        self.crop_top_label = QLabel("Crop Top:")
        self.crop_top_label.setToolTip(    "Crop Top (Remove from Top Edge)\n\n"
                                            "• Removes pixels from the top of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from top\n"
                                            "• 50%: Remove half of image height from top\n"
                                            "• Useful for removing unwanted areas or borders")
        self.crop_top_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        self.crop_top_label.setMaximumWidth(100)
        self.crop_top_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.crop_top_input.setFixedWidth(80)
        self.crop_top_input.setFixedHeight(30)
        self.crop_top_input.setDecimals(0)
        self.crop_top_input.setRange(0, 99)
        self.crop_top_input.setSingleStep(1)
        self.crop_top_input.setStyleSheet(StyleManager.generate_spinbox_style())
        self.crop_top_layout.addWidget(self.crop_top_label)
        self.crop_top_layout.addWidget(self.crop_top_input)
        control_right_layout.addLayout(self.crop_top_layout)

        # Crop Left
        self.crop_left_input = QDoubleSpinBox()
        self.crop_left_input.setToolTip(    "Crop Left (Remove from Left Edge)\n\n"
                                            "• Removes pixels from the left side of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from left\n"
                                            "• 50%: Remove half of image width from left\n"
                                            "• Label changes to 'Crop Right' when horizontal flip is active")
        self.crop_left_layout = QHBoxLayout()
        self.crop_left_layout.setSpacing(5)
        self.crop_left_label = QLabel("Crop Left:")
        self.crop_left_label.setToolTip(    "Crop Left (Remove from Left Edge)\n\n"
                                            "• Removes pixels from the left side of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from left\n"
                                            "• 50%: Remove half of image width from left\n"
                                            "• Label changes to 'Crop Right' when horizontal flip is active")
        self.crop_left_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        self.crop_left_label.setMaximumWidth(100)
        self.crop_left_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.crop_left_input.setFixedWidth(80)
        self.crop_left_input.setFixedHeight(30)
        self.crop_left_input.setDecimals(0)
        self.crop_left_input.setRange(0, 99)
        self.crop_left_input.setSingleStep(1)
        self.crop_left_input.setStyleSheet(StyleManager.generate_spinbox_style())
        self.crop_left_layout.addWidget(self.crop_left_label)
        self.crop_left_layout.addWidget(self.crop_left_input)
        control_right_layout.addLayout(self.crop_left_layout)

        # Crop Right
        self.crop_right_input = QDoubleSpinBox()
        self.crop_right_input.setToolTip(    "Crop Right (Remove from Right Edge)\n\n"
                                            "• Removes pixels from the right side of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from right\n"
                                            "• 50%: Remove half of image width from right\n"
                                            "• Label changes to 'Crop Left' when horizontal flip is active\n"
                                            "• Total horizontal crop (left + right) cannot exceed 99%")
        self.crop_right_layout = QHBoxLayout()
        self.crop_right_layout.setSpacing(5)
        self.crop_right_label = QLabel("Crop Right:")
        self.crop_right_label.setToolTip(    "Crop Right (Remove from Right Edge)\n\n"
                                            "• Removes pixels from the right side of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from right\n"
                                            "• 50%: Remove half of image width from right\n"
                                            "• Label changes to 'Crop Left' when horizontal flip is active\n"
                                            "• Total horizontal crop (left + right) cannot exceed 99%")
        self.crop_right_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        self.crop_right_label.setMaximumWidth(100)
        self.crop_right_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.crop_right_input.setFixedWidth(80)
        self.crop_right_input.setFixedHeight(30)
        self.crop_right_input.setDecimals(0)
        self.crop_right_input.setRange(0, 99)
        self.crop_right_input.setSingleStep(1)
        self.crop_right_input.setStyleSheet(StyleManager.generate_spinbox_style())
        self.crop_right_layout.addWidget(self.crop_right_label)
        self.crop_right_layout.addWidget(self.crop_right_input)
        control_right_layout.addLayout(self.crop_right_layout)

        # Crop Bottom
        self.crop_bottom_input = QDoubleSpinBox()
        self.crop_bottom_input.setToolTip(    "Crop Bottom (Remove from Bottom Edge)\n\n"
                                                "• Removes pixels from the bottom of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from bottom\n"
                                                "• 50%: Remove half of image height from bottom\n"
                                                "• Total vertical crop (top + bottom) cannot exceed 99%")
        self.crop_bottom_layout = QHBoxLayout()
        self.crop_bottom_layout.setSpacing(5)
        self.crop_bottom_label = QLabel("Crop Bottom:")
        self.crop_bottom_label.setToolTip(    "Crop Bottom (Remove from Bottom Edge)\n\n"
                                                "• Removes pixels from the bottom of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from bottom\n"
                                                "• 50%: Remove half of image height from bottom\n"
                                                "• Total vertical crop (top + bottom) cannot exceed 99%")
        self.crop_bottom_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        self.crop_bottom_label.setMaximumWidth(100)
        self.crop_bottom_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.crop_bottom_input.setFixedWidth(80)
        self.crop_bottom_input.setFixedHeight(30)
        self.crop_bottom_input.setDecimals(0)
        self.crop_bottom_input.setRange(0, 99)
        self.crop_bottom_input.setSingleStep(1)
        self.crop_bottom_input.setStyleSheet(StyleManager.generate_spinbox_style())
        self.crop_bottom_layout.addWidget(self.crop_bottom_label)
        self.crop_bottom_layout.addWidget(self.crop_bottom_input)
        control_right_layout.addLayout(self.crop_bottom_layout)

        # Rotate
        self.rotate_input = QDoubleSpinBox()
        self.rotate_input.setToolTip(    "Rotate Original Image\n\n"
                                        "• Rotates the source image before anypoint transformation\n"
                                        "• Range: 0° to 360°\n"
                                        "• 0°: Original orientation\n"
                                        "• 90°: Quarter turn clockwise\n"
                                        "• 180°: Upside down\n"
                                        "• 270°: Three-quarter turn clockwise\n"
                                        "• Applied to the input image before any processing")
        rotate_layout = QHBoxLayout()
        rotate_layout.setSpacing(5)
        rotate_label = QLabel("Rotate Original:")
        rotate_label.setToolTip(    "Rotate Original Image\n\n"
                                    "• Rotates the source image before anypoint transformation\n"
                                    "• Range: 0° to 360°\n"
                                    "• 0°: Original orientation\n"
                                    "• 90°: Quarter turn clockwise\n"
                                    "• 180°: Upside down\n"
                                    "• 270°: Three-quarter turn clockwise\n"
                                    "• Applied to the input image before any processing")
        rotate_label.setMaximumWidth(100)
        rotate_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        self.rotate_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.rotate_input.setFixedWidth(80)
        self.rotate_input.setFixedHeight(30)
        self.rotate_input.setDecimals(2)
        self.rotate_input.setRange(-360.0, 360.0)
        self.rotate_input.setSingleStep(1)
        self.rotate_input.setStyleSheet(StyleManager.generate_spinbox_style())
        rotate_layout.addWidget(rotate_label)
        rotate_layout.addWidget(self.rotate_input)
        control_right_layout.addLayout(rotate_layout)

        bottom_layout.addLayout(control_split_layout)

        # Rotate Anypoint View
        self.rotate_anypoint_input = QDoubleSpinBox()
        self.rotate_anypoint_input.setToolTip(    "Rotate Anypoint Result\n\n"
                                                    "• Rotates the final anypoint view output\n"
                                                    "• Range: -360° to +360°\n"
                                                    "• Positive values: Rotate clockwise\n"
                                                    "• Negative values: Rotate counter-clockwise\n"
                                                    "• 0°: No rotation applied to result\n"
                                                    "• Useful for fine-tuning the output orientation")
        rotate_anypoint_layout = QHBoxLayout()
        # rotate_anypoint_layout.setSpacing(5)
        rotate_anypoint_label = QLabel("Rotate Result:")
        rotate_anypoint_label.setToolTip(    "Rotate Anypoint Result\n\n"
                                            "• Rotates the final anypoint view output\n"
                                            "• Range: -360° to +360°\n"
                                            "• Positive values: Rotate clockwise\n"
                                            "• Negative values: Rotate counter-clockwise\n"
                                            "• 0°: No rotation applied to result\n"
                                            "• Useful for fine-tuning the output orientation")
        rotate_anypoint_label.setStyleSheet("""font-size: 12px; padding: 2px; margin: 0px; font-weight: 800;""")
        # rotate_anypoint_label.setMaximumWidth(70)
        self.rotate_anypoint_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.rotate_anypoint_input.setFixedWidth(80)
        self.rotate_anypoint_input.setFixedHeight(30)
        self.rotate_anypoint_input.setDecimals(0)
        self.rotate_anypoint_input.setRange(-360, 360)
        self.rotate_anypoint_input.setSingleStep(1)
        self.rotate_anypoint_input.setStyleSheet(StyleManager.generate_spinbox_style())
        rotate_anypoint_layout.addStretch()
        rotate_anypoint_layout.addWidget(rotate_anypoint_label)
        rotate_anypoint_layout.addWidget(self.rotate_anypoint_input)
        rotate_anypoint_layout.addStretch()
        full_controll_layout.addLayout(rotate_anypoint_layout)
        bottom_layout.addLayout(full_controll_layout)

        # Navigasi
        full_nav_layout = QVBoxLayout()
        top_nav_layout = QHBoxLayout()
        top_nav_layout.addStretch(1)
        bottom_nav_layout = QHBoxLayout()
        bottom_nav_layout.addStretch(1)
        nav_layout = QGridLayout()
        nav_layout.setHorizontalSpacing(2)
        nav_layout.setVerticalSpacing(2)
        up_button = QPushButton()
        up_button.setToolTip("Move Up")
        up_button.setIcon(get_icon("up"))
        up_button.setIconSize(QSize(30, 30))
        up_button.setStyleSheet(
            """background-color: #00473E; color: white; font-size: 14px; padding: 10px; border-radius: 4px;""")
        down_button = QPushButton()
        down_button.setToolTip("Move Down")
        down_button.setIcon(get_icon("down"))
        down_button.setIconSize(QSize(30, 30))
        down_button.setStyleSheet(
            """background-color: #00473E; color: white; font-size: 14px; padding: 4px; border-radius: 4px;""")
        left_button = QPushButton()
        left_button.setToolTip("Move Left")
        left_button.setIcon(get_icon("left"))
        left_button.setIconSize(QSize(30, 30))
        left_button.setStyleSheet(
            """background-color: #00473E; color: white; font-size: 14px; padding: 10px; border-radius: 4px;""")
        right_button = QPushButton()
        right_button.setToolTip("Move Right")
        right_button.setIcon(get_icon("right"))
        right_button.setIconSize(QSize(30, 30))
        right_button.setStyleSheet(
            """background-color: #00473E; color: white; font-size: 14px; padding: 10px; border-radius: 4px;""")
        center_button = QPushButton()
        center_button.setToolTip("Center Position")
        center_button.setIcon(get_icon("center"))
        center_button.setIconSize(QSize(20, 20))
        center_button.setStyleSheet(
            """background-color: #00473E; color: white; font-size: 14px; padding: 10px; border-radius: 4px;""")

        for button in [up_button, down_button, left_button, right_button, center_button]:
            button.setFixedSize(35, 35)

        center_button.setObjectName("center_button")
        center_button.clicked.connect(self.onclick_anypoint_navigator)
        up_button.setObjectName("up_button")
        up_button.clicked.connect(self.onclick_anypoint_navigator)
        down_button.setObjectName("down_button")
        down_button.clicked.connect(self.onclick_anypoint_navigator)
        left_button.setObjectName("left_button")
        left_button.clicked.connect(self.onclick_anypoint_navigator)
        right_button.setObjectName("right_button")
        right_button.clicked.connect(self.onclick_anypoint_navigator)

        nav_layout.addWidget(up_button, 0, 1)
        nav_layout.addWidget(left_button, 1, 0)
        nav_layout.addWidget(center_button, 1, 1)
        nav_layout.addWidget(right_button, 1, 2)
        nav_layout.addWidget(down_button, 2, 1)

        full_nav_layout.addLayout(top_nav_layout)
        full_nav_layout.addLayout(nav_layout)
        full_nav_layout.addLayout(bottom_nav_layout)

        # Mode Toggle: M1 / M2
        mode_layout = QVBoxLayout()

        # label
        label_mode_layout = QHBoxLayout()
        self.mode_label = QLabel("Anypoint Mode:")

        button_mode_layout = QHBoxLayout()
        button_mode_layout.setSpacing(10)
        button_mode_layout.addStretch()

        self.m1_button = QPushButton("Tube Mode")
        self.m1_button.setToolTip("Set Anypoint Mode to Tube Mode where Alpha is 0 to 110 and Beta is -359 to 359")
        self.m2_button = QPushButton("Car Mode")
        self.m2_button.setToolTip("Set Anypoint Mode to Car Mode where Pitch and Yaw are -110 to 110")

        # Gaya tombol toggle
        self.toggle_button_style_active = """
            QPushButton {
                background-color: #28a745;
                color: white;
                font-size: 12px;
                padding: 8px;
                border-radius: 6px;
                font-weight: bold;
            }
        """

        self.toggle_button_style_inactive = """
            QPushButton {
                background-color: #808080;
                color: #000000;
                font-size: 12px;
                padding: 8px;
                border-radius: 6px;
            }
        """

        self.m1_button.setFixedSize(80, 30)
        self.m2_button.setFixedSize(70, 30)

        self.m1_button.clicked.connect(self.set_mode_m1)
        self.m2_button.clicked.connect(self.set_mode_m2)

        label_mode_layout.addStretch()
        label_mode_layout.addWidget(self.mode_label)
        label_mode_layout.addStretch()
        button_mode_layout.addWidget(self.m1_button)
        button_mode_layout.addWidget(self.m2_button)
        mode_layout.addLayout(label_mode_layout)
        mode_layout.addLayout(button_mode_layout)
        mode_layout.addStretch()

        # Tambahkan ke full_nav_layout (di bawah nav_layout)
        full_nav_layout.addLayout(mode_layout)

        bottom_layout.addLayout(full_nav_layout)

        # Tambahkan spacer di kanan bawah
        bottom_layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # Tambahkan layout bawah ke layout utama
        original_layout.addLayout(bottom_layout)
        self.load_initial_values()
        self.check_pause()
        self.update_crop_labels()
        self.update_input_fields_from_controller()
        self.x_input.setKeyboardTracking(False)
        self.y_input.setKeyboardTracking(False)
        self.x_input.valueChanged.connect(self.on_input_changed)
        self.y_input.valueChanged.connect(self.on_input_changed)
        self._setup_idle_finish(self.x_input)
        self._setup_idle_finish(self.y_input)

        self.alpha_input.valueChanged.connect(self.on_input_changed)
        self.beta_input.valueChanged.connect(self.on_input_changed)
        self.zoom_input.valueChanged.connect(self.on_input_changed)
        self.crop_top_input.valueChanged.connect(self.on_input_changed)
        self.crop_bottom_input.valueChanged.connect(self.on_input_changed)
        self.crop_right_input.valueChanged.connect(self.on_input_changed)
        self.crop_left_input.valueChanged.connect(self.on_input_changed)
        self.rotate_input.valueChanged.connect(self.on_input_changed)
        self.rotate_anypoint_input.valueChanged.connect(self.on_input_changed)
        self.resolution_dropdown.currentTextChanged.connect(self.on_resolution_changed)

        # Tambahkan original container (yang sekarang berisi video dan controls) ke video_layout
        video_layout.addLayout(original_layout)

        # Tambahkan video_layout ke main_layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.setContentsMargins(0, 20, 0, 0)

        self.button_style_primary = """
            QPushButton {
                background-color: #00473E;
                color: white;
                font-size: 14px;
                padding: 11px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #00735C;
            }
            """

        self.button_style_danger = """
                    QPushButton {
                        background-color: #8A0000;
                        color: white;
                        font-size: 14px;
                        padding: 11px;
                        border-radius: 10px;
                    }
                     QPushButton:hover {
                        background-color: #FF4C4C;
                    }
                    QPushButton:pressed {
                        background-color: #CC0000;
                    }
                    """

        # Play/Pause Button
        self.play_button = QPushButton()
        self.play_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.play_button.setToolTip("Play/Pause View")
        self.play_button.hide()

        # Flip Horizontal Button
        self.flip_h_button = QPushButton("Flip Horizontal")
        self.flip_h_button.setToolTip("Flip View Horizontally")
        self.flip_h_button.setIcon(get_icon("flip_h"))
        self.flip_h_button.setIconSize(QSize(16, 16))
        self.flip_h_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.flip_h_button.clicked.connect(self.flip_horizontal)

        # Flip Vertical Button
        self.flip_v_button = QPushButton("Flip Vertical")
        self.flip_v_button.setToolTip("Flip View Vertically")
        self.flip_v_button.setIcon(get_icon("flip_v"))
        self.flip_v_button.setIconSize(QSize(16, 16))
        self.flip_v_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.flip_v_button.clicked.connect(self.flip_vertical)

        # Reset Flip Button
        self.flip_reset_button = QPushButton("Reset Flip")
        self.flip_reset_button.setToolTip("Reset Flip Transformations")
        self.flip_reset_button.setIcon(get_icon("refresh"))
        self.flip_reset_button.setIconSize(QSize(16, 16))
        self.flip_reset_button.setStyleSheet(self.button_style_danger + StyleManager.TOOLTIP_STYLE)
        self.flip_reset_button.clicked.connect(self.flip_reset)

        # Transformation Button
        self.transformation_button = QPushButton("Transformation")
        self.transformation_button.setToolTip("Open Transformation Dialog")
        self.transformation_button.setIcon(get_icon("transform"))
        self.transformation_button.setIconSize(QSize(16, 16))
        self.transformation_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.transformation_button.clicked.connect(lambda: self.show_transformation_dialog(index - 1))

        # Lock AI Button
        self.lock_ai_button = QPushButton("Lock AI")
        self.lock_ai_button.setToolTip("Lock/Unlock AI Tracking")
        self.lock_ai_button.setIcon(get_icon("lock_open_dark"))
        self.lock_ai_button.setIconSize(QSize(16, 16))
        self.lock_ai_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.lock_ai_button.clicked.connect(self.toggle_lock)

        # camera label button
        self.camera_label_button = QPushButton("Edit Label")
        self.camera_label_button.setToolTip("Edit Camera Label")
        self.camera_label_button.setIcon(get_icon("label"))
        self.camera_label_button.setIconSize(QSize(16, 16))
        self.camera_label_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)
        self.camera_label_button.clicked.connect(self.show_camera_label_dialog)

        self.close_button = QPushButton("Close")
        self.close_button.setToolTip("Close")
        self.close_button.setFixedSize(100, 36)  # sesuaikan kalau mau lebih kecil/besar
        self.close_button.setStyleSheet(self.button_style_danger + StyleManager.TOOLTIP_STYLE)
        self.close_button.clicked.connect(self.reject)

        # OK button
        self.ok_button = QPushButton("OK")
        self.ok_button.setFixedWidth(100)
        self.ok_button.setStyleSheet(self.button_style_primary)
        self.ok_button.clicked.connect(self.accept)
        # button_layout.addWidget(self.ok_button)

        # Cancel button
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(100)
        self.cancel_button.setStyleSheet(self.button_style_primary)
        self.cancel_button.clicked.connect(self.reject)
        # button_layout.addWidget(self.cancel_button)

        # Tambahkan tombol ke layout
        button_layout.addWidget(self.play_button)
        button_layout.addWidget(self.flip_h_button)
        button_layout.addWidget(self.flip_v_button)
        button_layout.addWidget(self.flip_reset_button)
        button_layout.addWidget(self.transformation_button)
        button_layout.addWidget(self.lock_ai_button)
        button_layout.addWidget(self.camera_label_button)
        button_layout.addStretch()
        button_layout.addWidget(self.close_button) 
        # button_layout.addWidget(self.cancel_button)
        # button_layout.addWidget(self.ok_button)
        # Tambahkan layout tombol ke main layout
        self.update_play_button()
        main_layout.addLayout(button_layout)
        self.check_toggle_lock()
        self.set_default_mode()
        self.update_maps_anypoint()
        self.update_frame(self.worker.current_frame)

        sc_exit = QShortcut(QKeySequence("Esc"), self)
        sc_exit.activated.connect(lambda: self.closeEvent(QCloseEvent()))

    def check_pause(self):
        pause_view = self.views_config[self.index]["pause_view"]
        if pause_view:
            self.moildev = Moildev.Moildev((resource_path('models/util/camera_parameters.json')), self.views_config[self.index]["name_parameter_pause"])
        else:
            if self.worker.generate8K[self.index]:
                self.moildev = self.worker.moildev_tmp
            else:
                self.moildev = self.worker.moildev

        self.x_limit = self.moildev.image_width
        self.y_limit = self.moildev.image_height

        self.x_input.setRange(0.0, self.x_limit)
        self.y_input.setRange(0.0, self.y_limit)

    def update_crop_labels(self):
        # Cek apakah flip horizontal atau vertical aktif
        view = self.worker.views_config[self.index]
        horizontal_flip = view["horizontal_flip"]
        vertical_flip = view["vertical_flip"]

        # --- Logika untuk Horizontal Flip ---
        # Hanya tukar nilai jika statusnya BERUBAH
        if horizontal_flip != self.is_h_flipped:
            # Perbarui status tersimpan
            self.is_h_flipped = horizontal_flip

        # --- Logika untuk Vertical Flip ---
        # Hanya tukar nilai jika statusnya BERUBAH
        if vertical_flip != self.is_v_flipped:
            # Perbarui status tersimpan
            self.is_v_flipped = vertical_flip

        # --- Perbarui Teks Label berdasarkan status AKHIR ---
        # Ini berjalan setiap kali fungsi dipanggil untuk memastikan label selalu benar
        self.crop_left_label.setText("Crop Right:" if self.is_h_flipped else "Crop Left:")
        self.crop_right_label.setText("Crop Left:" if self.is_h_flipped else "Crop Right:")
        self.crop_left_label.setToolTip(        "Crop Right (Remove from Right Edge)\n\n"
                                                "• Removes pixels from the right side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from right\n"
                                                "• 50%: Remove half of image width from right\n"
                                                "• Label changes to 'Crop Left' when horizontal flip is active\n"
                                                "• Total horizontal crop (left + right) cannot exceed 99%" if self.is_h_flipped 
                                                else 
                                                "Crop Left (Remove from Left Edge)\n\n"
                                                "• Removes pixels from the left side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from left\n"
                                                "• 50%: Remove half of image width from left\n"
                                                "• Label changes to 'Crop Right' when horizontal flip is active")
        self.crop_right_label.setToolTip(       "Crop Left (Remove from Left Edge)\n\n"
                                                "• Removes pixels from the left side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from left\n"
                                                "• 50%: Remove half of image width from left\n"
                                                "• Label changes to 'Crop Right' when horizontal flip is active" if self.is_h_flipped 
                                                else     
                                                "Crop Right (Remove from Right Edge)\n\n"
                                                "• Removes pixels from the right side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from right\n"
                                                "• 50%: Remove half of image width from right\n"
                                                "• Label changes to 'Crop Left' when horizontal flip is active\n"
                                                "• Total horizontal crop (left + right) cannot exceed 99%")
        self.crop_left_input.setToolTip(    "Crop Right (Remove from Right Edge)\n\n"
                                                "• Removes pixels from the right side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from right\n"
                                                "• 50%: Remove half of image width from right\n"
                                                "• Label changes to 'Crop Left' when horizontal flip is active\n"
                                                "• Total horizontal crop (left + right) cannot exceed 99%" if self.is_h_flipped 
                                                else 
                                                "Crop Left (Remove from Left Edge)\n\n"
                                                "• Removes pixels from the left side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from left\n"
                                                "• 50%: Remove half of image width from left\n"
                                                "• Label changes to 'Crop Right' when horizontal flip is active")
        self.crop_right_input.setToolTip(    "Crop Left (Remove from Left Edge)\n\n"
                                                "• Removes pixels from the left side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from left\n"
                                                "• 50%: Remove half of image width from left\n"
                                                "• Label changes to 'Crop Right' when horizontal flip is active" if self.is_h_flipped 
                                                else     
                                                "Crop Right (Remove from Right Edge)\n\n"
                                                "• Removes pixels from the right side of the image\n"
                                                "• Range: 0 to 99%\n"
                                                "• 0%: No cropping from right\n"
                                                "• 50%: Remove half of image width from right\n"
                                                "• Label changes to 'Crop Left' when horizontal flip is active\n"
                                                "• Total horizontal crop (left + right) cannot exceed 99%")

        self.crop_top_label.setText("Crop Bottom:" if self.is_v_flipped else "Crop Top:")
        self.crop_bottom_label.setText("Crop Top:" if self.is_v_flipped else "Crop Bottom:")
        self.crop_top_label.setToolTip(    "Crop Bottom (Remove from Bottom Edge)\n\n"
                                            "• Removes pixels from the bottom of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from bottom\n"
                                            "• 50%: Remove half of image height from bottom\n"
                                            "• Total vertical crop (top + bottom) cannot exceed 99%" if self.is_v_flipped 
                                            else 
                                            "Crop Top (Remove from Top Edge)\n\n"
                                            "• Removes pixels from the top of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from top\n"
                                            "• 50%: Remove half of image height from top\n"
                                            "• Useful for removing unwanted areas or borders")
        self.crop_bottom_label.setToolTip(  "Crop Top (Remove from Top Edge)\n\n"
                                            "• Removes pixels from the top of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from top\n"
                                            "• 50%: Remove half of image height from top\n"
                                            "• Useful for removing unwanted areas or borders" if self.is_v_flipped 
                                            else 
                                            "Crop Bottom (Remove from Bottom Edge)\n\n"
                                            "• Removes pixels from the bottom of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from bottom\n"
                                            "• 50%: Remove half of image height from bottom\n"
                                            "• Total vertical crop (top + bottom) cannot exceed 99%")
        self.crop_top_input.setToolTip(     "Crop Bottom (Remove from Bottom Edge)\n\n"
                                            "• Removes pixels from the bottom of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from bottom\n"
                                            "• 50%: Remove half of image height from bottom\n"
                                            "• Total vertical crop (top + bottom) cannot exceed 99%" if self.is_v_flipped 
                                            else 
                                            "Crop Top (Remove from Top Edge)\n\n"
                                            "• Removes pixels from the top of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from top\n"
                                            "• 50%: Remove half of image height from top\n"
                                            "• Useful for removing unwanted areas or borders")
        self.crop_bottom_input.setToolTip("Crop Top (Remove from Top Edge)\n\n"
                                            "• Removes pixels from the top of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from top\n"
                                            "• 50%: Remove half of image height from top\n"
                                            "• Useful for removing unwanted areas or borders" if self.is_v_flipped 
                                            else 
                                            "Crop Bottom (Remove from Bottom Edge)\n\n"
                                            "• Removes pixels from the bottom of the image\n"
                                            "• Range: 0 to 99%\n"
                                            "• 0%: No cropping from bottom\n"
                                            "• 50%: Remove half of image height from bottom\n"
                                            "• Total vertical crop (top + bottom) cannot exceed 99%")

    def update_play_button(self):
        """
        Function to update the Play/Pause button's
        appearance based on the pause_view status
        """
        if self.pause_view:
            self.play_button.setText("Play")
            self.play_button.setIcon(get_icon("start"))
            self.play_button.setIconSize(QSize(16, 16))
        else:
            self.play_button.setText("Pause")
            self.play_button.setIcon(get_icon("pause"))
            self.play_button.setIconSize(QSize(16, 16))

        self.play_button.clicked.connect(self.toggle_play_pause)

    def toggle_play_pause(self):
        """
        Function to handle the Play/Pause button click event
        It will call pause_resume_specific_view to toggle the status
        """
        if self.play_button.text() == "Play":
            # Jika tombol Play diklik, ubah status tampilan ke 'resume'
            self.pause_resume_specific_view(self.index, status=False)
            self.play_button.setText("Pause")
            self.play_button.setIcon(get_icon("pause"))
            self.play_button.setIconSize(QSize(16, 16))
        else:
            # Jika tombol Pause diklik, ubah status tampilan ke 'pause'
            self.pause_resume_specific_view(self.index, status=True)
            self.play_button.setText("Play")
            self.play_button.setIcon(get_icon("start"))
            self.play_button.setIconSize(QSize(16, 16))

    def pause_resume_specific_view(self, index_view, status=False):
        """
        Updates the pause/resume status of the view and updates the views_config
        """
        self.worker.update_json_pause_resume_view(index_view, status)
        self.views_config = self.worker.views_config

    def toggle_lock(self):
        checked = self.views_config[self.index]["lock_ai_tracking"]
        if not checked:
            self.lock_ai_button.setIcon(get_icon("lock_close_dark"))
            self.lock_ai_button.setIconSize(QSize(16, 16))
            self.lock_ai_button.setText("Unlock AI")
            self.lock_ai_button.setStyleSheet(self.button_style_danger + StyleManager.TOOLTIP_STYLE)
            self.worker.update_json_lock_ai(self.index, True)
            self.views_config = self.worker.views_config
        else:
            self.lock_ai_button.setIcon(get_icon("lock_open_dark"))
            self.lock_ai_button.setIconSize(QSize(16, 16))
            self.lock_ai_button.setText("Lock AI")
            self.lock_ai_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)
            self.worker.update_json_lock_ai(self.index, False)
            self.views_config = self.worker.views_config

    def check_toggle_lock(self):
        checked = self.views_config[self.index]["lock_ai_tracking"]
        if checked:
            self.lock_ai_button.setIcon(get_icon("lock_close_dark"))
            self.lock_ai_button.setIconSize(QSize(16, 16))
            self.lock_ai_button.setText("Unlock AI")
            self.lock_ai_button.setStyleSheet(self.button_style_danger + StyleManager.TOOLTIP_STYLE)
        else:
            self.lock_ai_button.setIcon(get_icon("lock_open_dark"))
            self.lock_ai_button.setIconSize(QSize(16, 16))
            self.lock_ai_button.setText("Lock AI")
            self.lock_ai_button.setStyleSheet(self.button_style_primary + StyleManager.TOOLTIP_STYLE)

    def flip_horizontal(self):
        self.worker.update_json_flip(self.index, horizontal_flip=True)
        self.views_config = self.worker.views_config
        self.update_crop_labels()
        self.update_maps_anypoint()
        self.load_initial_values()

    def flip_vertical(self):
        self.worker.update_json_flip(self.index, vertical_flip=True)
        self.views_config = self.worker.views_config
        self.update_crop_labels()
        self.update_maps_anypoint()
        self.load_initial_values()

    def flip_reset(self):
        self.worker.update_json_flip(self.index, reset_flip=True)
        self.views_config = self.worker.views_config
        self.update_crop_labels()
        self.update_maps_anypoint()
        self.load_initial_values()

    def on_scroll_up(self, x, y):
        view = self.worker.views_config[self.index]
        alpha, beta, zoom = view["args"]
        rotation_angle = view["rotation_angle"]
        zoom += 1
        self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle)
        self.update_maps_anypoint()
        self.is_dragging = True
        self.load_initial_values()
        self.is_dragging = False

    def on_scroll_down(self, x, y):
        view = self.worker.views_config[self.index]
        alpha, beta, zoom = view["args"]
        rotation_angle = view["rotation_angle"]
        zoom = max(2, zoom - 1)
        self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle)
        self.update_maps_anypoint()
        self.is_dragging = True
        self.load_initial_values()
        self.is_dragging = False

    def on_drag_drop(self, x_press, y_press, x_release, y_release):
        index_drag = self.worker.get_view_index_by_point(x_press, y_press)
        index_drop = self.worker.get_view_index_by_point(x_release, y_release)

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
            if self.worker.placement_camera in ["DOWN", "FRONT"]:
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

        view = self.worker.views_config[self.index]
        alpha_old, beta_old, zoom_old = view["args"]
        rotation_angle = view["rotation_angle"]
        horizontal_flip = view["horizontal_flip"]
        vertical_flip = view["vertical_flip"]
        new_alpha, new_beta = calculation_alpha_beta(alpha_old, beta_old, horizontal_flip, vertical_flip)
        x, y = self.moildev.get_coordinate_from_alpha_beta(new_alpha, new_beta, self.anypoint_mode)
        self.worker.update_json_and_generate_map(self.index, new_alpha, new_beta, zoom_old, rotation_angle, x_input=x,
                                                 y_input=y)
        self.update_maps_anypoint()
        self.is_dragging = True
        self.load_initial_values()
        self.is_dragging = False

    def show_context_menu(self, pos):
        # Create context menu
        context_menu = QMenu(self)
        context_menu.setStyleSheet(StyleManager.CONTEXT_MENU_STYLE)

        # Add "Save Image As" action to the menu
        save_action = context_menu.addMenu(get_icon("download"), "Save Image")
        for label, resolution in self.resolutions:
            resolution_action = save_action.addAction(f"{label}")
            resolution_action.triggered.connect(
                lambda checked=False,
                       idx=int(self.index),
                       res=resolution: self.save_image_as(idx, res)
            )
        save_adj_action = context_menu.addMenu(get_icon("download"), "Save Adjusted Image As")
        for label, resolution in self.resolutions:
            resolution_adj_action = save_adj_action.addAction(f"{label}")
            resolution_adj_action.triggered.connect(
                lambda checked=False,
                       res=resolution: self.save_image_adj_as(res)
            )

        # Show the context menu
        context_menu.exec(self.anypoint_video.mapToGlobal(pos))

    def save_image_as(self, index_view, res):
        # Get the current pixmap (image)
        # pixmap = self.anypoint_video.pixmap()
        anypoint_index = index_view
        view = self.views_config[anypoint_index]
        pixmap = self.worker.create_pixmap_from_map(view,anypoint_index, res)

        if pixmap:
            # Generate filename with current date and time in the format YYYY-MM-DD hh-mm
            current_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
            default_filename = f"image_{current_time}.png"  # Default filename with timestamp

            home = os.path.expanduser("~")
            downloads_folder = os.path.join(home, "Downloads")
            default_full_path = os.path.join(downloads_folder, default_filename)
            # Open a file dialog to save the image
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image As", default_full_path,
                                                       "Images (*.png *.xpm *.jpg *.jpeg)")

            if file_path:
                # Save the pixmap to the selected file path
                pixmap.save(file_path)

    def save_image_adj_as(self, resolution=None):
        index = getattr(self, "index", 0)
        label = self.anypoint_video

        # Try to get the pixmap from the label; fall back to grabbing the widget
        pixmap = None
        if hasattr(label, "pixmap"):
            pm = label.pixmap()
            if pm is not None and not pm.isNull():
                pixmap = pm

        if pixmap is None and hasattr(label, "grab"):
            pixmap = label.grab()

        if pixmap is None or pixmap.isNull():
            msg = QMessageBox(self)
            msg.setWindowTitle("No Image")
            msg.setText("No image available to save.")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet(StyleManager.ALERT_STYLE)
            msg.exec()
            return

        if resolution is not None:
            try:
                width, height = map(int, resolution.split('x'))

                pixmap = pixmap.scaled(
                    width,
                    height,
                    Qt.IgnoreAspectRatio,
                    Qt.SmoothTransformation
                )
            except Exception:
                msg = QMessageBox(self)
                msg.setWindowTitle("Invalid Resolution")
                msg.setText(f"Resolution '{resolution}' is not valid. Use the form WIDTHxHEIGHT, e.g. 1920x1080.")
                msg.setIcon(QMessageBox.Warning)
                msg.setStyleSheet(StyleManager.ALERT_STYLE)
                msg.exec()
                return

        # Save dialog
        now = datetime.now()
        default_name = now.strftime(f"adjust_anypoint_{index}_%d_%m_%Y_%H_%M_%S.png")

        home = os.path.expanduser("~")
        downloads_folder = os.path.join(home, "Downloads")
        default_full_path = os.path.join(downloads_folder, default_name)
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Image As",
            default_full_path,
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)"
        )

        if not file_path:
            msg = QMessageBox(self)
            msg.setWindowTitle("Save Cancelled")
            msg.setText("Image saving was cancelled.")
            msg.setIcon(QMessageBox.Information)
            msg.setStyleSheet(StyleManager.ALERT_STYLE)
            msg.exec()
            return

        if pixmap.save(file_path):
            msg = QMessageBox(self)
            msg.setWindowTitle("Image Saved")
            msg.setText(f"Image saved as {file_path}")
            msg.setIcon(QMessageBox.Information)
            msg.setStyleSheet(StyleManager.ALERT_STYLE)
            msg.exec()
        else:
            msg = QMessageBox(self)
            msg.setWindowTitle("Save Failed")
            msg.setText("Failed to save the image.")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet(StyleManager.ALERT_STYLE)
            msg.exec()

    def load_initial_values(self):
        try:

            self.not_update_maps_directly = True
            self.views_config = self.worker.views_config
            if 0 <= self.index < len(self.views_config):
                # Ambil nilai alpha dan beta dari JSON
                self.method = str(self.views_config[self.index]["method"]).split()[2]
                if self.method == "Moildev.maps_anypoint_mode1":
                    self.anypoint_mode = 1
                else:
                    self.anypoint_mode = 2
                alpha = self.views_config[self.index]["args"][0]
                beta = self.views_config[self.index]["args"][1]
                zoom = self.views_config[self.index]["args"][2]

                top = self.views_config[self.index]["crop_value"][0]
                btm = self.views_config[self.index]["crop_value"][1]
                right = self.views_config[self.index]["crop_value"][2]
                left = self.views_config[self.index]["crop_value"][3]

                rotation_angle = self.views_config[self.index]["rotation_angle"]
                rotate_anypoint = self.views_config[self.index]["rotation_angle_result_anypoint"]

                x = self.views_config[self.index]["pointer"][0]
                y = self.views_config[self.index]["pointer"][1]

                if self.anypoint_mode == 1:
                    self.alpha_input.setRange(0, self.alpha_limit)
                elif self.anypoint_mode == 2:
                    self.alpha_input.setRange(-self.alpha_limit, self.alpha_limit)

                if x == 0 or y == 0:
                    x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)

                # Perbarui input fields
                self.x_input.setValue(x)
                self.y_input.setValue(y)
                self.alpha_input.setValue(alpha)
                self.beta_input.setValue(beta)
                self.zoom_input.setValue(zoom)

                self.crop_top_input.setValue(top)
                self.crop_bottom_input.setValue(btm)
                self.crop_right_input.setValue(right)
                self.crop_left_input.setValue(left)

                self.rotate_input.setValue(rotation_angle)
                self.not_update_maps_directly = False
                self.rotate_anypoint_input.setValue(rotate_anypoint)
                self.rotation_frame_exc = True

                selected = self.resolution_dropdown.currentText()
                if selected == "8K":
                    frame = self.worker.get_saved_original_pause_view(self.index)
                    self.update_frame(frame)
                else:
                    frame = self.worker.current_frame
                    self.update_frame(frame)
            else:
                logger.error(f"Error: Index {self.index} out of range.")

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")
            self.cache_model.delete_cache()
            self.load_initial_values()

    def on_input_changed(self):
        sender = self.sender()
        """Menangani perubahan nilai input field dan memanggil fungsi untuk memperbarui data."""
        if self.is_event_hover:
            return
        if self.is_handling_click:
            return
        if self.is_dragging:
            return
        if self.selected_resolution:
            return
        if self.not_update_maps_directly:
            return
        alpha = self.alpha_input.value()
        beta = self.beta_input.value()
        x = self.x_input.value()
        y = self.y_input.value()

        if sender in (self.alpha_input, self.beta_input):
            x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)
            if x is None or y is None or x > self.x_limit or y > self.y_limit or alpha > self.alpha_limit:
                msg = QMessageBox(self)
                msg.setWindowTitle("Invalid Coordinate")
                msg.setText("Your coordinate is out of range area.")
                msg.setIcon(QMessageBox.Warning)
                msg.setStyleSheet(StyleManager.ALERT_STYLE)
                msg.exec() 
                self.load_initial_values()
                return
            self.x_input.blockSignals(True)
            self.y_input.blockSignals(True)
            self.x_input.setValue(x)
            self.y_input.setValue(y)
            self.x_input.blockSignals(False)
            self.y_input.blockSignals(False)

        elif sender in (self.x_input, self.y_input):
            method_name = str(self.views_config[self.index]["method"]).split()[2]
            result = 2 if method_name == "Moildev.maps_anypoint_mode2" else 1
            alpha, beta = self.moildev.get_alpha_beta(int(x), int(y), result)
            if self.method == "Moildev.maps_anypoint_mode1":
                if alpha is None or beta is None or alpha > self.alpha_limit or beta > 359:
                    msg = QMessageBox(self)
                    msg.setWindowTitle("Invalid Coordinate")
                    msg.setText("Your Alpha or Beta is out of range area.")
                    msg.setIcon(QMessageBox.Warning)
                    msg.setStyleSheet(StyleManager.ALERT_STYLE)
                    msg.exec() 
                    self.load_initial_values()
                    return
            else:
                if (alpha is None or beta is None
                        or not (-self.alpha_limit <= alpha <= self.alpha_limit)
                        or not (-self.alpha_limit <= beta <= self.alpha_limit)):
                    QMessageBox.warning(self, "Invalid Coordinate", "Your Alpha or Beta coordinate in out of range area.")
                    self.load_initial_values()
                    return
            self.alpha_input.blockSignals(True)
            self.beta_input.blockSignals(True)
            self.alpha_input.setValue(alpha)
            self.beta_input.setValue(beta)
            self.alpha_input.blockSignals(False)
            self.beta_input.blockSignals(False)

        self.validation_input_crop()
        zoom = self.zoom_input.value()
        top = self.crop_top_input.value()
        btm = self.crop_bottom_input.value()
        right = self.crop_right_input.value()
        left = self.crop_left_input.value()
        rotation_angle = self.rotate_input.value()
        rotation_anypoint = self.rotate_anypoint_input.value()
        self.worker.update_json_and_generate_map(
            self.index, alpha, beta, zoom, rotation_angle, top, btm, right, left,
            rotation_anypoint, x_input=x, y_input=y
        )
        self.update_maps_anypoint()
        self.load_initial_values()
        self.rotation_frame_exc = True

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

        # View config
        if not (self.views_config and 0 <= self.index < len(self.views_config)):
            return
        view_config = self.views_config[self.index]
        rotation_angle = view_config.get("rotation_angle", 0)
        method_str = str(view_config.get("method", "")).lower()
        result = 2 if ("maps_anypoint_mode2" in method_str or "mode2" in method_str) else 1

        # Alpha/beta mapping (catch errors)
        try:
            alpha, beta = self.moildev.get_alpha_beta(real_x, real_y, result)
            if alpha is None or beta is None or alpha > self.alpha_limit or beta > 359:
                self.load_initial_values()
                return
        except Exception as e:
            logger.exception("get_alpha_beta failed: %s", e)
            return

        try:
            widgets_ok = all(w is not None for w in (
                self.x_input, self.y_input, self.alpha_input, self.beta_input
            ))
            if (alpha is not None) or (beta is not None) and widgets_ok:
                self.x_input.setValue(real_x)
                self.y_input.setValue(real_y)
                self.alpha_input.setValue(alpha)
                self.beta_input.setValue(beta)
        except Exception as e:
            logger.exception("Updating fields failed: %s", e)
            return

        # Backups
        self._x_backup, self._y_backup = real_x, real_y
        self._alpha_backup, self._beta_backup = alpha, beta

        # Debounce the heavy work (~60 fps). Don’t call load_initial_values() on drag.
        zoom = self.zoom_input.value()
        self._pending_drag = (self.index, alpha, beta, zoom, rotation_angle, real_x, real_y)
        if not self._drag_timer.isActive():
            self._drag_timer.start(16)  # 16 ms -> ~60 Hz

    def _apply_drag_update(self):
        if not self._pending_drag:
            return
        idx, alpha, beta, zoom, rotation_angle, rx, ry = self._pending_drag
        try:
            # Do NOT touch widgets here from a background thread.
            # If worker is threaded, only pass data in; have it emit signals queued to main thread.
            self.worker.update_json_and_generate_map(
                idx, alpha, beta, zoom, rotation_angle, x_input=rx, y_input=ry
            )
            self.update_maps_anypoint()
            self.load_initial_values()
            # Avoid load_initial_values() during drag — it often resets UI and triggers more signals.
        except Exception:
            logger.exception("drag update failed")

    def handle_click_on_video(self, x, y):
        """Mengonversi koordinat klik dari QLabel ke resolusi asli frame sebelum resize, hanya jika klik berada dalam gambar."""
        if self.current_frame is None:
            logger.warning("Frame belum tersedia!")
            return

        if self.original_frame_width == 0 or self.original_frame_height == 0:
            # logger.info("Ukuran asli frame tidak diketahui!")
            return

        zoom = self.zoom_input.value()

        if x < self.x_offset or x > self.x_offset + self.displayed_width_original or \
                y < self.y_offset or y > self.y_offset + self.displayed_width_original:
            return

        # Hitung rasio skala antara ukuran tampilan dan ukuran asli frame
        scale_x = self.original_frame_width / self.displayed_width_original
        scale_y = self.original_frame_height / self.displayed_height_original

        # Konversi koordinat klik ke pixel asli dalam video
        real_x = int((x - self.x_offset) * scale_x)
        real_y = int((y - self.y_offset) * scale_y)

        if self.views_config is None or not (0 <= self.index < len(self.views_config)):
            logger.error(f"Error: Konfigurasi view dengan index {self.index} tidak ditemukan.")
            return

        # Pilih konfigurasi berdasarkan indeks
        view_config = self.views_config[self.index]

        # Ambil rotation_angle dari konfigurasi
        rotation_angle = view_config["rotation_angle"]
        method = str(view_config["method"])
        method = method.split()
        method = method[2]

        result = 2 if method == "Moildev.maps_anypoint_mode2" else 1
        alpha, beta = self.moildev.get_alpha_beta(real_x, real_y, result)
        logger.info(f"Klik pada QLabel: Alpha={alpha}, Beta={beta}")
        if alpha is not None and beta is not None and alpha <= self.alpha_limit and beta <= 359:
            self.is_handling_click = True
            self.x_input.setValue(real_x)
            self.y_input.setValue(real_y)
            self.alpha_input.setValue(alpha)
            self.beta_input.setValue(beta)
            self._x_backup = real_x
            self._y_backup = real_y
            self._alpha_backup = alpha
            self._beta_backup = beta
            self._previewing = False
            logger.info(f"On Click {x, y, alpha, beta, zoom, rotation_angle}")
            # Perbarui JSON dan generate ulang map hanya untuk indeks tersebut
            self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle, x_input=real_x,
                                                     y_input=real_y)
            # Panggil update_frame untuk menggambar ulang
            self.update_maps_anypoint()
            self.is_handling_click = False
            self.rotation_frame_exc = True
            self.load_initial_values()
        else:
            QMessageBox.warning(self, "Invalid Click", "You click in out of range area.")
            self.load_initial_values()

    def on_double_click(self):
        """Menangani double click pada QLabel untuk mengatur zoom ke level maksimum."""
        if self.current_frame is None:
            logger.warning("Frame belum tersedia!")
            return

        if self.original_frame_width == 0 or self.original_frame_height == 0:
            # logger.info("Ukuran asli frame tidak diketahui!")
            return

        real_x = self.worker.moildev.icx
        real_y = self.worker.moildev.icy

        view_config = self.views_config[self.index]
        rotation_angle = view_config["rotation_angle"]
        zoom = self.zoom_input.value()

        self.worker.update_json_and_generate_map(self.index, 0, 0, zoom, rotation_angle, x_input=real_x,
                                                 y_input=real_y)
        # Panggil update_frame untuk menggambar ulang
        self.update_maps_anypoint()
        self.is_handling_click = False
        self.rotation_frame_exc = True
        self.load_initial_values()

    def update_maps_anypoint(self):
        """Menyimpan data mapping (map_x, map_y) dari worker ke dalam self.maps secara real-time."""
        self.maps = self.worker.maps[self.index - 1]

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

    def validation_input_crop(self):
        """Menangani perubahan nilai input field dan memanggil fungsi untuk memperbarui data."""
        top = self.crop_top_input.value()
        btm = self.crop_bottom_input.value()
        right = self.crop_right_input.value()
        left = self.crop_left_input.value()

        total_value_vertical = top + btm
        total_value_horizontal = right + left

        # Ensure the total value is between 0 and 99
        if total_value_vertical < 0.0:
            self.crop_top_input.setValue(0.0)
            top = 0.0
        elif total_value_vertical > 99.0:
            max_allowed_crop_btm = 99.0 - top
            self.crop_bottom_input.setValue(max_allowed_crop_btm)
            btm = max_allowed_crop_btm

        if total_value_horizontal < 0.0:
            self.crop_right_input.setValue(0.0)
            right = 0.0
        elif total_value_horizontal > 99.0:
            max_allowed_crop_left = 99.0 - right
            self.crop_left_input.setValue(max_allowed_crop_left)
            left = max_allowed_crop_left

    def update_frame_anypoint(self):
        """Menampilkan frame di QLabel (`anypoint_video`) agar tampil seragam dengan `original_video`."""
        if self.maps is None:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return

        if self.current_frame is None:
            logger.warning("Current frame belum tersedia")
            return

        pause_view = self.views_config[self.index]["pause_view"]
        selected_point_transformation = self.views_config[self.index]["selected_point_transformation"]
        target_width, target_height = 640, 480

        if pause_view:
            saved_original_pause_view = self.worker.get_saved_original_pause_view(self.index)
        else:
            saved_original_pause_view = None

        processed_frame, anypoint_frame_original = ProcessFrameModel.process_frame_anypoint(self.current_frame,
                                                                                            self.views_config[
                                                                                                self.index],
                                                                                            self.maps,
                                                                                            saved_original_pause_view)
        # original_height, original_width = processed_frame.shape[:2]
        label_size = self.anypoint_video.size()
        target_width = label_size.width()
        target_height = label_size.height()
        # new_width, new_height = self.calculate_new_size(original_width, original_height, target_width, target_height)

        resized_frame = ProcessFrameModel.place_with_aspect_ratio(processed_frame, target_width, target_height)
        if selected_point_transformation:
            original_aspect_ratio = anypoint_frame_original.shape[1] / anypoint_frame_original.shape[0]
            mini_map_width = target_width // 4  # You can adjust this to your preference
            mini_map_height = int(mini_map_width / original_aspect_ratio)  # Adjust this to fit the mini-map
            if mini_map_height > target_height // 4:
                mini_map_height = target_height // 4
                mini_map_width = int(mini_map_height * original_aspect_ratio)
            # Resize the current frame to fit the mini-map size
            mini_map = cv2.resize(anypoint_frame_original, (mini_map_width, mini_map_height))

            # Place the mini-map in the top-right corner of the fitted image
            resized_frame[0:mini_map_height, target_width - mini_map_width:target_width] = mini_map

        if pause_view:
            resized_frame = ProcessFrameModel.put_icon_pause(resized_frame, text=self.worker.label_pause_resolution[self.index])

        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qimage = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.anypoint_video.setPixmap(pixmap)
        
    def show_transformed_image(self, image):
        label_size = self.label_transformed.size()
        target_width = label_size.width()
        target_height = label_size.height()

        # Gunakan place_with_aspect_ratio untuk fitting image numpy ke ukuran label
        fitted_image = self.worker.place_with_aspect_ratio(image, target_width, target_height)

        # Define the size for the mini-map (let's say a quarter of the original size)
        mini_map_width = target_width // 4  # You can adjust this to your preference
        mini_map_height = target_height // 4  # Adjust this to fit the mini-map

        # Resize the current frame to fit the mini-map size
        mini_map = cv2.resize(self.current_frame, (mini_map_width, mini_map_height))

        # Place the mini-map in the top-right corner of the fitted image
        fitted_image[0:mini_map_height, target_width - mini_map_width:target_width] = mini_map

        # Konversi fitted_image (BGR) ke RGB dan ke QPixmap
        rgb_image = cv2.cvtColor(fitted_image, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qimage = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.label_transformed.setPixmap(pixmap)    

    def update_frame(self, frame):
        """Menampilkan frame di QLabel dengan ukuran tetap 320x240 sesuai desain."""
        if frame is None:
            logger.info("Frame belum tersedia, menunggu data...")
            return

        if self.maps is None:
            logger.error(f"Error: self.maps tidak valid di luar batas.")
            return

        if self.views_config is None or not (0 <= self.index < len(self.views_config)):
            logger.error(f"Error: Konfigurasi view dengan index {self.index} tidak ditemukan.")
            return

        rotation_angle = self.views_config[self.index]["rotation_angle"]

        pause_view = self.views_config[self.index]["pause_view"]

        if pause_view:
            frame = self.worker.get_saved_original_pause_view(self.index)

        self.current_frame = frame

        map_x_data, map_y_data = self.maps
        if map_x_data is None or map_y_data is None:
            logger.warning("Maps belum tersedia atau index di luar batas")
            return
        self.update_rotation_frame(frame, rotation_angle)

        alpha, beta, zoom = self.views_config[self.index]["args"]
        x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)
        frame_with_polygon = MoilUtils.draw_polygon(self.frame_rotation, map_x_data, map_y_data, is_fov=False, center_x=x, center_y=y)
        frame_with_polygon = MoilUtils.draw_center_point_original(frame_with_polygon, self.moildev.icx, self.moildev.icy)
        self.original_frame_width = frame_with_polygon.shape[1]
        self.original_frame_height = frame_with_polygon.shape[0]

        target_width, target_height = 400, 300
        new_width, new_height = self.calculate_new_size(self.original_frame_width, self.original_frame_height,
                                                        target_width,
                                                        target_height)

        resized_frame = cv2.resize(frame_with_polygon, (new_width, new_height), interpolation=cv2.INTER_LINEAR)

        self.displayed_width_original = new_width
        self.displayed_height_original = new_height
        self.x_offset = (target_width - new_width) // 2
        self.y_offset = (target_height - new_height) // 2

        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width
        qimage = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        self.original_video.setFixedSize(target_width, target_height)
        scaled_pixmap = pixmap.scaled(target_width, target_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.original_video.setPixmap(scaled_pixmap)

        self.update_frame_anypoint()

    def update_rotation_frame(self, frame, rotation_angle):
        if self.rotation_frame_exc:
            if rotation_angle != 0:
                self.frame_rotation = MoilUtils.rotate_image(frame.copy(), rotation_angle)
            else:
                self.frame_rotation = frame.copy()

    def onclick_anypoint_navigator(self):
        sender_button = self.sender()  # Ambil tombol yang memicu event
        # Ambil nilai zoom dari input field
        zoom = self.zoom_input.value()  # Mengambil nilai zoom dari input field
        if sender_button:
            button_name = sender_button.objectName()  # Dapatkan nama objek
            alpha, beta = self.get_alpha_beta_for_radio_mode(button_name)  # Ambil nilai alpha & beta
            rotation_angle = self.rotate_input.value()
            x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)
            self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle, x_input=x, y_input=y)
            self.update_maps_anypoint()
            self.update_view_config()
            self.update_input_fields_from_controller()
            self.rotation_frame_exc = True

    def update_view_config(self):
        self.views_config = self.worker.views_config

    def update_input_fields_from_controller(self):
        """Memperbarui nilai input field alpha dan beta di UI."""
        alpha = self.views_config[self.index]["args"][0]
        beta = self.views_config[self.index]["args"][1]
        zoom = self.views_config[self.index]["args"][2]
        rotation_angle = self.views_config[self.index]["rotation_angle"]
        self.not_update_maps_directly = True
        self.alpha_input.setValue(alpha)
        self.beta_input.setValue(beta)
        self.zoom_input.setValue(zoom)
        self.rotate_input.setValue(rotation_angle)
        self.not_update_maps_directly = False
        self.load_initial_values()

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
        if self.method == "Moildev.maps_anypoint_mode1":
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
        elif self.method == "Moildev.maps_anypoint_mode2":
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

    def closeEvent(self, event: QCloseEvent):
        self.anypoint_video.clear()
        self.original_video.clear()

        # 2. Reset referensi ke data berat (frame, maps, dll)
        self.current_frame = None
        self.maps = None
        self.frame_rotation = None


        # 4. Putus koneksi sinyal dari InteractiveVideoLabel / ClickableLabel
        try:
            self.anypoint_video.customContextMenuRequested.disconnect()
            self.anypoint_video.scrolledUp.disconnect()
            self.anypoint_video.scrolledDown.disconnect()
            self.anypoint_video.dragDropped.disconnect()
        except (TypeError, RuntimeError):
            pass

        try:
            self.original_video.clicked.disconnect()
            self.original_video.mouseMoved.disconnect()
            self.original_video.dragging.disconnect()
            self.original_video.mouseLeft.disconnect()
        except (TypeError, RuntimeError):
            pass

        # 5. Hentikan semua aktivitas preview atau drag yang mungkin masih berjalan
        self.is_handling_click = False
        self.is_dragging = False
        self.is_event_hover = False
        self._previewing = False

        # 6. Pastikan dialog ditutup dengan benar
        self.reject()
        event.accept()

    def keyPressEvent(self, event):
        if event.key() == 16777220:  # Enter key code
            event.ignore()  # Ignore the event, effectively disabling Enter

    def safe_set_stylesheet(widget, style):
        try:
            widget.setStyleSheet(style)
        except Exception as e:
            logger.error(f"Error setting stylesheet for {widget.objectName()}: {e}")
            logger.debug(f"Problematic stylesheet: {style}")
            # Fallback to basic style
            widget.setStyleSheet("")

    def show_transformation_dialog(self, index_view):
        if self.worker.isRunning():
            dialog = DialogTransformation(parent=self, index=index_view, worker=self.worker)
            self.worker.virtual_status = False
        else:
            logger.info("Tidak ada perangkat untuk konfigurasi transformasi.")

        if dialog.exec():
            logger.info("Dialog Transformation ditutup dengan OK.")
        else:
            logger.info("Dialog Transformation dibatalkan.")
        self.views_config = self.worker.views_config
        self.update_maps_anypoint()
        self.load_initial_values()
        self.reject()

    def show_camera_label_dialog(self):
        initial_values = {
            "label": self.views_config[self.index]["label"][0],
            "font_size": self.views_config[self.index]["label"][1],
            "position": self.views_config[self.index]["label"][2]
        }

        dialog = DialogCameraLabel(self, initial_values)
        if dialog.exec():
            new_values = dialog.get_values()
            # Update the configuration
            self.worker.update_json_label_settings(
                self.index,
                new_values["label"],
                new_values["font_size"],
                new_values["position"]
            )
            self.views_config = self.worker.views_config

    def handle_mouse_move(self, x, y):
        self.is_event_hover = True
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

        if self.views_config is None or not (0 <= self.index < len(self.views_config)):
            logger.error(f"Error: Konfigurasi view dengan index {self.index} tidak ditemukan.")
            return

        view_config = self.views_config[self.index]
        method = str(view_config["method"]).split()[2]
        result = 2 if method == "Moildev.maps_anypoint_mode2" else 1

        alpha_beta = self.moildev.get_alpha_beta(real_x, real_y, result)
        if not alpha_beta or alpha_beta[0] is None or alpha_beta[1] is None or alpha_beta[0] > self.alpha_limit or alpha_beta[1] > 359:
            return
        alpha, beta = alpha_beta

        # backup hanya sekali
        if not hasattr(self, "_previewing") or not self._previewing:
            self._x_backup = self.x_input.value()
            self._y_backup = self.y_input.value()
            self._alpha_backup = self.alpha_input.value()
            self._beta_backup = self.beta_input.value()
            self._previewing = True

        # preview
        self.x_input.setValue(float(real_x))
        self.y_input.setValue(float(real_y))
        self.alpha_input.setValue(float(alpha))
        self.beta_input.setValue(float(beta))

    def reset_preview_inputs(self):
        if hasattr(self, "_previewing") and self._previewing:
            self.x_input.setValue(self._x_backup)
            self.y_input.setValue(self._y_backup)
            self.alpha_input.setValue(self._alpha_backup)
            self.beta_input.setValue(self._beta_backup)
            self._previewing = False
            self.is_event_hover = False

    def set_default_mode(self):
        mode = str(self.views_config[self.index]["method"]).split()[2]
        if mode == "Moildev.maps_anypoint_mode2":
            self.selected_resolution = True
            self.set_mode_m2(True)
            self.selected_resolution = False
        else:
            self.selected_resolution = True
            self.set_mode_m1(True)
            self.selected_resolution = False

    def set_mode_m1(self, first_start=False):
        """Set mode ke M1"""
        self.selected_resolution = True
        self.m1_button.setStyleSheet(self.toggle_button_style_active)
        self.m2_button.setStyleSheet(self.toggle_button_style_inactive)
        self.alpha_label.setText("alpha:")
        self.alpha_label.setToolTip(    "Alpha Angle (Field of View Direction)\n\n"
                                        "• Controls the vertical viewing direction in Tube Mode\n"
                                        "• Range: 0° to 110° from the optical center\n"
                                        "• 0°: Looking straight forward\n"
                                        "• 90°: Looking directly upward/downward\n"
                                        "• Higher values provide more extreme viewing angles")
        self.alpha_input.setToolTip(    "Alpha Angle (Field of View Direction)\n\n"
                                        "• Controls the vertical viewing direction in Tube Mode\n"
                                        "• Range: 0° to 110° from the optical center\n"
                                        "• 0°: Looking straight forward\n"
                                        "• 90°: Looking directly upward/downward\n"
                                        "• Higher values provide more extreme viewing angles")
        self.beta_label.setText("beta:")
        self.beta_label.setToolTip(    "Beta Angle (Panoramic Rotation)\n\n"
                                        "• Controls the horizontal rotation around the optical center\n"
                                        "• Range: -359° to +359° (full circle)\n"
                                        "• 0°: Forward direction\n"
                                        "• 90°: Right side\n"
                                        "• 180°: Backward direction\n"
                                        "• -90°: Left side")
        self.beta_input.setToolTip(    "Beta Angle (Panoramic Rotation)\n\n"
                                        "• Controls the horizontal rotation around the optical center\n"
                                        "• Range: -359° to +359° (full circle)\n"
                                        "• 0°: Forward direction\n"
                                        "• 90°: Right side\n"
                                        "• 180°: Backward direction\n"
                                        "• -90°: Left side")
        self.anypoint_mode = 1
        self.beta_input.setRange(-359, 359)
        self.alpha_input.setRange(0, self.alpha_limit)
        if not first_start:
            view = self.worker.views_config[self.index]
            alpha, beta, zoom = view["args"]
            rotation_angle = view["rotation_angle"]
            if None in (alpha, beta) or not (0 <= alpha <= self.alpha_limit) or not (-359 <= beta <= 359):
                alpha, beta = 0, 0
                self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle,
                                                         method="maps_anypoint_mode1")
            else:
                self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle,
                                                         method="maps_anypoint_mode1")
            self.update_maps_anypoint()
            self.load_initial_values()
        # Tambahkan logika untuk mode M1 di sini
        self.selected_resolution = False
        logger.info("Mode M1 diaktifkan")

    def set_mode_m2(self, first_start=False):
        """Set mode ke M2"""
        self.selected_resolution = True
        self.m1_button.setStyleSheet(self.toggle_button_style_inactive)
        self.m2_button.setStyleSheet(self.toggle_button_style_active)
        self.alpha_label.setText("pitch:")
        self.alpha_label.setToolTip(    "Pitch Angle (Vertical Rotation)\n\n"
                                        "• Controls the vertical rotation in Car Mode\n"
                                        "• Range: -110° to +110°\n"
                                        "• Positive values: Tilt upward\n"
                                        "• Negative values: Tilt downward\n"
                                        "• 0°: Level/horizontal view")
        self.alpha_input.setToolTip(    "Pitch Angle (Vertical Rotation)\n\n"
                                        "• Controls the vertical rotation in Car Mode\n"
                                        "• Range: -110° to +110°\n"
                                        "• Positive values: Tilt upward\n"
                                        "• Negative values: Tilt downward\n"
                                        "• 0°: Level/horizontal view")
        self.beta_label.setText("yaw:")
        self.beta_label.setToolTip(    "Yaw Angle (Horizontal Rotation)\n\n"
                                        "• Controls the horizontal rotation in Car Mode\n"
                                        "• Range: -110° to +110°\n"
                                        "• Positive values: Rotate to the right\n"
                                        "• Negative values: Rotate to the left\n"
                                        "• 0°: Straight ahead")
        self.beta_input.setToolTip(     "Yaw Angle (Horizontal Rotation)\n\n"
                                        "• Controls the horizontal rotation in Car Mode\n"
                                        "• Range: -110° to +110°\n"
                                        "• Positive values: Rotate to the right\n"
                                        "• Negative values: Rotate to the left\n"
                                        "• 0°: Straight ahead")
        self.anypoint_mode = 2
        self.beta_input.setRange(-self.alpha_limit, self.alpha_limit)
        self.alpha_input.setRange(-self.alpha_limit, self.alpha_limit)
        if not first_start:
            view = self.worker.views_config[self.index]
            alpha, beta, zoom = view["args"]
            rotation_angle = view["rotation_angle"]
            if (alpha is None or beta is None
                    or not (-self.alpha_limit <= alpha <= self.alpha_limit)
                    or not (-self.alpha_limit <= beta <= self.alpha_limit)):
                alpha, beta = 0, 0
                self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle,
                                                         method="maps_anypoint_mode2")
            else:
                self.worker.update_json_and_generate_map(self.index, alpha, beta, zoom, rotation_angle,
                                                         method="maps_anypoint_mode2")
            self.update_maps_anypoint()
            self.load_initial_values()
        # Tambahkan logika untuk mode M2 di sini
        self.selected_resolution = False
        logger.info("Mode M2 diaktifkan")

    def on_resolution_changed(self):
        self.selected_resolution = True
        selected = self.resolution_dropdown.currentText()
        view = self.worker.views_config[self.index]
        alpha, beta, zoom = view["args"]
        rotation_angle = view["rotation_angle"]
        if selected == "4K":
            self.imageWidth, self.imageHeight = 4000, 3000
            self.moildev = self.worker.moildev
            self.x_limit = self.moildev.image_width
            self.y_limit = self.moildev.image_height
           
            x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)
            self.x_input.setValue(x)
            self.y_input.setValue(y)
            if self.worker.generate8K[self.index]:
                adj_zoom = zoom / 2
                self.worker.update_json_and_generate_map(self.index, alpha, beta, adj_zoom, rotation_angle, x_input=x, y_input=y)
            self.worker.generate8K[self.index] = False
            self.pause_resume_specific_view(self.index, False)
            self.x_input.setRange(0.0, self.x_limit)
            self.y_input.setRange(0.0, self.y_limit)
            
        elif selected == "8K":
            self.imageWidth, self.imageHeight = 8000, 6000
            self.worker.generate8K[self.index] = True
            self.worker.save_delete_image(self.index, False)
            self.pause_resume_specific_view(self.index, True)
            adj_zoom = zoom * 2
            self.moildev = self.worker.moildev_tmp
            x, y = self.moildev.get_coordinate_from_alpha_beta(alpha, beta, self.anypoint_mode)
            self.x_input.setValue(x)
            self.y_input.setValue(y)
            self.worker.update_json_and_generate_map(self.index, alpha, beta, adj_zoom, rotation_angle, x_input=x, y_input=y)
            
            
            self.x_limit = self.moildev.image_width
            self.y_limit = self.moildev.image_height
            
            self.x_input.setRange(0.0, self.x_limit)
            self.y_input.setRange(0.0, self.y_limit)
            
        
        self.selected_resolution = False
        self.update_maps_anypoint()
        self.load_initial_values()
        # QTimer.singleShot(0, self.accept)

    def _setup_idle_finish(self, spin: QAbstractSpinBox):
        """Pasang timer yang menganggap input selesai jika idle 1 detik."""
        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.setInterval(1000)
        spin.lineEdit().textEdited.connect(lambda _text, t=timer: t.start())
        spin.valueChanged.connect(lambda *_args, t=timer: t.start())
        spin.editingFinished.connect(timer.stop)
        timer.timeout.connect(partial(self._idle_commit, spin))
        spin._idle_timer = timer

    def _idle_commit(self, spin: QAbstractSpinBox):
        spin.interpretText()

    def closeEvent(self, event: QCloseEvent):
        if self.worker:
            try:
                # self.worker.frame_original.disconnect(self.update_frame)
                self.worker.update_alpha_beta_signal.disconnect(self.update_input_fields_from_controller)
            except Exception:
                # Jika sudah disconnect, bisa abaikan error
                pass

        # Terima event close agar dialog benar-benar tertutup
        self.deleteLater()
        event.accept()


