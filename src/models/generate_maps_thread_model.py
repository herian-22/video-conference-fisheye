import math

import cv2
from PySide6.QtCore import QThread, Signal


class GenerateMapsThreadModel(QThread):
    """
        A thread for generating and processing mapping data for different camera views.

        This class handles the generation, rotation, cropping, and resizing of map data
        used in image transformation workflows. It emits progress, completion, and error
        signals to communicate with the main application thread during processing.

        Parameters
        ----------
        controller : object
            A controller instance responsible for managing views configuration and
            storing map data. It must implement the following attributes and methods:
            - `views_config`: list of dicts containing configuration for each view.
            - `reload_views_config()`: reloads or refreshes the view configuration.
            - `resize_maps(map_x, map_y, is_panorama)`: resizes the maps appropriately.
            - `maps` and `maps_pano`: lists to store processed maps.

        Signals
        -------
        progress : Signal(int)
            Emitted with the percentage of completion (0–100).
        finished : Signal()
            Emitted when all maps are successfully generated.
        error_signal : Signal(str)
            Emitted when an exception occurs, with the error message as argument.

        Methods
        -------
        rotate_map(map_x, map_y, angle_degrees)
            Rotates the input maps by a specified angle in degrees.

        largest_rotated_rect(w, h, angle, margin=0.98)
            Computes the width and height of the largest possible axis-aligned rectangle
            inside a rotated rectangle of given dimensions.

        crop_around_center(image, width, height)
            Crops an image around its center to the specified width and height.

        run()
            Main execution function for the thread. Iterates through each view configuration,
            generates and processes maps, applies rotation and cropping, and stores results.

        Raises
        ------
        Exception
            If an unexpected error occurs during processing. The exception message is
            emitted through `error_signal`.

        Examples
        --------
        >>> thread = GenerateMapsThreadModel(controller)
        >>> thread.progress.connect(lambda p: print(f"Progress: {p}%"))
        >>> thread.finished.connect(lambda: print("Processing done!"))
        >>> thread.start()
    """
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
            Compute the width and height of the largest possible axis-aligned rectangle
            that fits within a rotated rectangle of size (w, h).

            Parameters
            ----------
            w : float
                Original rectangle width.
            h : float
                Original rectangle height.
            angle : float
                Rotation angle in radians.
            margin : float, optional
                Safety scaling factor (0 < margin <= 1). Reduces size slightly to
                avoid black borders after rotation. Default is 0.98.

            Returns
            -------
            cropped_w : float
                Width of the largest axis-aligned rectangle inside the rotated rectangle.
            cropped_h : float
                Height of the largest axis-aligned rectangle inside the rotated rectangle.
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
        """
            Crop an image around its center to the specified width and height.

            Parameters
            ----------
            image : numpy.ndarray
                The input image to be cropped.
            width : int
                Desired width of the cropped image.
            height : int
                Desired height of the cropped image.

            Returns
            -------
            numpy.ndarray
                Cropped image centered within the original.
        """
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
        """
            Execute the map generation and processing pipeline.

            This function is called when the thread starts. It:
            - Reloads view configurations from the controller.
            - Iterates through each view configuration.
            - Generates, rotates, resizes, and crops mapping matrices.
            - Updates the controller with processed maps.
            - Emits progress, completion, or error signals.

            Emits
            -----
            progress : int
                The completion percentage (0–100).
            finished : None
                When all processing is successfully completed.
            error_signal : str
                If any exception occurs during execution.
        """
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