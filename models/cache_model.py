import json
import sys
import os
import shutil
import logging
import time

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

def get_sub_folder_record_dir(session_ts: str = None) -> str:
    """
    Folder khusus per-sesi: .../FisheyeRecordings/session_YYYY-mm-dd_HH-MM-SS
    """
    if session_ts is None:
        session_ts = dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    record_dir = os.path.join(get_record_dir(), f"recorded_{session_ts}")
    os.makedirs(record_dir, exist_ok=True)
    return record_dir

def config_save_record(width_original: int, height_original: int, width_preview: int, height_preview: int, fps: int = 30):
    session_dir = get_sub_folder_record_dir()
    original_path = os.path.join(session_dir, f"2.record_original_fisheye.avi")
    preview_path = os.path.join(session_dir, f"1.record_preview_video_conference.avi")
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")  # aman di Win/macOS/Linux

    original_writer = cv2.VideoWriter(original_path, fourcc, fps, (width_original, height_original))
    if not original_writer.isOpened():
        raise RuntimeError("Tidak bisa membuka VideoWriter (original)")

    preview_writer = cv2.VideoWriter(preview_path, fourcc, fps, (width_preview, height_preview))
    if not preview_writer.isOpened():
        raise RuntimeError("Tidak bisa membuka VideoWriter (preview)")

    writer = {"main": original_writer, "preview": preview_writer}
    outfile = {"main": original_path, "preview": preview_path}

    return writer, outfile, session_dir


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

    def _json_key(self, obj):
        """Kembalikan string kunci yang stabil & hashable untuk objek arbitrer."""
        try:
            return json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)
        except Exception:
            return repr(obj)

    def _key_for_views_config_item(self, it: dict) -> str:
        """
        Kunci unik khusus untuk item views_config:
        gabungkan (type, method, args, crop_value, label).
        Ini memastikan sudut/parameter beda tidak “didup” hanya karena label sama.
        """
        t = it.get("type")
        m = it.get("method")
        args = tuple(it.get("args", []))
        crop = tuple(it.get("crop_value", []))
        label = it.get("label", None)  # bisa list; pakai json string
        return f"{t}|{m}|{args}|{crop}|{self._json_key(label)}"

    def _item_key_generic(self, it):
        """Kunci generik untuk item list selain views_config."""
        return self._json_key(it)

    def _merge_lists_unique(self,old_list, new_list, list_name=None):
        """
        Gabungkan list:
          - item lama dipertahankan (urutan lama tetap),
          - tambahkan item baru yang belum ada (berdasar kunci),
          - kunci khusus untuk 'views_config'.
        """
        if not isinstance(old_list, list):
            return old_list
        if not isinstance(new_list, list):
            return old_list

        if list_name == "views_config":
            def _k(it):
                if isinstance(it, dict):
                    return self._key_for_views_config_item(it)
                return self._item_key_generic(it)
        else:
            def _k(it):
                return self._item_key_generic(it)

        result = list(old_list)
        seen = set(_k(x) for x in result)

        for it in (new_list or []):
            key = _k(it)
            if key not in seen:
                result.append(it)
                seen.add(key)
        return result

    def _deep_merge_keep_old(self,old, new, current_key=None):
        """
        Deep-merge dengan aturan:
          - dict: rekursif per key (old wins),
          - list: deduplikasi via _merge_lists_unique (old wins + add new),
          - tipe lain: kembalikan nilai lama.
        """
        if isinstance(old, dict) and isinstance(new, dict):
            merged = {}
            keys = set(old.keys()) | set(new.keys())
            for k in keys:
                if k in old and k in new:
                    merged[k] = self._deep_merge_keep_old(old[k], new[k], current_key=k)
                elif k in old:
                    merged[k] = old[k]  # old wins
                else:
                    merged[k] = new[k]  # key baru dari new
            return merged

        if isinstance(old, list) and isinstance(new, list):
            return self._merge_lists_unique(old, new, list_name=current_key)

        return old  # scalar/tipe beda → pertahankan nilai lama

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

        # 1) Backup konten lama (per-file)
        backup_data = {}
        for cache_path in cache_paths:
            if os.path.exists(cache_path):
                try:
                    with open(cache_path, "r", encoding="utf-8") as f:
                        backup_data[cache_path] = json.load(f)
                    logger.info(f"🧩 Backup cache dari {cache_path}")
                except Exception as e:
                    logger.warning(f"⚠️ Gagal backup {cache_path}: {e}")

        # Simpan backup ke file timestamp (opsional tapi berguna buat audit/debug)
        if backup_data:
            ts = time.strftime("%Y%m%d-%H%M%S")
            backup_file = os.path.join(cache_dir, f"views_config.backup.{ts}.json")
            try:
                os.makedirs(cache_dir, exist_ok=True)
                with open(backup_file, "w", encoding="utf-8") as f:
                    json.dump(backup_data, f, ensure_ascii=False, indent=2)
                logger.info(f"💾 Backup gabungan disimpan: {backup_file}")
            except Exception as e:
                logger.warning(f"⚠️ Gagal menyimpan file backup gabungan: {e}")

        # 2) Hapus file cache
        for cache_path in cache_paths:
            if os.path.exists(cache_path):
                try:
                    os.remove(cache_path)
                    logger.info(f"✅ File cache {cache_path} berhasil dihapus.")
                except Exception as e:
                    logger.error(f"❌ Terjadi kesalahan saat menghapus cache {cache_path}: {e}")
            else:
                logger.warning(f"⚠️ Tidak ada cache ditemukan di {cache_path} untuk dihapus.")

        # 3) Regenerasi cache dari model
        created_paths = self.load_views_config()  # membuat ulang file cache jika belum ada

        # 4) Merge: tambahkan data baru ke data lama, tapi data lama tetap dipertahankan
        if backup_data:
            for cache_path in cache_paths:
                if not os.path.exists(cache_path):
                    continue
                try:
                    with open(cache_path, "r", encoding="utf-8") as f:
                        fresh = json.load(f)
                except Exception as e:
                    logger.warning(f"⚠️ Gagal membaca cache baru {cache_path} untuk merge: {e}")
                    continue

                old = backup_data.get(cache_path)
                if old is None:
                    # Tidak ada backup untuk file ini, lewati
                    continue

                merged = self._deep_merge_keep_old(old, fresh)  # old wins + add new
                try:
                    with open(cache_path, "w", encoding="utf-8") as f:
                        json.dump(merged, f, ensure_ascii=False, indent=4)
                    logger.info(f"🔁 Merged backup ke cache baru: {cache_path}")
                except Exception as e:
                    logger.warning(f"⚠️ Gagal menulis hasil merge ke {cache_path}: {e}")

        # 5) Opsional: validasi lagi setelah merge
        for cache_path in cache_paths:
            if os.path.exists(cache_path):
                try:
                    self.check_cache_validity(cache_path)
                except Exception as e:
                    logger.warning(f"⚠️ Validasi pasca-merge gagal untuk {cache_path}: {e}")

        return created_paths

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

        if "token" not in data:
            return invalid_and_delete("⚠️ Variabel token tidak ditemukan.")

        if "expired_token" not in data:
            return invalid_and_delete("⚠️ Variabel expired_token tidak ditemukan.")

        logger.info("✅ Isi file cache sudah valid semua.")
        return True
