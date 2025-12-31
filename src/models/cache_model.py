import json
import sys
import os
import shutil
import logging
import tempfile

import cv2
import datetime as dt
from src.models.config import resource_path
import threading

logger = logging.getLogger(__name__)
_cache_lock = threading.Lock()


def get_cache_dir():
    """Dapatkan folder cache writable di user directory."""
    if sys.platform == "win32":
        base = os.getenv('LOCALAPPDATA') or os.path.expanduser("~\\AppData\\Local")
    elif sys.platform == "darwin":
        base = os.path.expanduser('~/Library/Application Support')
    elif sys.platform.startswith('linux'):
        # Linux-based systems (including Raspberry Pi)
        base = os.path.expanduser('~/.local/share')
    else:
        raise OSError(f"Unsupported platform: {sys.platform}")

    cache_dir = os.path.join(base, "video_conference_cache")
    os.makedirs(cache_dir, exist_ok=True)
    return cache_dir


def get_record_dir():
    """Return path '~/Videos/Moil Video Conference' (Win/Linux) atau '~/Movies/Moil Video Conference' (macOS)."""
    home = os.path.expanduser("~")
    if sys.platform.startswith("win"):
        videos_dir = os.path.join(home, "Videos")
    elif sys.platform == "darwin":
        videos_dir = os.path.join(home, "Movies")  # default di macOS
    else:
        videos_dir = os.path.join(home, "Videos")  # Linux

    record_dir = os.path.join(videos_dir, "Record Moil Video Conference")
    os.makedirs(record_dir, exist_ok=True)
    return record_dir


def get_sub_folder_record_dir(session_ts: str = None) -> str:
    """
    Folder khusus per-sesi: .../FisheyeRecordings/session_YYYY-mm-dd_HH-MM-SS
    """
    if session_ts is None:
        session_ts = dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    record_dir = os.path.join(get_record_dir(), f"recorded_{session_ts}")
    os.makedirs(record_dir, exist_ok=True)
    return record_dir


# Gunakan nilai default statis, misalnya 25.0
def config_save_record(width_original: int, height_original: int, width_preview: int, height_preview: int,
                       fps: float = 25.0):
    session_dir = get_sub_folder_record_dir()
    original_path = os.path.join(session_dir, f"2.record_original_fisheye.avi")
    preview_path = os.path.join(session_dir, f"1.record_preview_video_conference.avi")

    # Pastikan FPS adalah integer jika menggunakan MJPG
    # Beberapa implementasi VideoWriter memerlukan integer untuk FPS
    fps_int = int(round(fps))

    fourcc = cv2.VideoWriter_fourcc(*"MJPG")  # aman di Win/macOS/Linux

    # Gunakan fps_int di sini
    original_writer = cv2.VideoWriter(original_path, fourcc, fps_int, (width_original, height_original))
    if not original_writer.isOpened():
        raise RuntimeError("Tidak bisa membuka VideoWriter (original)")

    # Dan gunakan fps_int di sini juga
    preview_writer = cv2.VideoWriter(preview_path, fourcc, fps_int, (width_preview, height_preview))
    if not preview_writer.isOpened():
        raise RuntimeError("Tidak bisa membuka VideoWriter (preview)")

    writer = {"main": original_writer, "preview": preview_writer}
    outfile = {"main": original_path, "preview": preview_path}

    return original_writer, preview_writer, outfile, session_dir


def atomic_write_json(path: str, data: dict):
    """
        Tulis JSON secara atomik:
        - tulis ke file sementara
        - flush + fsync
        - os.replace ke file asli (atomic di Windows & Linux)
        """
    dir_name = os.path.dirname(path) or "."
    base_name = os.path.basename(path)

    # buat file sementara di folder yang sama
    fd, tmp_path = tempfile.mkstemp(prefix=base_name + ".", dir=dir_name)
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, indent=4)
            f.flush()
            os.fsync(f.fileno())

        # ganti file lama dengan yang baru (atomic)
        os.replace(tmp_path, path)
    except Exception:
        # kalau gagal, coba hapus file tmp
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except OSError:
            pass
        raise


