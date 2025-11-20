import json
import sys
import os
import shutil
import logging

import cv2
import datetime as dt
from src.models.config import resource_path

logger = logging.getLogger(__name__)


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


class CacheModel:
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
