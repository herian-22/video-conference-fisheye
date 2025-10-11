import cv2
import numpy as np
from PySide6.QtCore import QThread, Signal
import math, logging


logger = logging.getLogger(__name__)


class GenerateSpecificMapThread(QThread):
    finished = Signal(int)
    error = Signal(str)

    def __init__(self, controller, index):
        super().__init__()
        self.controller = controller
        self.index = index
        self._is_running = True

    def run(self):
        try:
            if not self._is_running:
                return

            index = self.index
            views_config = self.controller.views_config

            if views_config is None or index >= len(views_config):
                logger.error(f"Error: Index {index} tidak valid atau views_config belum dimuat.")
                return

            view = views_config[index]
            pause = view["pause_view"]
            if pause:
                ori_map_x, ori_map_y = view["method_temp"](*view["args"])
            else:
                ori_map_x, ori_map_y = view["method"](*view["args"])

            is_panorama = view["type"] == "panorama"
            map_x, map_y = self.resize_maps(ori_map_x, ori_map_y, is_panorama)

            height_map, width_map = map_x.shape[:2]

            crop_top_percent = view["crop_value"][0] / 100.0
            crop_btm_percent = view["crop_value"][1] / 100.0
            crop_right_percent = view["crop_value"][2] / 100.0
            crop_left_percent = view["crop_value"][3] / 100.0

            crop_top = int(height_map * crop_top_percent)
            crop_btm = int(height_map * crop_btm_percent)
            crop_left = int(width_map * crop_left_percent)
            crop_right = int(width_map * crop_right_percent)

            rotation_angle = view["rotation_angle_result_anypoint"]
            if rotation_angle != 0:
                map_x, map_y = self.rotate_map(map_x, map_y, rotation_angle)
                rotated_width, rotated_height = self.largest_rotated_rect(
                    width_map, height_map, math.radians(rotation_angle)
                )
                map_x = self.crop_around_center(map_x, rotated_width, rotated_height)
                map_y = self.crop_around_center(map_y, rotated_width, rotated_height)

            map_x_cropped = map_x[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]
            map_y_cropped = map_y[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]

            # Save result (thread-safe assignment to data, no UI)
            if is_panorama:
                self.controller.maps_pano[index] = (map_x_cropped, map_y_cropped)
            else:
                self.controller.maps[index - 1] = (map_x_cropped, map_y_cropped)

            self.controller.map_x = map_x_cropped
            self.controller.map_y = map_y_cropped

            self.finished.emit(index)

        except Exception as e:
            logger.exception("Thread crashed:")
            self.error.emit(str(e))

    def resize_maps(self, map_x, map_y, is_panorama=False):
        """Resize the remap maps to the desired output dimensions."""
        width, height = (self.controller.pano_width, self.controller.pano_height) if is_panorama else (self.controller.new_width, self.controller.new_height)
        map_x = cv2.resize(map_x, (width, height), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        map_y = cv2.resize(map_y, (width, height), interpolation=cv2.INTER_LINEAR)
        if self.controller.placement_camera == "UP":
            if not is_panorama:
                map_x = cv2.rotate(map_x, cv2.ROTATE_180)
                map_y = cv2.rotate(map_y, cv2.ROTATE_180)
        else:
            if is_panorama:
                map_x = cv2.rotate(map_x, cv2.ROTATE_180)
                map_y = cv2.rotate(map_y, cv2.ROTATE_180)
        return map_x, map_y

    def rotate_map(self, map_x, map_y, angle_degrees):
        """Rotate map_x and map_y by the specified angle in degrees."""
        center = (map_x.shape[1] // 2, map_x.shape[0] // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle_degrees, 1)

        # Apply the rotation matrix to map_x and map_y
        rotated_map_x = cv2.warpAffine(map_x, rotation_matrix, (map_x.shape[1], map_x.shape[0]))
        rotated_map_y = cv2.warpAffine(map_y, rotation_matrix, (map_y.shape[1], map_y.shape[0]))

        return rotated_map_x, rotated_map_y

    def largest_rotated_rect(self, w, h, angle, margin: float = 0.98):
        """
        Given a rectangle of size wxh that has been rotated by 'angle' (in radians),
        computes the width and height of the largest possible axis-aligned rectangle
        within the rotated rectangle.

        margin: float (0 < margin <= 1), applies additional safety crop to avoid edge artifacts
        """
        quadrant = int(math.floor(angle / (math.pi / 2))) & 3
        sign_alpha = angle if ((quadrant & 1) == 0) else math.pi - angle
        alpha = (sign_alpha % math.pi + math.pi) % math.pi

        bb_w = w * math.cos(alpha) + h * math.sin(alpha)
        bb_h = w * math.sin(alpha) + h * math.cos(alpha)

        gamma = math.atan2(bb_w, bb_w) if (w < h) else math.atan2(bb_w, bb_w)
        delta = math.pi - alpha - gamma

        length = h if (w < h) else w
        d = length * math.cos(alpha)
        a = d * math.sin(alpha) / math.sin(delta)

        y = a * math.cos(gamma)
        x = y * math.tan(gamma)

        cropped_w = bb_w - 2 * x
        cropped_h = bb_h - 2 * y

        # Tambahkan margin kecil agar tidak menyentuh sisi hitam setelah rotasi
        return cropped_w * margin, cropped_h * margin

    def crop_around_center(self, image, width, height):
        """Crop the image to the specified width and height around its center."""
        image_size = (image.shape[1], image.shape[0])
        image_center = (int(image_size[0] * 0.5), int(image_size[1] * 0.5))

        if width > image_size[0]:
            width = image_size[0]
        if height > image_size[1]:
            height = image_size[1]

        x1 = int(image_center[0] - width * 0.5)
        x2 = int(image_center[0] + width * 0.5)
        y1 = int(image_center[1] - height * 0.5)
        y2 = int(image_center[1] + height * 0.5)

        return image[y1:y2, x1:x2]

    def stop(self):
        self._is_running = False
