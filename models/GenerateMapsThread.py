import math

import cv2
from PySide6.QtCore import QThread, Signal


class GenerateMapsThread(QThread):
    progress = Signal(int)
    finished = Signal()
    error_signal = Signal(str)

    def __init__(self, controller):
        super().__init__()
        self.controller = controller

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

    def run(self):
        try:
            self.controller.reload_views_config()

            if not hasattr(self.controller, 'maps') or self.controller.maps is None:
                self.controller.maps = []
            if not hasattr(self.controller, 'maps_pano') or self.controller.maps_pano is None:
                self.controller.maps_pano = []

            total = len(self.controller.views_config)
            for i, view in enumerate(self.controller.views_config):

                ori_map_x, ori_map_y = view["method"](*view["args"])
                is_panorama = view["type"] == "panorama"

                # dummy resize_maps
                self.controller.map_x, self.controller.map_y = self.controller.resize_maps(ori_map_x, ori_map_y, is_panorama)
                height_map, width_map = self.controller.map_x.shape[:2]

                crop_top_percent = view["crop_value"][0] / 100.0
                crop_btm_percent = view["crop_value"][1] / 100.0
                crop_right_percent = view["crop_value"][2] / 100.0
                crop_left_percent = view["crop_value"][3] / 100.0

                crop_top = int(height_map * crop_top_percent)
                crop_btm = int(height_map * crop_btm_percent)
                crop_left = int(width_map * crop_left_percent)
                crop_right = int(width_map * crop_right_percent)


                # Apply rotation to the cropped maps
                rotation_angle = view["rotation_angle_result_anypoint"]
                if rotation_angle != 0:
                    self.controller.map_x, self.controller.map_y = self.rotate_map(self.controller.map_x, self.controller.map_y, rotation_angle)

                    # After rotation, calculate the largest rotated rectangle
                    rotated_width, rotated_height = self.largest_rotated_rect(
                        width_map, height_map, math.radians(rotation_angle)
                    )

                    # Crop the map around the largest axis-aligned rectangle
                    self.controller.map_x = self.crop_around_center(self.controller.map_x, rotated_width, rotated_height)
                    self.controller.map_y = self.crop_around_center(self.controller.map_y, rotated_width, rotated_height)

                map_x_cropped = self.controller.map_x[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]
                map_y_cropped = self.controller.map_y[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]

                self.controller.map_x = map_x_cropped
                self.controller.map_y = map_y_cropped
                if is_panorama:
                    if i < len(self.controller.maps_pano):
                        self.controller.maps_pano[i] = (self.controller.map_x, self.controller.map_y)
                    else:
                        self.controller.maps_pano.append((self.controller.map_x, self.controller.map_y))
                else:
                    if i <= len(self.controller.maps):
                        self.controller.maps[i-1] = (self.controller.map_x, self.controller.map_y)
                    else:
                        self.controller.maps.append((self.controller.map_x, self.controller.map_y))

                progress_percent = int((i + 1) / total * 100)
                self.progress.emit(progress_percent)

            self.finished.emit()
        except Exception as e:
            self.error_signal.emit(str(e))