class CacheModel:
    def __init__(self):
        self.side_bar_show = None
        self.scale_environment = None
        self.placement_camera = None
        self.rotation_angle_original_frame = None
        self.limit_view = None
        self.vertical_slider = None
        self.horizontal_slider = None
        self.show_panorama_discussion_mode = None
        self.index_default_view_presentation_mode = None
        self.anypoint_on_top = None
        self.mode_view = None
        self.load_views_config()
        self.load_config()

    def load_config(self, cache_path=os.path.join(get_cache_dir(), "cache/views_config.json")):
        """Load resolution from the cache file."""
        try:
            with open(cache_path, 'r') as file:
                data = json.load(file)
                self.scale_environment = data["scale_environment"]
                self.placement_camera = data["placement_camera"]
                self.vertical_slider = data[self.placement_camera]["vertical_slider"]
                self.horizontal_slider = data[self.placement_camera]["horizontal_slider"]
                self.show_panorama_discussion_mode = data[self.placement_camera]["show_panorama_discussion_mode"]
                self.index_default_view_presentation_mode = data[self.placement_camera][
                    "index_default_view_presentation_mode"]
                self.limit_view = data[self.placement_camera]["limit_view"]
                self.rotation_angle_original_frame = data[self.placement_camera]["rotation_angle_original_frame"]
                self.anypoint_on_top = data[self.placement_camera]["anypoint_on_top"]
                self.mode_view = data[self.placement_camera]["mode_view"]
                self.side_bar_show = data[self.placement_camera]["side_bar_show"]
        except (FileNotFoundError, json.JSONDecodeError, ValueError) as e:
            logger.error(f"Error loading config data: {e}")

    @staticmethod
    def reset_cache(cache_path):
        model_path = resource_path('models/util/views_config.json')
        if os.path.exists(model_path):
            shutil.copy(model_path, cache_path)
            logger.info(f"✅ File cache berhasil disalin dari model ke {cache_path}.")
        else:
            logger.error(f"❌ File model tidak ditemukan! Tidak bisa membuat cache untuk {cache_path}.")
            return None

    def load_views_config(self):
        """Muat ulang konfigurasi views_config dari file yang sesuai jika cache tidak ditemukan."""

        # Path file untuk cache dan model
        cache_dir = get_cache_dir()

        # Daftar path cache untuk berbagai jenis konfigurasi
        cache_paths = [
            os.path.join(cache_dir, 'cache/media/image/views_config.json'),
            os.path.join(cache_dir, 'cache/media/video/views_config.json'),
            os.path.join(cache_dir, 'cache/camera/views_config.json'),
            os.path.join(cache_dir, 'cache/cameraUrl/views_config.json'),
            os.path.join(get_cache_dir(), "cache/views_config.json")
        ]

        # Path model
        model_path = resource_path('models/util/views_config.json')

        # Iterasi melalui semua path cache
        for cache_path in cache_paths:
            # Jika file cache tidak ditemukan, salin dari model
            if not os.path.exists(cache_path):
                logger.warning(f"⚠️ File cache {cache_path} tidak ditemukan, menyalin dari model...")

                # Pastikan folder cache ada
                os.makedirs(os.path.dirname(cache_path), exist_ok=True)

                # Salin file dari model ke cache
                try:
                    if os.path.exists(model_path):
                        shutil.copy(model_path, cache_path)
                        logger.info(f"✅ File cache berhasil disalin dari model ke {cache_path}.")
                    else:
                        logger.error(f"❌ File model tidak ditemukan! Tidak bisa membuat cache untuk {cache_path}.")
                        return None
                except Exception as e:
                    logger.error(f"❌ Terjadi kesalahan saat menyalin file {cache_path}: {e}")
                    return None
            else:
                self.check_cache_validity(cache_path)

        return cache_paths

    def delete_cache(self, cache_path):
        """Menghapus cache dari beberapa views_config.json jika ada."""

        if os.path.exists(cache_path):
            try:
                os.remove(cache_path)
                logger.info(f"✅ File cache {cache_path} berhasil dihapus.")
            except Exception as e:
                logger.error(f"❌ Terjadi kesalahan saat menghapus cache {cache_path}: {e}")
        else:
            logger.warning(f"⚠️ Tidak ada cache ditemukan di {cache_path} untuk dihapus.")

        # 3) Regenerasi cache dari model
        return self.load_views_config()  # membuat ulang file cache jika belum ada

    def check_cache_validity(self, cache_path, file_import=False):
        def invalid_and_delete(msg):
            logger.warning(msg)
            if not file_import:
                self.delete_cache(cache_path)
            return False

        if not os.path.exists(cache_path):
            return invalid_and_delete(f"❌ File cache {cache_path} tidak ditemukan.")

        try:
            with open(cache_path, "r") as f:
                data = json.load(f)
        except Exception as e:
            return invalid_and_delete(f"❌ Gagal membaca file cache: {e}")

        DEFAULTS = [0, 0, 5]

        def _normalize_args(args):
            a = list(args) if isinstance(args, (list, tuple)) else []
            if len(a) < 3:
                a += [None] * (3 - len(a))
            elif len(a) > 3:
                a = a[:3]

            new_args = []
            changed = False
            for i in range(3):
                val = a[i]
                if val is None:
                    val = DEFAULTS[i]
                    changed = True
                new_args.append(val)
            return new_args, changed

        # List of directions to loop through (UP, DOWN, FRONT)
        directions = ["UP", "DOWN", "FRONT"]
        changed_any = False
        for direction in directions:

            if direction not in data:
                return invalid_and_delete(f"⚠️ Data untuk {direction} tidak ditemukan.")

            data_temp = data[direction]
            # Cek views_config
            views = data_temp["views_config"]
            if not isinstance(views, list) or len(views) != 10:
                return invalid_and_delete("⚠️ views_config tidak ditemukan atau kosong.")
            for view in views:
                required_keys = (
                    "type", "method", "args", "crop_value", "rotation_angle",
                    "rotation_angle_result_anypoint", "selected_point_transformation",
                    "vertical_flip", "horizontal_flip", "pause_view", "name_parameter_pause", "lock_ai_tracking",
                    "show_original_fisheye", "label", "pointer"
                )
                if not all(k in view for k in required_keys):
                    return invalid_and_delete("⚠️ Ada view di views_config yang tidak lengkap.")
                view["args"] = _normalize_args(view.get("args"))
            # Cek resolution_canvas
            res_canvas = data_temp.get("resolution_canvas")
            if (
                    not isinstance(res_canvas, dict) or
                    "height" not in res_canvas or
                    "width" not in res_canvas or
                    not isinstance(res_canvas["height"], (int, float)) or
                    not isinstance(res_canvas["width"], (int, float))
            ):
                return invalid_and_delete("⚠️ resolution_canvas tidak lengkap atau tidak ditemukan.")

            # Cek resolution_maps
            res_maps = data_temp.get("resolution_maps")
            if (
                    not isinstance(res_maps, dict) or
                    "height" not in res_maps or
                    "width" not in res_maps or
                    not isinstance(res_maps["height"], (int, float)) or
                    not isinstance(res_maps["width"], (int, float))
            ):
                return invalid_and_delete("⚠️ resolution_maps tidak lengkap atau tidak ditemukan.")

            # Cek other variables
            for var in ["vertical_slider", "horizontal_slider", "show_panorama_discussion_mode",
                        "index_default_view_presentation_mode", "limit_view", "rotation_angle_original_frame",
                        "anypoint_on_top", "mode_view", "side_bar_show"]:
                if var not in data_temp:
                    return invalid_and_delete(f"⚠️ Variabel {var} di {direction} tidak ditemukan.")

        #End Looping
        if changed_any:
            try:
                os.makedirs(os.path.dirname(cache_path), exist_ok=True)
                with open(cache_path, "w") as f:
                    json.dump(data, f, indent=4)
            except Exception as e:
                return invalid_and_delete(f"❌ Gagal menyimpan perubahan ke cache: {e}")

        if "scale_environment" not in data:
            return invalid_and_delete("⚠️ Variabel scale_environment tidak ditemukan.")

        # Cek placement_camera
        if "placement_camera" not in data:
            return invalid_and_delete("⚠️ Variabel placement_camera tidak ditemukan.")

        # cek camera parameters value
        if ("camera_parameters" not in data or not isinstance(data["camera_parameters"], list) or
                len(data["camera_parameters"]) != 2):
            return invalid_and_delete("⚠️ Variabel camera_parameters tidak ditemukan.")

        # cek media parameters value
        if "media_parameters" not in data:
            return invalid_and_delete("⚠️ Variabel camera_parameters tidak ditemukan.")

        if "cameraurl_parameters" not in data:
            return invalid_and_delete("⚠️ Variabel cameraurl_parameters tidak ditemukan.")

        # cek camera parameters value
        if "media_path" not in data:
            return invalid_and_delete("⚠️ Variabel media_path tidak ditemukan.")

        # cek camera parameters value
        if "cameraurl_path" not in data:
            return invalid_and_delete("⚠️ Variabel media_path tidak ditemukan.")

        if "latest_source" not in data:
            return invalid_and_delete("⚠️ Variabel latest_source tidak ditemukan.")

        if "password_linux" not in data:
            return invalid_and_delete("⚠️ Variabel password_linux tidak ditemukan.")

        if "token" not in data:
            return invalid_and_delete("⚠️ Variabel token tidak ditemukan.")

        if "expired_token" not in data:
            return invalid_and_delete("⚠️ Variabel expired_token tidak ditemukan.")

        logger.info("✅ Isi file cache sudah valid semua.")
        return True

    @staticmethod
    def update_cache(
            cache_path=os.path.join(get_cache_dir(), "cache/views_config.json"),
            camera=None,  # (device, params)
            media=None,  # (params, media_path)
            cameraurl=None,  # (params, url_path)
            latest_source=None,  # string
            password_linux=None,  # string
            placement_camera=None,  # string
            vertical_slider=None,  # integer
            horizontal_slider=None,  # integer
            show_panorama_discussion_mode=None,  # boolean
            index_default_view_presentation_mode=None,  # integer
            limit_view=None,  # integer
            anypoint_on_top=None,  # boolean
            mode_view=None,  # string
            side_bar_show=None,  # boolean
            label=None,   # (index (int), name_label (str), font_size (int), position (str))
            move_view_config=None,  # (old_index (int), new_index (int))
            change_status_pause=None,  # (index (int), status (bool), name_camera_parameter (str))
            rotation_angle_original_frame=None,  # integer
            change_status_show_original_fisheye=None,  # (index (int), status (bool))
            change_point_transformation=None,  # (index (int), point [])
            change_args=None,  # (index (int), alpha/pitch/alpha_max (int), beta/yaw/alpha (int), zoom/zoom/beta (int))
            change_rotation_original_view=None,  # (index (int), rotation (int))
            change_rotation_anypoint_view=None,  # (index (int), rotation (int))
            change_vertical_flip=None,  # (index (int), status (bool))
            change_horizontal_flip=None,  # (index (int), status (bool))
            resolution_maps=None,   # (width, height) (int).
            resolution_canvas=None,  # (width, height) (int).
            change_method_maps=None,  # (index, method) (int, str)
    ):
        """
            Satu pintu update cache.

            Contoh:
            - self.update_cache(camera=(device, params))
            - self.update_cache(media=(media_params, media_path))
            - self.update_cache(latest_source="camera")
            - self.update_cache(camera=(device, params), latest_source="camera")
            """
        with _cache_lock:
            # pastikan folder cache-nya ada
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)

            # load data dari file
            try:
                with open(cache_path, "r") as f:
                    data = json.load(f)
            except FileNotFoundError:
                logger.error("File cache tidak ditemukan!")
                return
            except json.JSONDecodeError:
                logger.error("File cache memiliki format JSON yang tidak valid!")
                return

            if placement_camera is not None:
                # kalau dipanggil dengan argumen, pakai itu dan simpan ke self
                placement_camera = str(placement_camera)
            else:
                # kalau tidak ada argumen, ambil dari file
                placement_camera = data.get("placement_camera")

            # 2. Kalau masih kosong / None, pakai "default"
            if not placement_camera:
                placement_camera = "UP"

            # simpan kembali nama profile aktif ke JSON
            data["placement_camera"] = placement_camera

            # 3. Pastikan ada dict untuk profile itu
            if placement_camera not in data or not isinstance(data[placement_camera], dict):
                data[placement_camera] = {}

            # 4. Ini dict config untuk profile yang aktif sekarang
            placement_camera = data[placement_camera]

            if vertical_slider is not None:
                placement_camera["vertical_slider"] = vertical_slider

            if horizontal_slider is not None:
                placement_camera["horizontal_slider"] = horizontal_slider

            if show_panorama_discussion_mode is not None:
                placement_camera["show_panorama_discussion_mode"] = show_panorama_discussion_mode

            if index_default_view_presentation_mode is not None:
                placement_camera["index_default_view_presentation_mode"] = index_default_view_presentation_mode

            if limit_view is not None:
                placement_camera["limit_view"] = limit_view

            if anypoint_on_top is not None:
                placement_camera["anypoint_on_top"] = anypoint_on_top

            if side_bar_show is not None:
                placement_camera["side_bar_show"] = side_bar_show

            if mode_view is not None:
                placement_camera["mode_view"] = str(mode_view)

            if resolution_maps is not None:
                width, height = resolution_maps
                placement_camera["resolution_maps"]["width"] = width
                placement_camera["resolution_maps"]["height"] = height

            if resolution_canvas is not None:
                width, height = resolution_canvas
                placement_camera["resolution_canvas"]["width"] = width
                placement_camera["resolution_canvas"]["height"] = height

            if label is not None:
                index, name_label, font_size, position = label
                placement_camera["views_config"][index]["label"][0] = name_label
                placement_camera["views_config"][index]["label"][1] = font_size
                placement_camera["views_config"][index]["label"][2] = position

            if change_args is not None:
                index, alpha, beta, zoom = change_args
                placement_camera["views_config"][index]["args"][0] = alpha
                placement_camera["views_config"][index]["args"][1] = beta
                placement_camera["views_config"][index]["args"][2] = zoom

            if change_rotation_original_view is not None:
                index, rotation_angle = change_rotation_original_view
                placement_camera["views_config"][index]["rotation_angle"] = rotation_angle

            if change_rotation_anypoint_view is not None:
                index, rotation_angle = change_rotation_anypoint_view
                placement_camera["views_config"][index]["rotation_angle_result_anypoint"] = rotation_angle

            if change_method_maps is not None:
                index, method = change_method_maps
                placement_camera["views_config"][index]["method"] = method

            if move_view_config is not None:
                old_index, new_index = move_view_config
                views_config = placement_camera["views_config"]
                if 0 <= old_index < len(views_config) and 0 <= new_index < len(views_config):
                    placement_camera["views_config"][old_index], placement_camera["views_config"][new_index] = placement_camera["views_config"][new_index], placement_camera["views_config"][old_index]

            if change_status_pause is not None:
                index, status, name_camera_parameter = change_status_pause
                placement_camera["views_config"][index]["pause_view"] = status
                if status:
                    placement_camera["views_config"][index][
                        "name_parameter_pause"] = name_camera_parameter
                else:
                    placement_camera["views_config"][index][
                        "name_parameter_pause"] = None

            if change_status_show_original_fisheye is not None:
                index, status = change_status_show_original_fisheye
                placement_camera["views_config"][index]["show_original_fisheye"] = status

            if change_point_transformation is not None:
                index, point = change_point_transformation
                placement_camera["views_config"][index]["selected_point_transformation"] = point

            if change_vertical_flip is not None:
                index, value = change_vertical_flip
                placement_camera["views_config"][index]["vertical_flip"] = value

            if change_horizontal_flip is not None:
                index, value = change_horizontal_flip
                placement_camera["views_config"][index]["horizontal_flip"] = value

            if change_point_transformation is not None:
                index, point = change_point_transformation
                placement_camera["views_config"][index]["selected_point_transformation"] = point

            if rotation_angle_original_frame is not None:
                placement_camera["rotation_angle_original_frame"] = rotation_angle_original_frame
            # ----- CAMERA -----
            if camera is not None:
                device, params = camera
                data["camera_parameters"] = [device, params]

            # ----- MEDIA -----
            if media is not None:
                params, media_path = media

                data["media_parameters"] = params
                data["media_path"] = media_path

            # ----- CAMERA URL -----
            if cameraurl is not None:
                params, url_path = cameraurl
                data["cameraurl_parameters"] = params
                data["cameraurl_path"] = url_path

            # ----- LATEST SOURCE -----
            if latest_source is not None:
                data["latest_source"] = latest_source

            # ----- PASSWORD LINUX -----
            if password_linux is not None:
                data["password_linux"] = password_linux

            # simpan kembali ke cache_path secara atomik
            try:
                atomic_write_json(cache_path, data)
            except Exception as e:
                logger.error(f"Gagal menyimpan file cache: {e}")
