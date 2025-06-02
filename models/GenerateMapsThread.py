from PySide6.QtCore import QThread, Signal


class GenerateMapsThread(QThread):
    progress = Signal(int)
    finished = Signal()
    error_signal = Signal(str)

    def __init__(self, controller):
        super().__init__()
        self.controller = controller

    def run(self):
        try:
            print("Starting thread")
            self.controller.reload_views_config()

            if not hasattr(self.controller, 'maps') or self.controller.maps is None:
                self.controller.maps = []
            if not hasattr(self.controller, 'maps_pano') or self.controller.maps_pano is None:
                self.controller.maps_pano = []

            total = len(self.controller.views_config)

            for i, view in enumerate(self.controller.views_config):

                # Simulasi delay dan dummy data
                import time
                time.sleep(0.5)

                ori_map_x, ori_map_y = view["method"](*view["args"])
                is_panorama = view["type"] == "panorama"

                # dummy resize_maps
                self.controller.map_x, self.controller.map_y = self.controller.resize_maps(ori_map_x, ori_map_y, is_panorama)

                if is_panorama:
                    height_map, width_map = self.controller.map_x.shape[:2]

                    crop_top_percent = self.controller.crop_value[0] / 100.0
                    crop_btm_percent = self.controller.crop_value[1] / 100.0
                    crop_right_percent = self.controller.crop_value[2] / 100.0
                    crop_left_percent = self.controller.crop_value[3] / 100.0

                    crop_top = int(height_map * crop_top_percent)
                    crop_btm = int(height_map * crop_btm_percent)
                    crop_left = int(width_map * crop_left_percent)
                    crop_right = int(width_map * crop_right_percent)

                    map_x_cropped = self.controller.map_x[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]
                    map_y_cropped = self.controller.map_y[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]

                    self.controller.map_x = map_x_cropped
                    self.controller.map_y = map_y_cropped

                    if i < len(self.controller.maps_pano):
                        self.controller.maps_pano[i] = (self.controller.map_x, self.controller.map_y)
                    else:
                        self.controller.maps_pano.append((self.controller.map_x, self.controller.map_y))
                else:
                    if i < len(self.controller.maps):
                        self.controller.maps[i] = (self.controller.map_x, self.controller.map_y)
                    else:
                        self.controller.maps.append((self.controller.map_x, self.controller.map_y))

                progress_percent = int((i + 1) / total * 100)
                self.progress.emit(progress_percent)

            self.finished.emit()
        except Exception as e:
            self.error_signal.emit(str(e))