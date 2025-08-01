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

        # Get the center of the map (for the rotation)
        center = (map_x.shape[1] // 2, map_x.shape[0] // 2)

        # Generate the rotation matrix
        rotation_matrix = cv2.getRotationMatrix2D(center, angle_degrees, 1)

        # Apply the rotation matrix to map_x and map_y
        rotated_map_x = cv2.warpAffine(map_x, rotation_matrix, (map_x.shape[1], map_x.shape[0]))
        rotated_map_y = cv2.warpAffine(map_y, rotation_matrix, (map_y.shape[1], map_y.shape[0]))

        return rotated_map_x, rotated_map_y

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
                rotation_angle = view["rotation_angle_result_anypoint"]  # for example, rotate by 90 degrees
                if rotation_angle != 0:
                    self.controller.map_x, self.controller.map_y = self.rotate_map(self.controller.map_x, self.controller.map_y, rotation_angle)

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