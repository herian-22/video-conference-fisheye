import numpy as np

from src.models.util.moilutils import MoilUtils
from src.models.config import get_icon
import cv2


class ProcessFrameModel:
    @staticmethod
    def process_frame_anypoint(frame, view_config, maps, saved_original_pause_view):
        rotation_angle = view_config["rotation_angle"]
        selected_point_transformation = view_config["selected_point_transformation"]
        pause_view = view_config["pause_view"]
        show_original_fisheye = view_config["show_original_fisheye"]
        horizontal_flip,  vertical_flip = view_config["horizontal_flip"], view_config["vertical_flip"]
        map_x, map_y = maps[0], maps[1]
        if pause_view:
            frame = saved_original_pause_view
        else:
            frame = frame

        if rotation_angle != 0:
            frame = MoilUtils.rotate_image(frame.copy(), rotation_angle)

        anypoint_frame_original = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)
        remapped_view = anypoint_frame_original
        horizontal = view_config.get("horizontal_flip", False)
        vertical = view_config.get("vertical_flip", False)
        # Optional: Flip the remapped view
        if horizontal:
            remapped_view = cv2.flip(remapped_view, 1)  # Flip horizontally
        if vertical:
            remapped_view = cv2.flip(remapped_view, 0)  # Flip vertically
            
        anypoint_frame_original = remapped_view
        if selected_point_transformation:
            remapped_view = ProcessFrameModel.perspective_transform(view_config["selected_point_transformation"],
                                                                    remapped_view, horizontal_flip, vertical_flip)
        else:
            # Lakukan remapping pada current_frame yang telah diputar
            remapped_view = anypoint_frame_original
            
        return remapped_view, anypoint_frame_original

    @staticmethod
    def perspective_transform(selected_point, anypoint_frame, flip_horizontal=False, flip_vertical=False, flip_point=True):
        points = selected_point
        temp_points = [tuple(pt) for pt in points
                       if isinstance(pt, (list, tuple)) and len(pt) == 2
                       and all(isinstance(x, (int, float)) for x in pt)]

        frame_h, frame_w = anypoint_frame.shape[:2]
        w_label, h_label = 640, 480

        # Skala titik ke ukuran frame sebenarnya
        scale_x = frame_w / w_label
        scale_y = frame_h / h_label
        src_points = np.array([[x * scale_x, y * scale_y] for x, y in temp_points], dtype=np.float32)

        # ==== Koreksi titik agar sesuai dengan flip pada anypoint_frame ====
        if flip_horizontal and flip_point:
            # Jika frame sudah di-flip horizontal, maka titik ikut dipantulkan horizontal
            src_points[:, 0] = frame_w - src_points[:, 0]
        if flip_vertical and flip_point:
            # Jika frame sudah di-flip vertical, maka titik ikut dipantulkan vertical
            src_points[:, 1] = frame_h - src_points[:, 1]
        # ===================================================================

        # Hitung ukuran output
        width_top = np.linalg.norm(src_points[0] - src_points[1])
        width_bottom = np.linalg.norm(src_points[3] - src_points[2])
        max_width = max(int(width_top), int(width_bottom))

        height_left = np.linalg.norm(src_points[0] - src_points[3])
        height_right = np.linalg.norm(src_points[1] - src_points[2])
        max_height = max(int(height_left), int(height_right))

        # Titik tujuan
        dst_points = np.array([
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1]
        ], dtype=np.float32)

        # Hitung matriks transformasi
        matrix = cv2.getPerspectiveTransform(src_points, dst_points)

        # Warp hasil perspektif
        warped = cv2.warpPerspective(anypoint_frame, matrix, (max_width, max_height), borderValue=(0, 0, 0))

        if flip_horizontal and flip_vertical:
            warped = cv2.flip(warped, -1)  # Flip horizontal dan vertical sekaligus
        elif flip_horizontal:
            warped = cv2.flip(warped, 1)  # Flip horizontal
        elif flip_vertical:
            warped = cv2.flip(warped, 0)
        return warped

    @staticmethod
    def add_mini_map(frame, anypoint_frame, selected_point_transformation, target_width, target_height):
        """
        Fungsi untuk menambahkan mini-map ke dalam frame.

        Parameters:
        - frame: Gambar asli (frame) yang akan diberi mini-map.
        - anypoint_frame: Gambar yang telah diproses untuk mini-map (sebelumnya di-remap).
        - selected_point_transformation: Flag yang menentukan apakah mini-map perlu ditampilkan.
        - target_width: Lebar dari canvas target (frame).
        - target_height: Tinggi dari canvas target (frame).

        Returns:
        - frame dengan mini-map yang ditambahkan.
        """
        if selected_point_transformation:
            # Hitung rasio aspek dari gambar asli
            original_aspect_ratio = anypoint_frame.shape[1] / anypoint_frame.shape[0]

            # Tentukan ukuran untuk mini-map berdasarkan rasio tersebut
            mini_map_width = target_width // 4  # Sesuaikan ini dengan preferensimu
            mini_map_height = int(mini_map_width / original_aspect_ratio)

            # Pastikan mini-map tidak melebihi tinggi canvas yang tersedia
            if mini_map_height > target_height // 4:
                mini_map_height = target_height // 4
                mini_map_width = int(mini_map_height * original_aspect_ratio)

            # Resize gambar untuk mini-map
            mini_map = cv2.resize(anypoint_frame, (mini_map_width, mini_map_height))

            # Tentukan posisi mini-map dengan margin 1px
            mini_map_x = target_width - mini_map_width  # 1px margin dari sisi kanan
            mini_map_y = 0  # 1px margin dari sisi atas

            # Pastikan ukuran mini-map sesuai dengan ruang yang tersedia
            # Periksa apakah ukuran mini-map sesuai dengan ruang yang ada di frame
            mini_map_width_available = target_width - mini_map_x
            mini_map_height_available = target_height - mini_map_y

            # Sesuaikan ukuran mini-map jika ruang tidak cukup
            mini_map_width = min(mini_map_width, mini_map_width_available)
            mini_map_height = min(mini_map_height, mini_map_height_available)

            # Resize gambar mini-map jika ukuran baru diperlukan
            mini_map = cv2.resize(anypoint_frame, (mini_map_width, mini_map_height))

            # Tempatkan mini-map pada canvas dengan 1px jarak
            frame[mini_map_y:mini_map_y + mini_map_height, mini_map_x:mini_map_x + mini_map_width] = mini_map

        return frame

    @staticmethod
    def put_icon_pause(canvas, x_start=2, y_start=2, text=None, text_offset=5):
        # Mendapatkan path ikon (gunakan fungsi yang telah Anda buat untuk mengambil path)
        icon_image_path = get_icon("pause_png", "path")
        icon_height, icon_width = 25, 25
        # Muat gambar PNG/JPEG menggunakan OpenCV
        icon_image = cv2.imread(icon_image_path, cv2.IMREAD_UNCHANGED)
        resized_icon = cv2.resize(icon_image, (icon_height, icon_width), interpolation=cv2.INTER_AREA)
        x_start += 5
        y_start += 5
        # Add the icon to the canvas
        if resized_icon.shape[2] == 4:  # Check if the icon has an alpha channel
            alpha_channel = resized_icon[:, :, 3] / 255.0
            for c in range(3):  # Apply alpha blending for RGB channels
                canvas[y_start:y_start + icon_height, x_start:x_start + icon_width, c] = (
                        canvas[y_start:y_start + icon_height, x_start:x_start + icon_width, c] * (
                        1 - alpha_channel) +
                        resized_icon[:, :, c] * alpha_channel
                )
        else:
            canvas[y_start:y_start + icon_height, x_start:x_start + icon_width] = resized_icon

        if text is not None:
            text_x = x_start + icon_width + text_offset
            text_y = y_start + icon_height - 6  # biar sejajar secara visual

            cv2.putText(
                canvas,
                text,
                (text_x, text_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,  # font scale
                (255, 255, 255),  # text color (white)
                2,  # thickness
                cv2.LINE_AA
            )
        return canvas

    @staticmethod
    def place_with_aspect_ratio(image, target_width, target_height):
        """Fit an image within the target size, maintaining aspect ratio with padding."""
        src_height, src_width, _ = image.shape
        scale = min(target_width / src_width, target_height / src_height)
        new_width = int(src_width * scale)
        new_height = int(src_height * scale)

        # Resize the source image
        resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_LINEAR)

        # Create a blank (black) image for the target size
        fitted = np.zeros((target_height, target_width, 3), dtype=np.uint8)

        # Calculate offsets to center the resized image
        y_offset = (target_height - new_height) // 2
        x_offset = (target_width - new_width) // 2

        # Place the resized image onto the blank canvas
        fitted[y_offset:y_offset + new_height, x_offset:x_offset + new_width] = resized
        return fitted
