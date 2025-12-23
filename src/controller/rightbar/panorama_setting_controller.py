import logging

import cv2
from PySide6.QtCore import QObject
from PySide6.QtGui import QImage, QPixmap, Qt

from src.models.main_model import MainModel
from src.models.util.moilutils import MoilUtils

logger = logging.getLogger(__name__)


class PanoramaSettingController(QObject):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self.model = MainModel()
        self.views_config = None
        self._connect_signals()

    def _connect_signals(self):
        """Connecting View signals to Controller handlers and Model to View."""
        try:
            self.ui.btn_flip_horizontal.clicked.connect(self.on_btn_flip_horizontal_clicked)

        except Exception as e:
            logger.error(f"Error connecting signals Panorama Settings: {e}")

    def on_btn_flip_horizontal_clicked(self):
        """Handle button horizontal flipping."""
        self.model.virtual_camera_model.update_json_flip(0, horizontal_flip=True)
        self.views_config = self.model.virtual_camera_model.views_config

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

        displayed_width_original = new_width
        displayed_height_original = new_height
        x_offset = (target_width - new_width) // 2
        y_offset = (target_height - new_height) // 2

        rgb_frame = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        bytes_per_line = 3 * new_width

        image = QImage(rgb_frame.data, new_width, new_height, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(image)
        self.ui.thumbnail_panorama.setFixedSize(target_width, target_height)
        scaled_pixmap = pixmap.scaled(target_width, target_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.ui.thumbnail_panorama.setPixmap(scaled_pixmap)

