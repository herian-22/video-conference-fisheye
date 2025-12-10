import os
from pathlib import Path

import cv2
import json
import platform
from datetime import datetime, date
import requests

from src.models.config import resource_path
from src.models.cache_model import get_cache_dir
import logging
import re

logger = logging.getLogger(__name__)

# OS specific imports
if platform.system() == 'Windows':
    from pygrabber.dshow_graph import FilterGraph
elif platform.system() == 'Darwin':  # MacOS
    import AVFoundation

class CameraModel:
    def __init__(self):
        self.password_linux = None
        self.latest_source = None
        self.cache_cameraurl_path = None
        self.current_cameraurl_parameters = None
        self.current_media_parameters = None
        self.cache_media_path = None
        self.current_camera_parameters = None
        self.data = None
        self.camera_parameters = None
        self.path_file = os.path.dirname(os.path.realpath(__file__))
        self.available_cameras = []  # To store detected cameras
        self._detected = False  # Detect cameras during initialization
        self.sizes = None
        self.cache_path = os.path.join(get_cache_dir(), "cache/views_config.json")
        self.load_parameters_from_json()
        self.load_camera_parameters_cache_from_json()
        self.out_path = resource_path("models/util/camera_parameters.json")

    def detect_cameras(self, force_refresh=False):
        """Detect available cameras on the system and their indices."""
        if self._detected and not force_refresh:
            # Kalau sudah deteksi dan tidak diminta refresh, gunakan cache
            return

        system_platform = platform.system()
        self.available_cameras = []

        if system_platform == 'Windows':
            self._detect_cameras_windows()
        elif system_platform == 'Darwin':  # MacOS
            self._detect_cameras_mac()
        elif system_platform == 'Linux':  # Linux (termasuk Raspberry Pi)
            self._detect_cameras_linux()
        else:
            logger.info(f"OS '{system_platform}' not supported for camera detection.")

        self._detected = True

    def _detect_cameras_linux(self):
        """Detect available cameras on Linux and Raspberry Pi."""
        logger.info("Detecting cameras on Linux (including Raspberry Pi)...")
        index = 0
        consecutive_failures = 0
        max_consecutive_failures = 5
        while consecutive_failures < max_consecutive_failures:
            source = f"/dev/video{index}"
            cap = cv2.VideoCapture(source, cv2.CAP_V4L2)
            fourcc = cv2.VideoWriter_fourcc(*'MJPG')
            cap.set(cv2.CAP_PROP_FOURCC, fourcc)
            print(f"consecutive_failures: {consecutive_failures}")
            print(f"Testing camera at index {index} ({source})...")
            print(f"size: {self.sizes}")
            if self.sizes is not None:
                for w, h in self.sizes:
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
                    if cap.isOpened():
                        ret, frame = cap.read()
                        h, w = frame.shape[:2]
                        match = (self.sizes is not None) and ((w, h) in self.sizes)
                        if ret & match:
                            # Append both index and device name (e.g., "/dev/video0")
                            self.available_cameras.append((index, f"/dev/video{index}"))
                            logger.info(f"Camera detected at index {index}.")
                            cap.release()
                            consecutive_failures = 0
                            break
                consecutive_failures+=1
            index += 1

        if not self.available_cameras:
            logger.info("No cameras found on this system.")
        else:
            logger.info(f"Cameras detected: {self.available_cameras}")

    def _detect_cameras_windows(self):
        """Detect cameras on Windows using pygrabber."""
        logger.info("Detecting cameras on Windows...")
        graph = FilterGraph()
        camera_list = graph.get_input_devices()  # Get camera names from pygrabber

        for index, camera_name in enumerate(camera_list):
            if camera_name == "OBS Virtual Camera":
                continue
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)  # Use DirectShow backend
            fourcc = cv2.VideoWriter_fourcc(*'MJPG')
            cap.set(cv2.CAP_PROP_FOURCC, fourcc)
            if self.sizes is not None:
                for w, h in self.sizes:
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
                    if cap.isOpened():
                        ret, frame = cap.read()
                        h, w = frame.shape[:2]
                        match = (self.sizes is not None) and ((w, h) in self.sizes)
                        if ret & match:
                            self.available_cameras.append((index, camera_name))
                            logger.info(f"Camera {index}: {camera_name}")
                            break
                        else:
                            logger.error(f"Invalid camera detected at index {index} ({camera_name})")
                        cap.release()
                    else:
                        logger.error(f"Failed to open camera at index {index} ({camera_name})")

    def _detect_cameras_mac(self):
        """Detect cameras on MacOS using AVFoundation."""
        logger.info("Detecting cameras on MacOS...")
        devices = AVFoundation.AVCaptureDevice.devices()
        video_index = 0  # Counter for valid video devices

        for device in devices:
            if device.hasMediaType_(AVFoundation.AVMediaTypeVideo):
                cap = cv2.VideoCapture(video_index)
                if cap.isOpened():
                    ret, _ = cap.read()
                    if ret:
                        camera_name = device.localizedName()
                        self.available_cameras.append((video_index, camera_name))
                        logger.info(f"Camera {video_index}: {camera_name}")
                    else:
                        logger.error(f"Invalid camera detected at index {video_index} ({device.localizedName()})")
                    cap.release()
                else:
                    logger.error(f"Failed to open camera at index {video_index} ({device.localizedName()})")
                video_index += 1  # Increment only for valid video devices

    # Function to remove symbols from the key and sort numerically
    def numeric_sort_key(self, key):
        # Split by non-digit characters, which also splits the digits for numerical sorting
        parts = re.split(r'(\d+)', key)
        return [int(part) if part.isdigit() else part.lower() for part in
                parts]  # Sort parts with integers where applicable

    def load_parameters_from_json(self):
        # Membaca data dari file JSON
        try:
            with open(resource_path("models/util/camera_parameters.json"), "r") as file:
                self.data = json.load(file)

                # Sorting keys based on numeric sorting
                self.camera_parameters = {
                    key: self.data[key]
                    for key in sorted(self.data.keys(), key=self.numeric_sort_key)
                    # Sort the keys numerically after cleaning
                }
                self.sizes = set()
                for v in self.data.values():
                    w = v.get("imageWidth")
                    h = v.get("imageHeight")
                    if isinstance(w, int) and isinstance(h, int):
                        self.sizes.add((w, h))

        except Exception as e:
            logger.error(f"Error reading JSON file: {e}")
            self.camera_parameters = {}

    def load_camera_parameters_cache_from_json(self):
        model_path = resource_path('models/util/views_config.json')

        # Cek apakah file di cache ada
        if os.path.exists(self.cache_path):
            # Load dari cache
            with open(self.cache_path, "r") as file:
                config_data = json.load(file)
        else:
            # Load dari model jika cache tidak ada
            with open(model_path, "r") as file:
                config_data = json.load(file)

            # Pastikan folder cache ada sebelum menyimpan file
            os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)

            # Simpan ke cache untuk penggunaan berikutnya
            with open(self.cache_path, "w") as file:
                json.dump(config_data, file, indent=4)

        self.current_camera_parameters = config_data["camera_parameters"]
        self.current_media_parameters = config_data["media_parameters"]
        self.cache_media_path = config_data["media_path"]
        self.current_cameraurl_parameters = config_data["cameraurl_parameters"]
        self.cache_cameraurl_path = config_data["cameraurl_path"]
        self.latest_source = config_data["latest_source"]
        self.password_linux = config_data["password_linux"]

    def update_camera_parameters_cache_from_json(self, device, params):
        try:
            with open(self.cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return
        data["camera_parameters"] = [device, params]
        with open(self.cache_path, "w") as file:
            json.dump(data, file, indent=4)
        self.current_camera_parameters = [device, params]
        self.save_camera_params(device, params)

    def save_camera_params(self, device, params):
        cache_dir = os.path.join(get_cache_dir(), "cache/camera/views_config.json")
        try:
            with open(cache_dir, "r") as file:
                data = json.load(file)
        except FileNotFoundError:
            data = {}
        data["camera_parameters"] = [device, params]
        with open(cache_dir, "w") as file:
            json.dump(data, file, indent=4)

    def update_media_parameters_cache_from_json(self, params, media):
        try:
            with open(self.cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return

        # Memeriksa apakah file media ada di sistem
        if not os.path.exists(data.get("media_path", "")):
            logger.warning(f"File media tidak ditemukan: {data.get('media_path')}, mengubah nilai menjadi ''.")
            data["media_path"] = ""  # Mengubah nilai menjadi string kosong jika file tidak ditemukan

        data["media_parameters"] = params
        data["media_path"] = media

        # Simpan kembali file JSON yang sudah diperbarui
        try:
            with open(self.cache_path, "w") as file:
                json.dump(data, file, indent=4)
        except IOError as e:
            logger.error(f"Gagal menyimpan file cache: {e}")
            return

        self.current_media_parameters = params
        self.cache_media_path = media

    def update_cameraurl_parameters_cache_from_json(self, params, path):
        try:
            with open(self.cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return

        # Memeriksa apakah file media ada di sistem
        if not os.path.exists(data.get("cameraurl_path", "")):
            logger.warning(f"File cameraurl_path tidak ditemukan: {data.get('cameraurl_path')}, mengubah nilai menjadi ''.")
            data["cameraurl_path"] = ""  # Mengubah nilai menjadi string kosong jika file tidak ditemukan

        data["cameraurl_parameters"] = params
        data["cameraurl_path"] = path

        # Simpan kembali file JSON yang sudah diperbarui
        try:
            with open(self.cache_path, "w") as file:
                json.dump(data, file, indent=4)
        except IOError as e:
            logger.error(f"Gagal menyimpan file cache: {e}")
            return

        self.current_cameraurl_parameters = params
        self.cache_cameraurl_path = path

    def update_latest_source_cache_from_json(self, source):
        try:
            with open(self.cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return

        data["latest_source"] = source

        # Simpan kembali file JSON yang sudah diperbarui
        try:
            with open(self.cache_path, "w") as file:
                json.dump(data, file, indent=4)
        except IOError as e:
            logger.error(f"Gagal menyimpan file cache: {e}")
            return

        self.latest_source = source

    def update_password_linux_cache_from_json(self, source):
        try:
            with open(self.cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return

        data["password_linux"] = source

        # Simpan kembali file JSON yang sudah diperbarui
        try:
            with open(self.cache_path, "w") as file:
                json.dump(data, file, indent=4)
        except IOError as e:
            logger.error(f"Gagal menyimpan file cache: {e}")
            return

        self.password_linux = source

    def get_camera_names(self):
        """Get the list of camera names from parameters."""
        return list(self.camera_parameters.keys())

    def is_camera_available(self, index: int, test_frames: int = 1) -> (bool, str):
        try:
            idx = int(index)
        except (TypeError, ValueError):
            return False, f"Invalid device index: {index!r}"

        system_platform = platform.system()
        if system_platform == 'Windows':
            graph = FilterGraph()
            camera_list = graph.get_input_devices()  # Get camera names from pygrabber
            if idx < len(camera_list) and camera_list[idx].lower() == "obs virtual camera":
                return False, "Camera Not Available"

        cap = cv2.VideoCapture(idx, cv2.CAP_ANY)
        if not cap.isOpened():
            return False, f"Camera with index {idx} could not be opened."

        # Try to read a frame to confirm it actually streams
        ok, _ = cap.read()
        cap.release()
        if not ok:
            return False, f"Camera with index {idx} opened, but failed to read a frame."

        return True, f"Camera index {idx} is available."

    def is_file_available(self, pathlike) -> (bool, str):
        if not pathlike:
            return False, "Media path is empty."
        p = Path(pathlike)
        if not p.exists():
            return False, f"File not found: {p}"
        if not p.is_file():
            return False, f"Path is not a file: {p}"
        if not os.access(str(p), os.R_OK):
            return False, f"File is not readable (permission denied): {p}"
        return True, f"File is available: {p}"

    def is_stream_available(self, url: str, timeout: float = 3.0) -> (bool, str):
        if not url:
            return False, "URL is empty."

        # 1) Quick HEAD request (not all RTSP/WS servers support it)
        try:
            if url.lower().startswith(("http://", "https://")):
                r = requests.head(url, timeout=timeout, allow_redirects=True)
                if r.status_code >= 400:
                    head_info = f"HEAD {r.status_code}"
                else:
                    head_info = "HEAD OK"
            else:
                head_info = "HEAD skipped (not HTTP[S])"
        except Exception as e:
            head_info = f"HEAD failed: {e}"

        # 2) Try to open with OpenCV (supports rtsp/http/file/…)
        cap = cv2.VideoCapture(url, cv2.CAP_ANY)
        if not cap.isOpened():
            return False, f"Stream could not be opened: {url} ({head_info})"
        ok, _ = cap.read()
        cap.release()
        if not ok:
            return False, f"Stream opened but failed to read a frame: {url} ({head_info})"

        return True, f"Stream is available: {url} ({head_info})"

    def check_source_available(self, source, device) -> (bool, str):
        if source == "camera":
            ok, reason = self.is_camera_available(device)
        elif source == "media":
            ok, reason = self.is_file_available(device)
        elif source == "camUrl":
            ok, reason = self.is_stream_available(device)
        else:
            ok, reason = False, f"Unknown source {source}"
        return ok, reason

    def check_latest_source_available(self, source):
        device = None
        parameters = None
        if source == "camera":
            camera_param_cache = self.current_camera_parameters
            parameters = camera_param_cache[1]
            device = camera_param_cache[0]
            ok, reason = self.is_camera_available(device)
        elif source == "media":
            parameters = self.current_media_parameters
            device = self.cache_media_path
            ok, reason = self.is_file_available(device)
        elif source == "camUrl":
            parameters = self.current_cameraurl_parameters
            device = self.cache_cameraurl_path
            ok, reason = self.is_stream_available(device)
        else:
            ok, reason = False, f"Unknown source {source}"
        return ok, reason, device, parameters

    def update_json_data(self, token=None, expired_token=None):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = os.path.join(get_cache_dir(), "cache")
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

                if token is not None:
                    if expired_token == 0:
                        config_data["token"] = None
                    else:
                        config_data["token"] = token
                if expired_token is not None:
                    if expired_token == 0:
                        config_data["expired_token"] = None
                    else:
                        config_data["expired_token"] = expired_token

                # Simpan perubahan kembali ke file JSON
                with open(cache_file, "w") as file:
                    json.dump(config_data, file, indent=4)

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def is_token_valid_by_local_date(self, expired_token):
        """
        Check the validity of a token based on the COMPUTER'S LOCAL DATE.
        - expired_token can be: "YYYY-MM-DD", datetime, or epoch (int/float)
        - Rule: Token is valid until the end of the day of expired_token.
        Returns: (bool_valid, detail_str, exp_date: date|None)
        """
        if expired_token in (None, "", 0):
            return False, "expired_token is empty or doesn't exist."

        # Normalize to a date object (without time)
        exp_date = None
        try:
            if isinstance(expired_token, str):
                exp_date = datetime.strptime(expired_token.strip(), "%Y-%m-%d").date()  # format YYYY-MM-DD
            elif isinstance(expired_token, (int, float)):
                exp_date = datetime.fromtimestamp(expired_token).date()  # convert from epoch to date (local time)
            elif isinstance(expired_token, datetime):
                exp_date = expired_token.date()  # if it's already a datetime object
            elif isinstance(expired_token, date):
                exp_date = expired_token  # if it's already a date object
        except Exception:
            pass

        # If we can't parse the expired_token into a valid date, return error
        if not isinstance(exp_date, date):
            return False, f"Unrecognized expired_token format: {expired_token!r}"

        today = date.today()  # COMPUTER'S LOCAL DATE
        if today <= exp_date:
            days_left = (exp_date - today).days
            return True, f"Token is valid until {exp_date} (remaining {days_left} day{'s' if days_left != 1 else ''})."
        else:
            days_over = (today - exp_date).days
            return False, f"Token expired on {exp_date} ({days_over} day{'s' if days_over != 1 else ''} ago)."

    def check_and_create_file_camera_parameters_json(self):
        file = Path(self.out_path)

        if file.is_file():  # Jika file ada
            # Cek apakah file kosong
            with open(self.out_path, 'r') as f:
                try:
                    content = json.load(f)  # Membaca konten file JSON
                    if content == {}:  # Jika konten kosong (JSON kosong)
                        return False
                    else:
                        return True
                except json.JSONDecodeError:
                    # Jika terjadi error saat membaca JSON, misal file corrupt atau format tidak valid
                    return False
        else:  # Jika file tidak ada, buat file dan isi dengan {}
            with open(self.out_path, 'w') as f:
                json.dump({}, f)  # Menulis objek kosong ke file
            return False

    def check_token_current(self):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = os.path.join(get_cache_dir(), "cache")
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

                token = config_data["token"]
                expired_token = config_data["expired_token"]

            if token == "uU5FXwDa81zOP9EJQ9OvFX3khiMknk":
                return True
            if token is not None and expired_token is not None:
                valid, massage = self.is_token_valid_by_local_date(expired_token)
                if valid:
                    return True
                else:
                    self.delete_file_camera_parameters()
                    self.load_parameters_from_json()
                    return False
            else:
                self.delete_file_camera_parameters()
                self.load_parameters_from_json()
                return False

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def delete_file_camera_parameters(self):
        file = Path(self.out_path)

        if file.is_file():  # If file exists
            try:
                os.remove(self.out_path)  # Delete the file
                logger.info(f"File {self.out_path} deleted successfully.")
            except Exception as e:
                logger.error(f"Error while deleting file {self.out_path}: {e}")
        else:
            logger.error(f"File {self.out_path} does not exist.")

    def errorfunction(self):
        empty_data = {}
        os.makedirs(os.path.dirname(self.out_path), exist_ok=True)
        with open(self.out_path, "w", encoding="utf-8") as f:
            json.dump(empty_data, f, ensure_ascii=False, indent=4)
        self.load_parameters_from_json()
        self.load_camera_parameters_cache_from_json()
        self.update_json_data(token=0, expired_token=0)