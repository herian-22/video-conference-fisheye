import json
import sys
import os
import shutil
import logging

import cv2
import datetime as dt
from config import resource_path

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


def config_save_record(width: int, height: int, fps: int = 30):
    timestamp = dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    outfile = os.path.join(get_record_dir(), f"record_{timestamp}.avi")
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")  # aman di Win/macOS/Linux
    writer = cv2.VideoWriter(
        outfile,
        fourcc,
        fps, (width, height)  # ukuran frame
    )

    if not writer.isOpened():
        raise RuntimeError("Tidak bisa membuka VideoWriter")

    return writer, outfile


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

    def delete_cache(self):
        """Menghapus cache dari beberapa views_config.json jika ada."""

        cache_dir = get_cache_dir()

        # Daftar path cache untuk berbagai jenis konfigurasi
        cache_paths = [
            os.path.join(cache_dir, 'cache/media/image/views_config.json'),
            os.path.join(cache_dir, 'cache/media/video/views_config.json'),
            os.path.join(cache_dir, 'cache/camera/views_config.json'),
            os.path.join(cache_dir, 'cache/cameraUrl/views_config.json'),
            os.path.join(get_cache_dir(), "cache/views_config.json")
        ]

        # Iterasi melalui semua path cache dan hapus jika ada
        for cache_path in cache_paths:
            if os.path.exists(cache_path):
                try:
                    os.remove(cache_path)
                    logger.info(f"✅ File cache {cache_path} berhasil dihapus.")
                except Exception as e:
                    logger.error(f"❌ Terjadi kesalahan saat menghapus cache {cache_path}: {e}")
            else:
                logger.warning(f"⚠️ Tidak ada cache ditemukan di {cache_path} untuk dihapus.")

        # Panggil ulang fungsi load_views_config untuk memuat ulang cache setelah dihapus
        return self.load_views_config()  # Reload the cache after deleting

    def check_cache_validity(self, cache_path):
        def invalid_and_delete(msg):
            logger.warning(msg)
            self.delete_cache()
            return False

        if not os.path.exists(cache_path):
            return invalid_and_delete(f"❌ File cache {cache_path} tidak ditemukan.")

        try:
            with open(cache_path, "r") as f:
                data = json.load(f)
        except Exception as e:
            return invalid_and_delete(f"❌ Gagal membaca file cache: {e}")

        # Cek views_config
        views = data.get("views_config")
        if not isinstance(views, list) or len(views) == 0:
            return invalid_and_delete("⚠️ views_config tidak ditemukan atau kosong.")
        for view in views:
            if not all(k in view for k in ("type", "method", "args", "crop_value", "rotation_angle",
                                           "rotation_angle_result_anypoint", "selected_point_transformation",
                                           "vertical_flip", "horizontal_flip", "pause_view", "lock_ai_tracking",
                                           "show_original_fisheye", "label")):
                return invalid_and_delete("⚠️ Ada view di views_config yang tidak lengkap.")

        # Cek placement_camera
        if "placement_camera" not in data:
            return invalid_and_delete("⚠️ Variabel placement_camera tidak ditemukan.")

        # Cek resolution_canvas
        res_canvas = data.get("resolution_canvas")
        if (
                not isinstance(res_canvas, dict) or
                "height" not in res_canvas or
                "width" not in res_canvas or
                not isinstance(res_canvas["height"], (int, float)) or
                not isinstance(res_canvas["width"], (int, float))
        ):
            return invalid_and_delete("⚠️ resolution_canvas tidak lengkap atau tidak ditemukan.")

        # Cek resolution_maps
        res_maps = data.get("resolution_maps")
        if (
                not isinstance(res_maps, dict) or
                "height" not in res_maps or
                "width" not in res_maps or
                not isinstance(res_maps["height"], (int, float)) or
                not isinstance(res_maps["width"], (int, float))
        ):
            return invalid_and_delete("⚠️ resolution_maps tidak lengkap atau tidak ditemukan.")
        # cek camera parameters value
        if "camera_parameters" not in data or not isinstance(data["camera_parameters"], list) or len(data["camera_parameters"]) != 2:
            return invalid_and_delete("⚠️ Variabel camera_parameters tidak ditemukan.")
        # cek media parameters value
        if "media_parameters" not in data:
            return invalid_and_delete("⚠️ Variabel camera_parameters tidak ditemukan.")
        if "cameraurl_parameters" not in data:
            return invalid_and_delete("⚠️ Variabel cameraurl_parameters tidak ditemukan.")
        # cek camera parameters value
        if "cameraurl_path" not in data:
            return invalid_and_delete("⚠️ Variabel media_path tidak ditemukan.")
        # cek camera parameters value
        if "media_path" not in data:
            return invalid_and_delete("⚠️ Variabel media_path tidak ditemukan.")

        if "vertical_slider" not in data:
            return invalid_and_delete("⚠️ Variabel vertical_slider tidak ditemukan.")

        if "horizontal_slider" not in data:
            return invalid_and_delete("⚠️ Variabel horizontal_slider tidak ditemukan.")

        if "show_panorama_discussion_mode" not in data:
            return invalid_and_delete("⚠️ Variabel show_panorama_discussion_mode tidak ditemukan.")

        if "index_default_view_presentation_mode" not in data:
            return invalid_and_delete("⚠️ Variabel index_default_view_presentation_mode tidak ditemukan.")

        if "limit_view" not in data:
            return invalid_and_delete("⚠️ Variabel limit_view tidak ditemukan.")

        if "rotation_angle_original_frame" not in data:
            return invalid_and_delete("⚠️ Variabel rotation_angle_original_frame tidak ditemukan.")

        if "latest_source" not in data:
            return invalid_and_delete("⚠️ Variabel latest_source tidak ditemukan.")

        if "password_linux" not in data:
            return invalid_and_delete("⚠️ Variabel password_linux tidak ditemukan.")

        logger.info("✅ Isi file cache sudah valid semua.")
        return True
