import copy
import csv
import gc
import math
import os
import shutil
import sys
import time
import json
import numpy as np
from PySide6.QtCore import QThread, Signal, QSize, QMutex, QTimer
import cv2
import pyvirtualcam
from PySide6.QtGui import QPixmap, QImage, QColor, QPainter
from PySide6.QtSvg import QSvgRenderer
from pyvirtualcam import PixelFormat
from src.models.face_tracker_model import FaceTrackerModel
import mediapipe as mp
from src.models.cache_model import get_cache_dir, config_save_record
from src.models.config import resource_path
from src.models.icons.icon_models import get_icon
from src.models.util.moildev import Moildev
from src.models.resolution_model import ResolutionModel
from src.models.cache_model import CacheModel
from src.models.util.moilutils import MoilUtils
import logging
import traceback

logger = logging.getLogger(__name__)


class VirtualCameraThreadModel(QThread):
    frame_processed = Signal(QPixmap)  # Signal to update the main window with frames
    error_signal = Signal(str)  # Signal to handle errors
    frame_original = Signal(object)
    view_state_changed = Signal(int, bool)
    fps_updated = Signal(int)
    placement_changed = Signal(str)
    position_updated = Signal(int, int)
    index_moving = Signal(str)
    index_stopped = Signal(str)
    record_time_updated = Signal(str)

    def __init__(self, source, camera_parameter, device, parent=None):
        super().__init__(parent)
        self.last_index_movement = None
        self.folder_recorded = None
        self.panorama_image_adjust = None
        self.anypoint_image = None
        self.panorama_image = None
        self.device = device
        self.choose_path_frame = source
        self.cache_file = os.path.join(self.get_cache_dir_for_frame(), "views_config.json")
        self.cache_model = CacheModel()
        self.cache_model.load_config(self.cache_file)
        self.placement_camera = self.cache_model.placement_camera
        self.rotation_angle_original_frame = self.cache_model.rotation_angle_original_frame
        self.outfile = None
        self.fps = 30
        self.record_status = None
        self.writer_original = None
        self.writer_preview = None
        self.current_frame_position = None
        self.pause_original_frame = None
        self.file_extension = None
        self.camera_parameter = camera_parameter  # change with real value all parameters to self.moildev
        self.cached_images = {}
        self.last_frame = None
        self.update_alpha_beta_zoom_rotation = None
        self.current_frame = None
        self.grid_info = None
        self.running = True
        self.view_mode = self.cache_model.mode_view
        # Initialize view parameters
        self.map_x, self.map_y = None, None
        self.canvas_width, self.canvas_height = ResolutionModel(self.cache_file).get_resolution()
        self.view_parameters_dirty = True
        self.resolution_ratio = 0.5
        self.moildev = Moildev.Moildev((resource_path('models/util/camera_parameters.json')), self.camera_parameter)
        self.moildev_tmp = Moildev.Moildev((resource_path('models/util/camera_parameters.json')), self.camera_parameter,
                                           resolution_ratio=1)
        imageWidth, imageHeight = self.moildev.image_width, self.moildev.image_height
        self.generate8K = {
            0: False,
            1: False,
            2: False,
            3: False,
            4: False,
            5: False,
            6: False,
            7: False,
            8: False,
            9: False
        }
        self.label_pause_resolution = {
            0: "",
            1: "",
            2: "",
            3: "",
            4: "",
            5: "",
            6: "",
            7: "",
            8: "",
            9: ""
        }

        if (imageWidth, imageHeight) < (4000, 3000):
            self.eightKResolution = False
            self.imageWidth, self.imageHeight = imageWidth, imageHeight
        elif (imageWidth, imageHeight) >= (4000, 3000):
            self.eightKResolution = True
            self.moildev = Moildev.Moildev((resource_path('models/util/camera_parameters.json')), self.camera_parameter,
                                           resolution_ratio=self.resolution_ratio)
            self.imageWidth, self.imageHeight = self.moildev.image_width, self.moildev.image_height
        self.x_limit = self.moildev.image_width
        self.y_limit = self.moildev.image_height
        self.maps = None
        self.maps_pano = None
        # Set the output frame dimensions
        self.pano_width, self.pano_height = ResolutionModel(self.cache_file).get_resolution_maps()
        self.new_width, self.new_height = ResolutionModel(self.cache_file).get_resolution_maps()
        self.validate_resolution_maps()

        self.frame_width = self.canvas_width  # Width for the panorama
        self.frame_height = self.canvas_height // 2  # Height for the panorama (top half)

        self.set_panorama_show = self.cache_model.show_panorama_discussion_mode

        self.limit_anypoint_show = self.cache_model.limit_view
        self.device_list_visible = self.cache_model.side_bar_show
        # View configurations
        self.views_config = None

        self.current_offset = 0
        self.direction = 1  # 1 untuk ke kanan, -1 untuk ke kiri

        # Initialize MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(min_detection_confidence=0.85, min_tracking_confidence=0.85)
        # Define lip landmarks (upper and lower lip center)
        self.UPPER_LIP = 13
        self.LOWER_LIP = 14

        self.last_detection_time = {}

        self.set_identify_show = False  # Flag to control text visibility

        self.face_tracker = FaceTrackerModel(moildev=self.moildev, worker=self)
        self.face_tracker.index_moving.connect(lambda idx: self.update_movement_index(idx))
        self.face_tracker.index_stopped.connect(lambda idx: self.stop_movement_index(idx))
        self.status_face_tracker = False  # Default to AI Tracking OFF

        self.slider_vertical = self.cache_model.vertical_slider
        self.slider_horizontal = self.cache_model.horizontal_slider
        self.default_view_presentation = self.cache_model.index_default_view_presentation_mode
        self.virtual_status = True

        self.cap = None
        self.seek_request = None
        self.mutex = QMutex()

        self.frame_count = 0
        self.start_time = time.time()

        self.anypoint_on_top = None
        self.record_start_time = None
        self.record_time = None

    def cleanup(self):
        try:
            # Clean up OpenCV resources
            if hasattr(self, 'cap') and self.cap is not None:
                self.cap.release()  # Release any OpenCV video capture objects
                logger.info("OpenCV video capture released.")

            if hasattr(self, 'frame') and self.frame is not None:
                del self.frame  # Delete frames if they are stored in memory
                logger.info("Frame memory cleared.")

            # Clean up pyvirtualcam resources
            if hasattr(self, 'camera') and self.camera is not None:
                self.camera.close()  # Close virtual camera to release resources
                logger.info("Virtual camera closed.")

            # Clean up the MediaPipe face mesh model
            if hasattr(self, 'face_mesh') and self.face_mesh is not None:
                self.face_mesh.close()  # Close the face mesh model
                logger.info("MediaPipe face mesh model resources released.")

            # Clean up other resources such as cached images
            if hasattr(self, 'cached_images') and self.cached_images is not None:
                self.cached_images.clear()  # Clear the cached images dictionary
                logger.info("Cached images cleared.")

            # Cleanup other model-specific resources (like Moildev)
            if hasattr(self, 'moildev') and self.moildev is not None:
                del self.moildev  # Assuming Moildev has a cleanup method
                logger.info("Moildev resources cleaned up.")

            # Clean up QTimer or any other active threads or timers
            if hasattr(self, 'timer') and self.timer is not None:
                self.timer.stop()  # Stop the timer
                del self.timer
                logger.info("Timer stopped and deleted.")

            if hasattr(self, 'frame_processed') and self.frame_processed:
                self.frame_processed.disconnect()
            # if hasattr(self, 'error_signal') and self.error_signal:
            #     self.error_signal.disconnect()
            # if hasattr(self, 'view_state_changed') and self.view_state_changed:
            #     self.view_state_changed.disconnect()
            # logger.info("Signals disconnected.")

            # Reset flags and variables to ensure no stale data
            self.running = False
            self.virtual_status = False

            # Force garbage collection to clear any remaining objects
            gc.collect()  # Manually trigger garbage collection
            logger.info("Garbage collection completed.")

        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

    def run(self):

        IMAGE_EXTS = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
        VIDEO_EXTS = ['.mp4', '.avi', '.mov', '.mkv', '.webm']

        def _open_capture():
            """
            Buka VideoCapture sesuai mode.
            Return (cap, video_path). Kalau gagal -> (None, video_path)
            """
            cap_local = None
            video_path = None

            if self.choose_path_frame == "camera":
                if sys.platform.startswith('linux'):
                    video_path = self.device  # contoh: "/dev/video0"
                    cap_local = cv2.VideoCapture(video_path, cv2.CAP_V4L2)
                else:
                    video_path = int(self.device)  # contoh: 0
                    cap_local = cv2.VideoCapture(video_path, cv2.CAP_DSHOW)

            elif self.choose_path_frame == "camUrl":
                video_path = self.device  # rtsp/http url
                cap_local = cv2.VideoCapture(video_path)

            elif self.choose_path_frame == "media":
                # media video (bukan image)
                video_path = self.device
                cap_local = cv2.VideoCapture(video_path)

            if cap_local is None or not cap_local.isOpened():
                return None, video_path

            # set properties untuk video/cam
            cap_local.set(cv2.CAP_PROP_FRAME_WIDTH, self.imageWidth)
            cap_local.set(cv2.CAP_PROP_FRAME_HEIGHT, self.imageHeight)
            fourcc = cv2.VideoWriter_fourcc(*'MJPG')
            cap_local.set(cv2.CAP_PROP_FOURCC, fourcc)
            if sys.platform.startswith('linux'):
                cap_local.set(cv2.CAP_PROP_FPS, 30)

            return cap_local, video_path

        try:
            cap = None
            frame_static = None
            frame = None
            self.file_extension = ""

            # ======================
            # LOAD SOURCE
            # ======================
            if self.choose_path_frame == "media":
                self.file_extension = os.path.splitext(self.device)[1].lower()

                # ---- media image ----
                if self.file_extension in IMAGE_EXTS:
                    image_path = self.device
                    frame_static = cv2.imread(image_path)
                    if frame_static is None:
                        logger.error(f"Error: Unable to read image file '{image_path}'.")
                        self.error_signal.emit(f"Error: Unable to read image file '{image_path}'.")
                        return

                    if self.eightKResolution:
                        frame_static = cv2.resize(frame_static, (self.imageWidth, self.imageHeight))

                # ---- media video ----
                elif self.file_extension in VIDEO_EXTS:
                    cap, video_path = _open_capture()
                    if cap is None:
                        logger.error(f"Error: Unable to open video device '{video_path}'.")
                        self.error_signal.emit(f"Error: Unable to open video device '{video_path}'.")
                        return

                else:
                    logger.error(f"Error: Unsupported file type for '{self.device}'.")
                    self.error_signal.emit(f"Error: Unsupported file type for '{self.device}'.")
                    return

            # ---- camera / camUrl ----
            elif self.choose_path_frame in ["camera", "camUrl"]:
                cap, video_path = _open_capture()
                if cap is None:
                    self.error_signal.emit(f"Error: Unable to open video device '{video_path}'.")
                    return

            else:
                self.error_signal.emit("Error: choose_path_frame invalid.")
                return

            # ======================
            # FPS SETUP
            # ======================
            if cap is not None:
                self.fps = cap.get(cv2.CAP_PROP_FPS)
                if self.fps <= 0 or self.fps >= 60:
                    self.fps = 30.0
            else:
                # media image
                if not hasattr(self, "fps") or self.fps is None:
                    self.fps = 30.0

            # ======================
            # DISCONNECT DETECTOR
            # ======================
            fail_count = 0
            blank_count = 0
            frame_idx = 0

            MAX_FAIL = 3  # read gagal berturut2 -> stop
            MAX_BLANK = 2  # blank frame berturut2 -> stop
            CHECK_BLANK_EVERY = 3
            BLANK_MEAN_THR = 5.0  # gelap sekali
            BLANK_STD_THR = 5.0  # variansi kecil = benar2 blank

            with pyvirtualcam.Camera(
                    width=self.canvas_width,
                    height=self.canvas_height,
                    fps=self.fps,
                    fmt=PixelFormat.BGR
            ) as cam:

                while self.running:

                    if self.view_parameters_dirty:
                        self.refresh_view_parameters()

                    # ======================
                    # READ FRAME
                    # ======================
                    if self.virtual_status:  # Play / Start

                        if cap is not None:
                            ret, new_frame = cap.read()

                            # ---- A) deteksi read gagal / frame invalid ----
                            frame_invalid = (
                                    (not ret) or
                                    (new_frame is None) or
                                    (hasattr(new_frame, "size") and new_frame.size == 0)
                            )

                            if frame_invalid:
                                # media video -> looping
                                if self.choose_path_frame == "media" and self.file_extension in VIDEO_EXTS:
                                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                                    continue

                                # camera/camUrl -> dianggap disconnect
                                fail_count += 1
                                if fail_count >= MAX_FAIL:
                                    msg = "Camera unplugged / stream lost (read failed). Thread stopping."
                                    logger.error(msg)
                                    self.error_signal.emit(msg)
                                    try:
                                        cap.release()
                                    except Exception:
                                        pass
                                    self.running = False
                                    break
                                continue

                            # sukses baca -> reset fail counter
                            fail_count = 0
                            frame = new_frame

                            # ---- B) deteksi blank/black frame untuk camera/camUrl ----
                            if self.choose_path_frame in ["camera", "camUrl"]:
                                frame_idx += 1

                                if frame_idx % CHECK_BLANK_EVERY == 0:
                                    # kecilkan dulu biar ringan
                                    small = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
                                    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

                                    # OpenCV mean/std di C++ (lebih cepat dari numpy)
                                    mean_val, std_val = cv2.meanStdDev(gray)
                                    mean_val = float(mean_val[0][0])
                                    std_val = float(std_val[0][0])

                                    is_blank = (mean_val < BLANK_MEAN_THR) and (std_val < BLANK_STD_THR)

                                    if is_blank:
                                        blank_count += 1
                                        if blank_count >= MAX_BLANK:
                                            msg = "Camera unplugged (blank frames). Thread stopping."
                                            logger.error(msg)
                                            self.error_signal.emit(msg)
                                            try:
                                                self.stop()
                                            except Exception:
                                                pass
                                            self.cleanup()
                                            self.running = False
                                            break
                                        continue
                                    else:
                                        blank_count = 0

                            # ---- C) Linux: /dev/videoX hilang ----
                            if sys.platform.startswith("linux") and self.choose_path_frame == "camera":
                                if isinstance(self.device, str) and self.device.startswith("/dev/"):
                                    if not os.path.exists(self.device):
                                        msg = f"Device {self.device} removed. Thread stopping."
                                        logger.error(msg)
                                        self.error_signal.emit(msg)
                                        try:
                                            cap.release()
                                        except Exception:
                                            pass
                                        self.running = False
                                        break

                            # ---- update posisi jika media video ----
                            if self.choose_path_frame == "media" and self.file_extension in VIDEO_EXTS:
                                self.mutex.lock()
                                if self.seek_request is not None:
                                    cap.set(cv2.CAP_PROP_POS_FRAMES, self.seek_request)
                                    self.seek_request = None
                                self.mutex.unlock()

                                current_frame = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
                                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                                self.current_frame_position = current_frame
                                self.position_updated.emit(current_frame, total_frames)

                        else:
                            # media image mode
                            frame = frame_static

                    else:  # Pause
                        if cap is not None and self.choose_path_frame == "media" and self.file_extension in VIDEO_EXTS:
                            cap.set(cv2.CAP_PROP_POS_FRAMES, self.current_frame_position)

                        # kalau belum ada frame sama sekali
                        if frame is None and self.pause_original_frame is None:
                            continue

                    # ======================
                    # SELECT CURRENT FRAME
                    # ======================
                    if (not self.virtual_status) and self.pause_original_frame is not None:
                        self.current_frame = self.pause_original_frame
                    else:
                        if frame is None:
                            continue
                        if self.rotation_angle_original_frame != 0:
                            self.current_frame = MoilUtils.rotate_image(
                                frame.copy(),
                                self.rotation_angle_original_frame
                            )
                        else:
                            self.current_frame = frame.copy()

                    self.frame_original.emit(self.current_frame)

                    # ======================
                    # PROCESS
                    # ======================
                    processed_frame = self.process_frame(frame)
                    self.put_icon_by_view(processed_frame)
                    self.last_frame = processed_frame

                    # ======================
                    # FPS COUNTER (UI)
                    # ======================
                    self.frame_count += 1
                    elapsed_time = time.time() - self.start_time
                    if elapsed_time >= 1.0:
                        fps_val = self.frame_count / elapsed_time
                        self.fps = fps_val
                        self.fps_updated.emit(fps_val)
                        self.start_time = time.time()
                        self.frame_count = 0

                    # ======================
                    # RECORDING
                    # ======================
                    if self.record_status == "record":
                        if self.writer_original is not None and frame is not None:
                            self.writer_original.write(frame)
                        if self.writer_preview is not None:
                            self.writer_preview.write(processed_frame)

                        if hasattr(self, "record_start_time"):
                            elapsed = time.time() - self.record_start_time
                            mm = int(elapsed // 60)
                            ss = int(elapsed % 60)
                            time_str = f"{mm:02d}:{ss:02d}"
                            self.record_time_updated.emit(time_str)
                            self.record_time = time_str

                    elif self.record_status == "stop":
                        if self.writer_original is not None:
                            self.writer_original.release()
                            self.writer_original = None
                        if self.writer_preview is not None:
                            self.writer_preview.release()
                            self.writer_preview = None

                        self.record_status = None
                        self.record_start_time = None

                    # ======================
                    # SEND TO VIRTUAL CAM
                    # ======================
                    send_frame_virtual = cv2.resize(processed_frame, (1280, 720))
                    cam.send(send_frame_virtual)
                    cam.sleep_until_next_frame()

                    # ======================
                    # EMIT TO UI
                    # ======================
                    rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                    h, w, ch = rgb_frame.shape
                    bytes_per_line = ch * w
                    qimage = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
                    pixmap = QPixmap.fromImage(qimage)
                    self.frame_processed.emit(pixmap)

                self.emit_moil_icon()

        except Exception as e:
            traceback.print_exc()

            # kalau mau kirim ke signal UI juga:
            error_text = traceback.format_exc()
            self.error_signal.emit(error_text)
            self.emit_moil_icon()

        finally:
            self.cleanup()

    def check_pause_8K_first(self):
        for index, view in enumerate(self.views_config):
            pause = view["pause_view"]
            name_parameter_pause = view["name_parameter_pause"]
            if pause:
                if name_parameter_pause == self.camera_parameter:

                    saved_original_pause_view = self.get_saved_original_pause_view(index)
                    imageWidth, imageHeight = saved_original_pause_view.shape[:2]
                    if imageHeight >= 8000:
                        self.generate8K[index] = True
                        self.label_pause_resolution[index] = "8K"
                    elif imageHeight >= 4000:
                        self.generate8K[index] = False
                        self.label_pause_resolution[index] = "4K"
                    else:
                        self.generate8K[index] = False
                        self.label_pause_resolution[index] = "2K"
                else:
                    self.update_json_pause_resume_view(index, False)
                    self.generate8K[index] = False
                    self.label_pause_resolution[index] = ""

                self.generate_specific_map(index)
            else:
                self.label_pause_resolution[index] = ""
                self.generate8K[index] = False

    def validate_resolution_maps(self):
        max_width, max_height = self.moildev_tmp.image_width, self.moildev.image_height
        new_width, new_height = ResolutionModel(self.cache_file).get_resolution_maps()
        if new_width > max_width or new_height > max_height:
            ResolutionModel(self.cache_file).update_resolution_maps(1280, 960)
            self.pano_width, self.pano_height = ResolutionModel(self.cache_file).get_resolution_maps()
            self.new_width, self.new_height = ResolutionModel(self.cache_file).get_resolution_maps()

    def update_movement_index(self, index):
        self.default_view_presentation = index - 1
        self.last_index_movement = index
        self.index_moving.emit("presentation_mode")
        # print(f"Moving index: {index}")

    def stop_movement_index(self, index):
        if index == self.last_index_movement:
            self.index_stopped.emit("discussion_mode")
        # print(f"Stop index: {index}")

    def change_canvas_resolution(self, width, height):
        """Change canvas resolution dengan validasi"""
        try:
            # Validasi input
            if width <= 0 or height <= 0:
                logger.warning(f"Invalid resolution: {width}x{height}")
                return False

            self.canvas_width, self.canvas_height = width, height
            self.frame_width = width
            self.frame_height = height // 2  # Untuk panorama

            logger.info(f"Canvas resolution changed to: {width}x{height}")
            return True

        except Exception as e:
            logger.error(f"Error changing canvas resolution: {e}")
            return False

    def start_recording(self):
        if self.record_status == "record":
            return
        fps = self.fps / 1.28
        self.writer_original, self.writer_preview, self.outfile, self.folder_recorded = config_save_record(
            width_original=self.moildev.image_width,
            height_original=self.moildev.image_height,
            width_preview=self.canvas_width,
            height_preview=self.canvas_height,
            fps=fps
        )
        self.record_start_time = time.time()
        self.record_status = "record"
        logger.info("▶ Recorded Start")
        self._init_views_config_monitoring()
        self._config_timer = QTimer()
        self._config_timer.timeout.connect(self._monitor_views_config_every_second)
        self._config_timer.start(250)

    def _init_views_config_monitoring(self):
        """
        Set up everything needed to monitor views_config.json.
        Called when recording first starts.
        """
        cache_path = self._ensure_views_config_path()
        if not cache_path:
            logger.warning("[CONFIG MON] Cannot initialize monitoring because cache_path is None.")
            return
        self.cache_file = cache_path
        base_dir = self.folder_recorded or os.path.dirname(cache_path)
        self.views_config_log_path = os.path.join(base_dir, "views_config_changes.csv")
        self._last_views_config = None
        try:
            with open(self.views_config_log_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(
                    ["sec_from_start", "action", "path", "old", "new"]
                )
        except Exception as e:
            logger.error(f"Failde to make config log: {e}")

        # muat snapshot awal kalau file ada
        if os.path.exists(cache_path):
            try:
                with open(cache_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self._last_views_config = copy.deepcopy(data)
                    self._initial_views_config = copy.deepcopy(data)
            except Exception as e:
                logger.error(f"Failed to read {cache_path}: {e}")

    def _monitor_views_config_every_second(self):
        """
        Called frequently (e.g., every frame).
        Check the contents of views_config.json at most once per second (based on real-time),
        then send the number of seconds since the recording started.
        """
        if self.record_status != "record":
            return
        if not getattr(self, "cache_file", None):
            return
        if not self.record_start_time:
            return
        sec_from_start = self.record_time
        self._check_views_config_change(sec_from_start)

    def _check_views_config_change(self, sec_from_start=0):
        """
        Cek apakah isi views_config.json berubah dibanding snapshot terakhir.
        Kalau berubah, log ke CSV dengan informasi detik ke-berapa (sec_from_start).
        """
        cache_file = getattr(self, "cache_file", None)
        if not cache_file:
            logger.debug("[CONFIG MON] cache_file None, skip.")
            return
        if not os.path.exists(cache_file):
            logger.debug(f"[CONFIG MON] views_config.json not found: {cache_file}")
            return
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                current_data = json.load(f)
        except Exception as e:
            logger.error(f"Failed to read {cache_file} for monitoring: {e}")
            return
        if self._last_views_config is None:
            self._last_views_config = copy.deepcopy(current_data)
            return
        changes = []
        self._diff_config("", self._last_views_config, current_data, changes)
        if not changes:
            self._last_views_config = current_data
            return
        try:
            with open(self.views_config_log_path, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                for path, action, old, new in changes:
                    writer.writerow([
                        sec_from_start,  # 👈 fokus utama
                        action,
                        path,
                        json.dumps(old, ensure_ascii=False),
                        json.dumps(new, ensure_ascii=False),
                    ])
        except Exception as e:
            logger.error(f"Gagal menulis log perubahan config: {e}")

        # update snapshot terakhir
        self._last_views_config = current_data

    def _diff_config(self, prefix, old, new, out_list):
        """
        Compare old vs. new (dict/list/value).
        The result will be inserted into out_list as:
        (path, action, old_value, new_value)
        action: "changed", "added", "removed"
        """
        # dict vs dict
        if isinstance(old, dict) and isinstance(new, dict):
            keys = set(old.keys()) | set(new.keys())
            for k in keys:
                path = f"{prefix}.{k}" if prefix else str(k)
                if k not in old:
                    out_list.append((path, "added", None, new[k]))
                elif k not in new:
                    out_list.append((path, "removed", old[k], None))
                else:
                    self._diff_config(path, old[k], new[k], out_list)
        elif isinstance(old, list) and isinstance(new, list):
            max_len = max(len(old), len(new))
            for i in range(max_len):
                path = f"{prefix}[{i}]"
                if i >= len(old):
                    out_list.append((path, "added", None, new[i]))
                elif i >= len(new):
                    out_list.append((path, "removed", old[i], None))
                else:
                    self._diff_config(path, old[i], new[i], out_list)
        else:
            if old != new:
                out_list.append((prefix, "changed", old, new))

    def _ensure_views_config_path(self):
        """
        Make sure self.cache_file contains a string path to views_config.json.
        If it doesn't exist, calculate it from get_cache_dir_for_frame().
        Return: path (str) or None if it fails.
        """
        # Kalau sudah ada dan bukan None → langsung pakai
        if getattr(self, "cache_file", None):
            return self.cache_file
        try:
            cache_dir = self.get_cache_dir_for_frame()
        except Exception as e:
            logger.error(f"[CONFIG MON] Gagal mendapatkan cache_dir_for_frame: {e}")
            return None
        if not cache_dir:
            logger.error("[CONFIG MON] cache_dir kosong, tidak bisa membuat path views_config.json")
            return None
        self.cache_file = os.path.join(cache_dir, "views_config.json")
        return self.cache_file

    def stop_recording(self):
        temp_record_status = self.record_status
        self.record_status = "stop"
        if temp_record_status in ("record", "pause"):
            logger.info(f"■ Recording completed \n recording saved to {self.outfile.get('preview')}")
            target_path = os.path.join(self.folder_recorded, "views_config.json")
            try:
                with open(target_path, "w", encoding="utf-8") as f:
                    json.dump(self._initial_views_config, f, indent=2, ensure_ascii=False)
            except Exception as e:
                logger.error(f"Failed to save initial JSON snapshot: {e}")

        if hasattr(self, "_config_timer"):
            self._config_timer.stop()
            del self._config_timer
        self.outfile = None

    def seek_to_frame(self, frame_number):
        self.mutex.lock()
        self.seek_request = frame_number
        self.mutex.unlock()

    def pause_recording(self):
        if self.record_status == "record":
            self.record_status = "pause"
            logger.info("⏸ Rekaman dijeda.")

    def svg_to_qpixmap(self, svg_path, size):
        """Load SVG and render it into QPixmap of given size (QSize or tuple)."""
        if isinstance(size, tuple):
            size = QSize(*size)

        svg_renderer = QSvgRenderer(svg_path)
        pixmap = QPixmap(size)
        pixmap.fill(QColor(0, 0, 0, 0))  # Transparent background

        painter = QPainter(pixmap)
        svg_renderer.render(painter)
        painter.end()
        return pixmap

    def qpixmap_to_numpy_with_alpha(self, pixmap):
        """Convert QPixmap to numpy array with alpha channel (RGBA)."""
        img = pixmap.toImage().convertToFormat(QImage.Format_RGBA8888)
        width = img.width()
        height = img.height()
        ptr = img.constBits()
        arr = np.array(ptr).reshape(height, width, 4)  # RGBA
        return arr

    def create_canvas_with_svg(self, svg_path, canvas_width=1280, canvas_height=720, svg_size=(200, 200)):
        # Create gray background canvas (BGRA for alpha blending)
        canvas = np.zeros((canvas_height, canvas_width, 4), dtype=np.uint8)
        canvas[..., :3] = (28, 28, 28)  # RGB for #1C1C1C
        canvas[..., 3] = 255  # Fully opaque alpha
        # Load and render SVG into QPixmap
        pixmap = self.svg_to_qpixmap(svg_path, svg_size)

        # Convert QPixmap to numpy RGBA image
        icon_rgba = self.qpixmap_to_numpy_with_alpha(pixmap)
        ih, iw = icon_rgba.shape[:2]

        # Calculate top-left corner to center icon on canvas
        x = (canvas_width - iw) // 2
        y = (canvas_height - ih) // 2

        # Alpha blending icon onto canvas
        alpha_icon = icon_rgba[:, :, 3] / 255.0
        alpha_canvas = canvas[y:y + ih, x:x + iw, 3] / 255.0

        for c in range(3):  # BGR channels
            canvas[y:y + ih, x:x + iw, c] = (
                    icon_rgba[:, :, c] * alpha_icon +
                    canvas[y:y + ih, x:x + iw, c] * (1 - alpha_icon)
            ).astype(np.uint8)

        # Update alpha channel of canvas in blended area to opaque (255)
        canvas[y:y + ih, x:x + iw, 3] = np.maximum(canvas[y:y + ih, x:x + iw, 3], (alpha_icon * 255).astype(np.uint8))

        # Convert BGRA to BGR for OpenCV display (drop alpha channel)
        canvas_bgr = cv2.cvtColor(canvas, cv2.COLOR_BGRA2BGR)
        return canvas_bgr

    def stop(self):
        self.running = False
        self.quit()
        self.wait()
        self.error_signal.emit("Stop Worker Virtual")
        self.emit_moil_icon()

    def emit_moil_icon(self):
        pixmap = get_icon("moil").pixmap(200, 200)
        self.frame_processed.emit(pixmap)

    def change_value_slider_vertical(self, value):
        value = value / 100.0
        self.slider_vertical = value
        self.cache_model.update_cache(cache_path=self.cache_file, mode_view=self.view_mode, vertical_slider=value)

    def change_value_horizontal_vertical(self, value):
        value = value / 100.0
        self.slider_horizontal = value
        self.cache_model.update_cache(cache_path=self.cache_file, mode_view=self.view_mode, horizontal_slider=value)

    def switch_status_face_tracker(self, status):
        self.status_face_tracker = status
        if self.status_face_tracker:
            self.face_tracker.start_processing()
        else:
            self.face_tracker.stop_processing()

    def switch_status_placement_camera(self, status):
        self.placement_camera = status
        self.placement_changed.emit(status)
        cache_dir = self.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")

        # Baca file JSON
        try:
            with open(cache_path, "r") as file:
                data = json.load(file)  # Load data JSON
        except FileNotFoundError:
            logger.error("File cache tidak ditemukan!")
            return
        except json.JSONDecodeError:
            logger.error("File cache memiliki format JSON yang tidak valid!")
            return

        # Ubah nilai placement_camera
        data["placement_camera"] = status

        # Simpan kembali file JSON yang sudah diperbarui
        with open(cache_path, "w") as file:
            json.dump(data, file, indent=4)

        self.placement_camera = status
        self.device_list_visible = self.cache_model.side_bar_show
        self.view_mode = self.cache_model.mode_view

    def get_status_face_tracker(self):
        """Update the view Panorama dynamically and mark parameters for refresh."""
        return self.status_face_tracker

    def refresh_view_parameters(self):
        """Refresh mapping and dimensions based on the current view mode."""
        if self.view_mode is None:
            self.map_x, self.map_y = None, None
        print(f"self.view_mode {self.view_mode}")
        logger.info(f"Refreshed to {self.view_mode} view parameters.")
        self.cache_model.update_cache(cache_path=self.cache_file, mode_view=self.view_mode)
        self.view_parameters_dirty = False  # Reset the flag

    def set_view_mode(self, view_mode):
        """Update the view mode dynamically and mark parameters for refresh."""
        self.view_mode = view_mode
        self.cache_model.update_cache(cache_path=self.cache_file, mode_view=view_mode)
        self.view_parameters_dirty = True  # Mark parameters for refresh
        logger.info(f"View mode set to: {self.view_mode}")

    def change_panorama_show(self, value):
        """Update the view Panorama dynamically and mark parameters for refresh."""
        self.set_panorama_show = value
        self.cache_model.update_cache(cache_path=self.cache_file, show_panorama_discussion_mode=value)
        self.view_parameters_dirty = True  # Mark parameters for refresh
        logger.info(f"Panorama Show set to: {self.set_panorama_show}")

    def change_identify_show(self, value):
        """Update the view Identify dynamically and mark parameters for refresh."""
        self.set_identify_show = value
        self.view_parameters_dirty = True  # Mark parameters for refresh
        logger.info(f"Identify Show set to: {self.set_identify_show}")

    def change_limit_anypoint_show(self, value):
        """Update the view Panorama dynamically and mark parameters for refresh."""
        self.limit_anypoint_show = value
        self.cache_model.update_cache(cache_path=self.cache_file, limit_view=value)
        self.view_parameters_dirty = True  # Mark parameters for refresh
        logger.info(f"Anypoint Show set to limit: {self.limit_anypoint_show}")

    def change_side_bar_visible(self, value):
        """Update the view Panorama dynamically and mark parameters for refresh."""
        self.device_list_visible = value
        self.cache_model.update_cache(cache_path=self.cache_file, side_bar_show=value)
        self.view_parameters_dirty = True

    def get_panorama_show_value(self):
        """Update the view Panorama dynamically and mark parameters for refresh."""
        return self.set_panorama_show

    def get_identify_show_value(self):
        """Update the view Panorama dynamically and mark parameters for refresh."""
        return self.set_identify_show

    def resize_maps(self, map_x, map_y, is_panorama=False):
        """Resize the remap maps to the desired output dimensions."""
        width, height = (self.pano_width, self.pano_height) if is_panorama else (self.new_width, self.new_height)
        map_x = cv2.resize(map_x, (width, height), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        map_y = cv2.resize(map_y, (width, height), interpolation=cv2.INTER_LINEAR)
        if self.placement_camera == "UP":
            if not is_panorama:
                map_x = cv2.rotate(map_x, cv2.ROTATE_180)
                map_y = cv2.rotate(map_y, cv2.ROTATE_180)
        else:
            if is_panorama:
                map_x = cv2.rotate(map_x, cv2.ROTATE_180)
                map_y = cv2.rotate(map_y, cv2.ROTATE_180)
        return map_x, map_y

    def generate_maps(self):
        """Generate and resize maps dynamically."""
        # Reload views_config from file to apply the latest values
        self.reload_views_config()
        # Check if self.maps and self.maps_pano have data, if not, initialize them
        if not hasattr(self, 'maps') or self.maps is None:
            self.maps = []
        if not hasattr(self, 'maps_pano') or self.maps_pano is None:
            self.maps_pano = []

        # Loop through the views_config and process each view
        for i, view in enumerate(self.views_config):
            ori_map_x, ori_map_y = view["method"](*view["args"])
            is_panorama = view["type"] == "panorama"
            logger.info(i)
            # Resize the map for the current view
            self.map_x, self.map_y = self.resize_maps(ori_map_x, ori_map_y, is_panorama)

            # Crop Value
            height_map, width_map = self.map_x.shape[:2]

            # Crop persentase (misal kamu sudah punya dari UI)
            crop_top_percent = view["crop_value"][0] / 100.0
            crop_btm_percent = view["crop_value"][1] / 100.0
            crop_right_percent = view["crop_value"][2] / 100.0
            crop_left_percent = view["crop_value"][3] / 100.0

            # Hitung pixel crop berdasarkan ukuran asli map
            crop_top = int(height_map * crop_top_percent)
            crop_btm = int(height_map * crop_btm_percent)
            crop_left = int(width_map * crop_left_percent)
            crop_right = int(width_map * crop_right_percent)

            # Apply rotation to the cropped maps
            rotation_angle = view["rotation_angle_result_anypoint"]  # for example, rotate by 90 degrees
            if rotation_angle != 0:
                self.map_x, self.map_y = self.rotate_map(self.map_x, self.map_y, rotation_angle)

                # After rotation, calculate the largest rotated rectangle
                rotated_width, rotated_height = self.largest_rotated_rect(
                    width_map, height_map, math.radians(rotation_angle)
                )

                # Crop the map around the largest axis-aligned rectangle
                self.map_x = self.crop_around_center(self.map_x, rotated_width, rotated_height)
                self.map_y = self.crop_around_center(self.map_y, rotated_width, rotated_height)

            # Crop map_x dan map_y
            map_x_cropped = self.map_x[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]
            map_y_cropped = self.map_y[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]

            # Simpan hasil crop ke self (jika ingin pakai ulang)
            self.map_x = map_x_cropped
            self.map_y = map_y_cropped

            # If it's a panorama, replace or append data in maps_pano at index i
            if is_panorama:
                if i < len(self.maps_pano):  # If the index exists, overwrite the data
                    self.maps_pano[i] = (self.map_x, self.map_y)
                else:  # If the index doesn't exist, append the new data
                    self.maps_pano.append((self.map_x, self.map_y))
            else:  # If it's not a panorama, replace or append data in maps at index i
                if i < len(self.maps):  # If the index exists, overwrite the data
                    self.maps[i - 1] = (self.map_x, self.map_y)
                else:  # If the index doesn't exist, append the new data
                    self.maps.append((self.map_x, self.map_y))

    def update_json_flip(self, index, vertical_flip=None, horizontal_flip=None, reset_flip=None):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        if index < 0:
            index = 0

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

            # Toggle vertical_flip (True becomes False, False becomes True)
            if vertical_flip is not None:
                current_vertical_flip = config_data[self.placement_camera]["views_config"][index].get("vertical_flip",
                                                                                                      False)
                config_data[self.placement_camera]["views_config"][index][
                    "vertical_flip"] = not current_vertical_flip  # Toggle the value

            # Toggle horizontal_flip (True becomes False, False becomes True)
            if horizontal_flip is not None:
                current_horizontal_flip = config_data[self.placement_camera]["views_config"][index].get(
                    "horizontal_flip", False)
                config_data[self.placement_camera]["views_config"][index][
                    "horizontal_flip"] = not current_horizontal_flip  # Toggle the value

            if reset_flip is not None:
                config_data[self.placement_camera]["views_config"][index]["vertical_flip"] = False
                config_data[self.placement_camera]["views_config"][index]["horizontal_flip"] = False

            # Simpan perubahan kembali ke file JSON
            with open(cache_file, "w") as file:
                json.dump(config_data, file, indent=4)

            self.reload_views_config()

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def update_json_rotation_angle_original_frame(self, value):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

            if value is not None:
                config_data[self.placement_camera]["rotation_angle_original_frame"] = value

            # Simpan perubahan kembali ke file JSON
            with open(cache_file, "w") as file:
                json.dump(config_data, file, indent=4)

            self.reload_views_config()

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def save_delete_image(self, image_number, status):
        """Menyimpan gambar dengan nama dinamis berdasarkan nomor yang diberikan."""
        cache_dir = self.get_cache_dir_for_frame()

        # Menentukan path file gambar berdasarkan nomor yang diberikan
        image_path = os.path.join(cache_dir, f"original_view_{image_number}.png")

        parameter = self.views_config[image_number]["args"]
        rotation_angle = self.views_config[image_number]["rotation_angle"]
        alpha, beta, zoom = parameter[0], parameter[1], parameter[2]
        # Jika status True, simpan gambar
        if status:
            # Pastikan current_frame adalah array NumPy (biasanya diambil dari video atau kamera)
            if isinstance(self.current_frame, np.ndarray):
                if image_number != -1 and self.eightKResolution:
                    self.generate8K[image_number] = True
                    if image_number <= 0:
                        adj_zoom = zoom
                    else:
                        adj_zoom = zoom * 2
                    self.update_json_and_generate_map(image_number, alpha, beta, adj_zoom, rotation_angle)
                    imageW, imageH = (self.moildev.image_width / self.resolution_ratio,
                                      self.moildev.image_height / self.resolution_ratio)
                    resized_image = cv2.resize(self.current_frame, (int(imageW), int(imageH)))
                    # Menyimpan gambar menggunakan OpenCV
                    cv2.imwrite(image_path, resized_image)
                else:
                    cv2.imwrite(image_path, self.current_frame)
                if image_number == -1:
                    frame = cv2.imread(image_path)
                    self.pause_original_frame = frame
                logger.info(f"Image saved as {image_path}")
            else:
                logger.error("Error: current_frame is not a valid NumPy array.")

        # Jika status False, hapus gambar
        else:
            if os.path.exists(image_path):
                os.remove(image_path)
                if image_number != -1:
                    self.cached_images.pop(image_number, None)
                else:
                    self.pause_original_frame = None
                logger.info(f"Image deleted: {image_path}")
            else:
                logger.info(f"{image_path} does not exist.")
                if image_number != -1:
                    self.cached_images.pop(image_number, None)
            if image_number != -1:
                if self.generate8K[image_number]:
                    if image_number <= 0:
                        adj_zoom = zoom
                    else:
                        adj_zoom = zoom / 2
                    self.update_json_and_generate_map(image_number, alpha, beta, adj_zoom, rotation_angle)
                self.generate8K[image_number] = False

    def update_json_pause_resume_view(self, index, status, name_parameter=None):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        if index < 0:
            index = 0

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

            # Toggle vertical_flip (True becomes False, False becomes True)
            if status is not None:
                config_data[self.placement_camera]["views_config"][index]["pause_view"] = status  # Toggle the value
                if status:
                    config_data[self.placement_camera]["views_config"][index][
                        "name_parameter_pause"] = self.camera_parameter
                else:
                    config_data[self.placement_camera]["views_config"][index][
                        "name_parameter_pause"] = None

            # Simpan perubahan kembali ke file JSON
            with open(cache_file, "w") as file:
                json.dump(config_data, file, indent=4)
            self.view_state_changed.emit(index, status)
            self.reload_views_config()
            self.save_delete_image(index, status)
            self.generate_specific_map(index)
            self.check_pause_8K_first()

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def update_json_lock_ai(self, index, status):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        if index < 0:
            index = 0

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

            # Toggle vertical_flip (True becomes False, False becomes True)
            if status is not None:
                config_data[self.placement_camera]["views_config"][index][
                    "lock_ai_tracking"] = status  # Toggle the value

            # Simpan perubahan kembali ke file JSON
            with open(cache_file, "w") as file:
                json.dump(config_data, file, indent=4)

            self.reload_views_config()

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def get_saved_original_pause_view(self, index):
        if self.cached_images is None:
            self.cached_images = {}
        if index in self.cached_images:
            return self.cached_images[index]

        if self.choose_path_frame == "media":
            self.file_extension = os.path.splitext(self.device)[1].lower()
            if self.file_extension in ['.jpg', '.jpeg', '.png', '.bmp', '.gif']:
                cache_dir = os.path.join(get_cache_dir(), "cache/media/image")
                image_path = os.path.join(cache_dir, f"original_view_{index}.png")
                frame = cv2.imread(image_path)
            elif self.file_extension in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                cache_dir = os.path.join(get_cache_dir(), "cache/media/video")
                image_path = os.path.join(cache_dir, f"original_view_{index}.png")
                frame = cv2.imread(image_path)

        if self.choose_path_frame == "camera":
            cache_dir = os.path.join(get_cache_dir(), "cache/camera")
            image_path = os.path.join(cache_dir, f"original_view_{index}.png")
            frame = cv2.imread(image_path)

        if frame is not None and frame.size > 0:
            self.cached_images[index] = frame
            return frame

        return self.current_frame

    def swap_cache_and_files_images(self, drag, drop):
        """Menukar data dalam cache dan menukar nama file fisik jika ada data dan file sebelumnya."""
        # Cek apakah drag dan new ada di cache
        if drag in self.cached_images:
            if drop in self.cached_images:
                # Jika new ada dalam cache, tukar data cache
                logger.info(f"Swapping data between drag index {drag} and new index {drop}.")
                temp_data = self.cached_images[drag]
                self.cached_images[drag] = self.cached_images[drop]
                self.cached_images[drop] = temp_data

                # Tukar nama file jika ada
                self.swap_files_image(drag, drop)
            else:
                # Jika new tidak ada dalam cache, muat file untuk new
                logger.info(f" if drag Index {drop} does not exist in cache, replacing old index {drag}.")
                self.cached_images[drop] = self.cached_images[drag]  # Menyimpan data old ke new
                del self.cached_images[drag]  # Menghapus data old
                self.swap_files_image(drag, drop)  # Tukar nama file
        else:
            if drop in self.cached_images:
                # Jika drag tidak ada, tapi new ada, ganti data drag dengan new dan tukar nama file
                logger.info(
                    f"else drag Index {drag} does not exist in cache, but index {drop} does. Replacing and swapping files.")
                self.cached_images[drag] = self.cached_images[drop]  # Menyimpan data new ke old
                del self.cached_images[drop]
                self.swap_files_image(drop, drag)  # Tukar nama file
            else:
                logger.error(f"Error: Neither {drag} nor {drop} exists in cache.")

    def swap_files_image(self, old, new):
        """Menukar nama file fisik untuk old dan new dengan aman (menggunakan file sementara)."""
        # Tentukan direktori cache
        if self.choose_path_frame == "media":
            self.file_extension = os.path.splitext(self.device)[1].lower()
            if self.file_extension in ['.jpg', '.jpeg', '.png', '.bmp', '.gif']:
                cache_dir = os.path.join(get_cache_dir(), "cache/media/image")
            elif self.file_extension in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                cache_dir = os.path.join(get_cache_dir(), "cache/media/video")
            else:
                logger.error("Unsupported file extension for media type.")
                return
        elif self.choose_path_frame == "camera":
            cache_dir = os.path.join(get_cache_dir(), "cache/camera")
        else:
            logger.error("Invalid choose_path_frame value.")
            return

        old_image_path = os.path.join(cache_dir, f"original_view_{old}.png")
        new_image_path = os.path.join(cache_dir, f"original_view_{new}.png")

        # Cek keberadaan file
        if os.path.exists(old_image_path) and os.path.exists(new_image_path):
            temp_path = os.path.join(cache_dir, f"temp_swap_{os.getpid()}.png")

            try:
                os.rename(old_image_path, temp_path)  # old -> temp
                os.rename(new_image_path, old_image_path)  # new -> old
                os.rename(temp_path, new_image_path)  # temp -> new

                logger.info(f"Swapped: {old_image_path} <-> {new_image_path}")
            except Exception as e:
                logger.error(f"Gagal menukar file: {e}")
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        elif os.path.exists(old_image_path) and not os.path.exists(new_image_path):
            # Jika file new belum ada, rename biasa
            try:
                os.rename(old_image_path, new_image_path)
                logger.info(f"File renamed: {old_image_path} -> {new_image_path}")
            except Exception as e:
                logger.error(f"Gagal rename file: {e}")

        else:
            logger.warning(f"File tidak ditemukan untuk swap: {old_image_path} / {new_image_path}")

    def update_json_and_generate_map(self, index, alpha, beta, zoom, rotation_angle=0, top=None, btm=None, right=None,
                                     left=None, rotation_anypoint=None, x_input=None, y_input=None, method=None):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)
            # Pastikan indeks yang diberikan valid
            if 0 <= index < len(config_data[self.placement_camera]["views_config"]):
                # Ubah nilai `alpha` (args[0]) dan `beta` (args[1]) di indeks tertentu
                if x_input is not None and y_input is not None:
                    config_data[self.placement_camera]["views_config"][index]["pointer"][0] = x_input
                    config_data[self.placement_camera]["views_config"][index]["pointer"][1] = y_input
                config_data[self.placement_camera]["views_config"][index]["args"][0] = alpha
                config_data[self.placement_camera]["views_config"][index]["args"][1] = beta
                config_data[self.placement_camera]["views_config"][index]["args"][2] = zoom

                if method is not None:
                    config_data[self.placement_camera]["views_config"][index]["method"] = method

                if top is not None:
                    config_data[self.placement_camera]["views_config"][index]["crop_value"][0] = top
                if btm is not None:
                    config_data[self.placement_camera]["views_config"][index]["crop_value"][1] = btm
                if right is not None:
                    config_data[self.placement_camera]["views_config"][index]["crop_value"][2] = right
                if left is not None:
                    config_data[self.placement_camera]["views_config"][index]["crop_value"][3] = left
                if rotation_anypoint is not None:
                    config_data[self.placement_camera]["views_config"][index][
                        "rotation_angle_result_anypoint"] = rotation_anypoint

                config_data[self.placement_camera]["views_config"][index]["rotation_angle"] = rotation_angle
                # Simpan perubahan kembali ke file JSON
                with open(cache_file, "w") as file:
                    json.dump(config_data, file, indent=4)

                self.reload_views_config()
                view = self.views_config[index]
                # pause = view["pause_view"]
                # if pause and self.generate8K[index] and False:
                #     if getattr(self, "generate_maps_specific_thread", None):
                #         if self.generate_maps_specific_thread.isRunning():
                #             self.generate_maps_specific_thread.quit()
                #             self.generate_maps_specific_thread.wait()
                #
                #     self.generate_maps_specific_thread = GenerateSpecificMapThread(controller=self, index=index)
                #     self.generate_maps_specific_thread.finished.connect(self.on_generate_finished)
                #     self.generate_maps_specific_thread.error.connect(self.on_generate_error)
                #     self.generate_maps_specific_thread.start()
                # else:
                #     # ✅ run directly
                #     self.generate_specific_map(index)
                self.generate_specific_map(index)
            else:
                logger.error(f"Error: Index {index} out of range.")

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def on_generate_finished(self, index):
        thread = getattr(self, "generate_maps_specific_thread", None)
        if thread is not None:
            if thread.isRunning():
                thread.quit()
                thread.wait()
            thread.deleteLater()
            self.generate_maps_specific_thread = None

    def on_generate_error(self, message):
        print(f"❌ Thread error: {message}")

    def update_json_and_reload_config_view(self, index, parameter, value):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        if index < 0:
            index = 0

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

            if value is not None:
                config_data[self.placement_camera]["views_config"][index][parameter] = value  # Toggle the value

            # Simpan perubahan kembali ke file JSON
            with open(cache_file, "w") as file:
                json.dump(config_data, file, indent=4)
            self.reload_views_config()
            logger.info(f"Updated views_config.json parameter {parameter} value {value}.")

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def update_json_and_generate_map_pano(self, index, alpha_max, alpha, beta, top, btm, right, left):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)
            # Pastikan indeks yang diberikan valid
            if 0 <= index < len(config_data[self.placement_camera]["views_config"]):
                # Ubah nilai `alpha` (args[0]) dan `beta` (args[1]) di indeks tertentu
                config_data[self.placement_camera]["views_config"][0]["args"][0] = alpha_max
                config_data[self.placement_camera]["views_config"][0]["args"][1] = alpha
                config_data[self.placement_camera]["views_config"][0]["args"][2] = beta

                config_data[self.placement_camera]["views_config"][0]["crop_value"][0] = top
                config_data[self.placement_camera]["views_config"][0]["crop_value"][1] = btm
                config_data[self.placement_camera]["views_config"][0]["crop_value"][2] = right
                config_data[self.placement_camera]["views_config"][0]["crop_value"][3] = left

                # Simpan perubahan kembali ke file JSON
                with open(cache_file, "w") as file:
                    json.dump(config_data, file, indent=4)

                # logger.info(f"Updated index {index} with alpha={alpha}, beta={beta}, zoom={zoom}")
                # Reload views_config dari file agar nilai terbaru terpakai
                self.reload_views_config()
                # Generate ulang map hanya untuk indeks yang diperbarui
                self.generate_specific_map(0)

            else:
                logger.error(f"Error: Index {index} out of range.")

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def reload_views_config(self):
        """Muat ulang konfigurasi views_config dari views_config.json."""
        # Path file
        cache_dir = self.get_cache_dir_for_frame()
        cache_path = os.path.join(cache_dir, "views_config.json")
        model_path = resource_path('models/util/views_config.json')

        # Cek apakah file di cache ada
        if os.path.exists(cache_path):
            # Load dari cache
            with open(cache_path, "r") as file:
                config_data = json.load(file)
        else:
            # Load dari model jika cache tidak ada
            with open(model_path, "r") as file:
                config_data = json.load(file)

            # Pastikan folder cache ada sebelum menyimpan file
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)

            # Simpan ke cache untuk penggunaan berikutnya
            with open(cache_path, "w") as file:
                json.dump(config_data, file, indent=4)

        # Mapping method names to actual functions
        method_mapping = {
            "maps_panorama_car": self.moildev.maps_panorama_car,
            "maps_panorama_tube": self.moildev.maps_panorama_tube,
            "maps_anypoint_mode1": self.moildev.maps_anypoint_mode1,
            "maps_anypoint_mode2": self.moildev.maps_anypoint_mode2
        }
        method_mapping_temp = {
            "maps_panorama_car": self.moildev_tmp.maps_panorama_car,
            "maps_panorama_tube": self.moildev_tmp.maps_panorama_tube,
            "maps_anypoint_mode1": self.moildev_tmp.maps_anypoint_mode1,
            "maps_anypoint_mode2": self.moildev_tmp.maps_anypoint_mode2
        }
        self.placement_camera = config_data["placement_camera"]
        config_data_by_placement_camera = config_data[self.placement_camera]
        DEFAULTS = [0, 0, 5]
        # Normalisasi setiap view["args"]
        for view in config_data_by_placement_camera.get("views_config", []):
            args = list(view.get("args", []))
            if len(args) < 3:
                args += [None] * (3 - len(args))
            elif len(args) > 3:
                args = args[:3]
            for i in range(3):
                if args[i] is None:
                    args[i] = DEFAULTS[i]
            view["args"] = args
        os.makedirs(os.path.dirname(cache_path), exist_ok=True)
        with open(cache_path, "w") as f:
            json.dump(config_data, f, indent=4)

        self.views_config = [
            {
                "type": view["type"],
                "method": method_mapping[view["method"]],
                "method_temp": method_mapping_temp[view["method"]],
                "args": tuple(view["args"]),
                "rotation_angle": view["rotation_angle"],
                "rotation_angle_result_anypoint": view["rotation_angle_result_anypoint"],
                "crop_value": view["crop_value"],
                "selected_point_transformation": view["selected_point_transformation"],
                "vertical_flip": view["vertical_flip"],
                "horizontal_flip": view["horizontal_flip"],
                "pause_view": view["pause_view"],
                "name_parameter_pause": view["name_parameter_pause"],
                "lock_ai_tracking": view["lock_ai_tracking"],
                "show_original_fisheye": view["show_original_fisheye"],
                "label": view["label"],
                "pointer": tuple(view["pointer"])
            }
            for view in config_data_by_placement_camera["views_config"]
        ]
        self.new_width, self.new_height = config_data_by_placement_camera["resolution_maps"]["width"], \
            config_data_by_placement_camera["resolution_maps"][
                "height"]
        self.pano_width, self.pano_height = config_data_by_placement_camera["resolution_maps"]["width"], \
            config_data_by_placement_camera["resolution_maps"][
                "height"]
        self.rotation_angle_original_frame = config_data_by_placement_camera["rotation_angle_original_frame"]
        self.slider_vertical = config_data_by_placement_camera["vertical_slider"]
        self.slider_horizontal = config_data_by_placement_camera["horizontal_slider"]
        self.set_panorama_show = config_data_by_placement_camera["show_panorama_discussion_mode"]
        self.default_view_presentation = config_data_by_placement_camera["index_default_view_presentation_mode"]
        self.limit_anypoint_show = config_data_by_placement_camera["limit_view"]
        self.anypoint_on_top = config_data_by_placement_camera["anypoint_on_top"]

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

    def generate_specific_map(self, index):
        """Generate ulang maps hanya untuk indeks tertentu."""
        if self.views_config is None or index >= len(self.views_config):
            logger.error(f"Error: Index {index} tidak valid atau views_config belum dimuat.")
            return

        view = self.views_config[index]
        if self.generate8K[index]:
            ori_map_x, ori_map_y = view["method_temp"](*view["args"])
        else:
            ori_map_x, ori_map_y = view["method"](*view["args"])
        is_panorama = view["type"] == "panorama"
        self.map_x, self.map_y = self.resize_maps(ori_map_x, ori_map_y, is_panorama)

        # Croping
        height_map, width_map = self.map_x.shape[:2]

        # Crop persentase (misal kamu sudah punya dari UI)
        crop_top_percent = view["crop_value"][0] / 100.0
        crop_btm_percent = view["crop_value"][1] / 100.0
        crop_right_percent = view["crop_value"][2] / 100.0
        crop_left_percent = view["crop_value"][3] / 100.0

        # Hitung pixel crop berdasarkan ukuran asli map
        crop_top = int(height_map * crop_top_percent)
        crop_btm = int(height_map * crop_btm_percent)
        crop_left = int(width_map * crop_left_percent)
        crop_right = int(width_map * crop_right_percent)

        # Apply rotation to the cropped maps
        rotation_angle = view["rotation_angle_result_anypoint"]  # for example, rotate by 90 degrees
        if rotation_angle != 0:
            self.map_x, self.map_y = self.rotate_map(self.map_x, self.map_y, rotation_angle)

            # After rotation, calculate the largest rotated rectangle
            rotated_width, rotated_height = self.largest_rotated_rect(
                width_map, height_map, math.radians(rotation_angle)
            )

            # Crop the map around the largest axis-aligned rectangle
            self.map_x = self.crop_around_center(self.map_x, rotated_width, rotated_height)
            self.map_y = self.crop_around_center(self.map_y, rotated_width, rotated_height)

        # Crop map_x dan map_y
        map_x_cropped = self.map_x[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]
        map_y_cropped = self.map_y[crop_top:height_map - crop_btm, crop_left:width_map - crop_right]

        # Simpan hasil crop ke self (jika ingin pakai ulang)
        self.map_x = map_x_cropped
        self.map_y = map_y_cropped

        # Update maps berdasarkan indeksnya
        if is_panorama:
            self.maps_pano[index] = (self.map_x, self.map_y)
        else:
            index = index - 1
            self.maps[index] = (self.map_x, self.map_y)

        # logger.info(f"Regenerated map for index {index}.")

    def place_with_aspect_ratio(self, source, target_width, target_height):
        """Fit an image within the target size, maintaining aspect ratio with padding."""
        src_height, src_width, _ = source.shape
        scale = min(target_width / src_width, target_height / src_height)
        new_width = int(src_width * scale)
        new_height = int(src_height * scale)

        # Resize the source image
        resized = cv2.resize(source, (new_width, new_height), interpolation=cv2.INTER_LINEAR)

        # Create a blank (black) image for the target size
        fitted = np.zeros((target_height, target_width, 3), dtype=np.uint8)

        # Calculate offsets to center the resized image
        y_offset = (target_height - new_height) // 2
        x_offset = (target_width - new_width) // 2

        # Place the resized image onto the blank canvas
        fitted[y_offset:y_offset + new_height, x_offset:x_offset + new_width] = resized
        return fitted

    def place_view_on_canvas(self, canvas, view, x_start, y_start, target_width, target_height,
                             custom_x_offset=None, custom_y_offset=None, padding=2, padding_color=(0, 0, 0),
                             add_green_padding=False, transformation=None):
        """
        Crop, resize, and place a view on the canvas with optional custom offsets and padding colors.
        The function adds optional green padding inside the black padding.

        Args:
            canvas: Target canvas where the view will be placed.
            view: Input image or frame to be placed on the canvas.
            x_start: Starting x-coordinate on the canvas.
            y_start: Starting y-coordinate on the canvas.
            target_width: Desired width for the view on the canvas.
            target_height: Desired height for the view on the canvas.
            custom_x_offset: Custom x offset for cropping the view. Defaults to centering.
            custom_y_offset: Custom y offset for cropping the view. Defaults to centering.
            padding: Padding size in pixels around the view.
            padding_color: Color of the outer padding (default: black).
            green_margin_color: Color of the inner padding (default: green).
            add_green_padding: If True, adds green padding around the view inside the black padding.
        """
        green_margin_color = (0, 255, 0)
        original_height, original_width = view.shape[:2]
        effective_width = target_width - 2 * padding * 2  # Double padding for both inner (green) and outer (black)
        effective_height = target_height - 2 * padding * 2
        scale = max(effective_width / original_width, effective_height / original_height)
        crop_width = int(effective_width / scale)
        crop_height = int(effective_height / scale)

        if transformation:
            resized_view = self.place_with_aspect_ratio(view, target_width, target_height)
            resized_view = cv2.resize(resized_view, (effective_width, effective_height), interpolation=cv2.INTER_LINEAR)
        else:
            # Calculate scaling factor to fit the view within the target dimensions minus padding

            # Determine x and y offsets for cropping
            x_offset = custom_x_offset if custom_x_offset is not None else (original_width - crop_width) // 2
            y_offset = custom_y_offset if custom_y_offset is not None else (original_height - crop_height) // 2

            # Ensure offsets stay within bounds
            x_offset = max(0, min(x_offset, original_width - crop_width))
            y_offset = max(0, min(y_offset, original_height - crop_height))

            # Crop and resize the view
            cropped_view = view[y_offset:y_offset + crop_height, x_offset:x_offset + crop_width]
            resized_view = cv2.resize(cropped_view, (effective_width, effective_height), interpolation=cv2.INTER_LINEAR)

        # Step 1: Add green padding inside (if requested)
        if add_green_padding:
            green_margin_view = np.full((effective_height + padding * 2, effective_width + padding * 2, 3),
                                        green_margin_color, dtype=np.uint8)
            green_margin_view[padding:effective_height + padding, padding:effective_width + padding] = resized_view
        else:
            # If no green padding, just use the resized view with black padding
            green_margin_view = np.full((effective_height + padding * 2, effective_width + padding * 2, 3),
                                        padding_color, dtype=np.uint8)
            green_margin_view[padding:effective_height + padding, padding:effective_width + padding] = resized_view

        # Step 2: Add black padding around the green margin
        padded_view = np.full((target_height, target_width, 3), padding_color, dtype=np.uint8)
        padded_view[padding:target_height - padding, padding:target_width - padding] = green_margin_view

        # Step 3: Place the final padded view onto the canvas
        canvas[y_start:y_start + target_height, x_start:x_start + target_width] = padded_view

    def place_view_on_canvas_new(self, canvas, view, x_start, y_start, target_width, target_height,
                                 custom_x_offset=None, custom_y_offset=None, padding=1, padding_color=(0, 0, 0)):
        original_height, original_width = view.shape[:2]

        # Calculate scaling factor to fit the view within the target dimensions minus padding
        effective_width = target_width - 2 * padding
        effective_height = target_height - 2 * padding
        scale = max(effective_width / original_width, effective_height / original_height)
        crop_width = int(effective_width / scale)
        crop_height = int(effective_height / scale)

        # Determine x and y offsets for cropping
        x_offset = custom_x_offset if custom_x_offset is not None else (original_width - crop_width) // 2

        # In the case of "DOWN" (panorama), crop from the bottom:
        if custom_y_offset is None:
            # Dynamically calculate y_offset to keep the top and crop the bottom
            y_offset = original_height - crop_height
        else:
            # If custom_y_offset is provided, it overrides the default behavior
            y_offset = custom_y_offset

        # Ensure offsets stay within bounds
        x_offset = max(0, min(x_offset, original_width - crop_width))
        y_offset = max(0, min(y_offset, original_height - crop_height))

        # Crop and resize the view
        cropped_view = view[y_offset:y_offset + crop_height, x_offset:x_offset + crop_width]
        resized_view = cv2.resize(cropped_view, (effective_width, effective_height), interpolation=cv2.INTER_LINEAR)

        # Create a blank image with the padding color
        padded_view = np.full((target_height, target_width, 3), padding_color, dtype=np.uint8)

        # Place the resized view onto the padded background
        padded_view[padding:target_height - padding, padding:target_width - padding] = resized_view

        # Place the padded view on the canvas
        canvas[y_start:y_start + target_height, x_start:x_start + target_width] = padded_view

    def generate_grid_layout(self, canvas, views, grid_width, grid_height, start_x=0, start_y=0, anypoint_views=None):
        """
        Generate a grid layout for multiple views on the canvas with detection and padding for mouth openness.
        """
        if len(views) == 4 and self.set_panorama_show == True:
            rows = 1
            cols = 4
        else:
            # Calculate rows and columns dynamically based on the number of views
            rows = int(len(views) ** 0.5)
            cols = (len(views) + rows - 1) // rows
        each_width = grid_width // cols
        each_height = grid_height // rows

        current_time = time.time()  # Get the current time in seconds

        # Simpan info grid untuk dipakai nanti
        self.grid_info = {
            "rows": rows,
            "cols": cols,
            "each_width": each_width,
            "each_height": each_height,
            "start_x": start_x,
            "start_y": start_y,
            "views_count": len(views)
        }

        def check_transformation():
            if selected_point_transformation:
                original_aspect_ratio = anypoint_views[idx].shape[1] / anypoint_views[idx].shape[0]
                target_width = each_width
                target_height = each_height
                mini_map_width = target_width // 4  # You can adjust this to your preference
                mini_map_height = int(mini_map_width / original_aspect_ratio)  # Adjust this to fit the mini-map

                if mini_map_height > each_height // 4:
                    mini_map_height = each_height // 4
                    mini_map_width = int(mini_map_height * original_aspect_ratio)

                # Resize the current frame to fit the mini-map size
                mini_map = cv2.resize(anypoint_views[idx], (mini_map_width, mini_map_height))

                # Tentukan posisi x, y untuk meletakkan mini-map
                x_start = start_x + each_width * (idx % cols)
                y_start = start_y + each_height * (idx // cols)

                # Tentukan posisi mini-map dengan memperhatikan x_start dan y_start
                mini_map_x = x_start + each_width - mini_map_width - 1  # Tambahkan margin 1px ke kanan
                mini_map_y = y_start + 1  # Tambahkan margin 1px ke atas

                # Tempatkan mini-map di pojok kanan atas pada canvas yang sudah disesuaikan
                canvas[mini_map_y:mini_map_y + mini_map_height, mini_map_x:mini_map_x + mini_map_width] = mini_map

        for idx, view in enumerate(views):
            index_anypoint = idx + 1
            mouth_open_detected = False
            row = idx // cols
            col = idx % cols
            x_start = start_x + each_width * col
            y_start = start_y + each_height * row

            view_config = self.views_config[idx + 1]
            selected_point_transformation = view_config["selected_point_transformation"]
            pause_view = view_config["pause_view"]
            # Skip detection if it was detected in the last 1 seconds
            if idx in self.last_detection_time and current_time - self.last_detection_time[idx] < 1:
                self.place_view_on_canvas(canvas, view, x_start, y_start, each_width, each_height,
                                          padding_color=(0, 0, 0), add_green_padding=True,
                                          transformation=selected_point_transformation)
                check_transformation()

                if self.set_identify_show:
                    self.put_text(idx, canvas, x_start, y_start, each_width, each_height)
                if pause_view:
                    self.put_icon_pause(canvas, x_start, y_start, text=self.label_pause_resolution[index_anypoint])
                continue  # Skip detection if under the 3-second threshold

            frame_height, frame_width = view.shape[:2]

            # Convert frame to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(view, cv2.COLOR_BGR2RGB)

            # Process frame with MediaPipe Face Mesh
            results = self.face_mesh.process(rgb_frame)
            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    # Extract lip landmark positions
                    upper_lip = face_landmarks.landmark[self.UPPER_LIP]
                    lower_lip = face_landmarks.landmark[self.LOWER_LIP]

                    # Convert normalized coordinates to pixel values
                    upper_lip_y = int(upper_lip.y * frame_height)
                    lower_lip_y = int(lower_lip.y * frame_height)

                    # Compute mouth opening distance
                    mouth_open_distance = abs(lower_lip_y - upper_lip_y)

                    # Define threshold for mouth openness (adjustable)
                    if mouth_open_distance > 5:  # Adjust this threshold if needed
                        mouth_open_detected = True
                        break  # Stop checking after detecting one open mouth

            # If mouth is detected, set the last detection time for that index
            if mouth_open_detected:
                self.last_detection_time[idx] = current_time
                self.place_view_on_canvas(canvas, view, x_start, y_start, each_width, each_height,
                                          padding_color=(0, 0, 0), add_green_padding=True,
                                          transformation=selected_point_transformation)  # Green for open mouth
                check_transformation()

                if self.set_identify_show:
                    self.put_text(idx, canvas, x_start, y_start, each_width, each_height)
                if pause_view:
                    self.put_icon_pause(canvas, x_start, y_start, text=self.label_pause_resolution[index_anypoint])

            else:
                self.place_view_on_canvas(canvas, view, x_start, y_start, each_width, each_height,
                                          transformation=selected_point_transformation)  # Default padding
                check_transformation()

                if self.set_identify_show:
                    self.put_text(idx, canvas, x_start, y_start, each_width, each_height)
                if pause_view:
                    self.put_icon_pause(canvas, x_start, y_start, text=self.label_pause_resolution[index_anypoint])

    def put_icon_pause(self, canvas, x_start=0, y_start=0, text=None, text_offset=5):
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

    def add_icon_to_canvas(self, canvas, icon_path, x_offset=20, y_offset=20, icon_width=25, icon_height=25):
        """
        Add a PNG icon to the canvas at a specified position.

        Args:
            canvas: The canvas where the icon will be placed.
            icon_path: Path to the PNG icon image file.
            x_offset: Horizontal offset from the left side of the canvas (default: 20 pixels).
            y_offset: Vertical offset from the bottom of the canvas (default: 20 pixels).
            icon_width: Width of the icon in pixels (default: 25 pixels).
            icon_height: Height of the icon in pixels (default: 25 pixels).
        """
        # Load the PNG icon
        icon = cv2.imread(icon_path, cv2.IMREAD_UNCHANGED)

        if icon is None:
            raise FileNotFoundError(logger.error(f"Icon file not found or unsupported format: {icon_path}"))

        # Resize the icon (if needed)
        resized_icon = cv2.resize(icon, (icon_width, icon_height), interpolation=cv2.INTER_AREA)

        # Determine the position on the canvas
        canvas_height, canvas_width = canvas.shape[:2]
        x_start = x_offset
        y_start = canvas_height - icon_height - y_offset

        # Ensure the icon fits within the canvas bounds
        if x_start + icon_width > canvas_width or y_start + icon_height > canvas_height or x_start < 0 or y_start < 0:
            raise ValueError(logger.error("Icon position or size exceeds canvas dimensions."))

        # Add the icon to the canvas
        if resized_icon.shape[2] == 4:  # Check if the icon has an alpha channel
            alpha_channel = resized_icon[:, :, 3] / 255.0
            for c in range(3):  # Apply alpha blending for RGB channels
                canvas[y_start:y_start + icon_height, x_start:x_start + icon_width, c] = (
                        canvas[y_start:y_start + icon_height, x_start:x_start + icon_width, c] * (1 - alpha_channel) +
                        resized_icon[:, :, c] * alpha_channel
                )
        else:
            canvas[y_start:y_start + icon_height, x_start:x_start + icon_width] = resized_icon

    def put_icon_by_view(self, canvas):
        if self.view_mode == "discussion_mode":
            path = resource_path('assets/icons/discussion2.png')
        elif self.view_mode == "global_mode":
            path = resource_path('assets/icons/global.png')
        elif self.view_mode == "patrol_mode":
            path = resource_path('assets/icons/patrol.png')
        elif self.view_mode == "presentation_mode":
            path = resource_path('assets/icons/presentation.png')
        else:
            path = resource_path('assets/icons/original.png')
        self.add_icon_to_canvas(canvas=canvas, icon_path=path)

    def get_view_index_by_point(self, pos_x, pos_y):
        info = self.grid_info
        col = (pos_x - info["start_x"]) // info["each_width"]
        row = (pos_y - info["start_y"]) // info["each_height"]
        index = row * info["cols"] + col
        return index

    def get_view_by_point_patrol_mode(self, pos_x, pos_y):
        # Normalisasi nilai slider ke [0, 1]
        val = float(self.slider_horizontal)
        if val > 1.0:  # kalau datangnya sebagai persen (0–100)
            ratio_anypoint_width = val / 100.0
        else:  # kalau sudah rasio (0–1)
            ratio_anypoint_width = val

        # Clamp ke [0, 1] untuk mencegah nilai aneh (mis. <0 atau >1)
        ratio_anypoint_width = max(0.0, min(1.0, ratio_anypoint_width))

        target_width = int(round(self.canvas_width * ratio_anypoint_width))

        # Pastikan pos dalam area kanvas
        if 0 <= pos_x < target_width and 0 <= pos_y < self.canvas_height:
            return 0
        return -1

    def create_pixmap_from_map(self, view, index_view, resolution=None):
        # Dapatkan map_x dan map_y
        if self.generate8K[index_view]:
            map_x, map_y = view["method_temp"](*view["args"])
        else:
            map_x, map_y = view["method"](*view["args"])  # map_x, map_y biasanya numpy arrays
        is_panorama = view["type"] == "panorama"
        pause_view = view["pause_view"]
        if self.placement_camera == "UP":
            if not is_panorama:
                map_x = cv2.rotate(map_x, cv2.ROTATE_180)
                map_y = cv2.rotate(map_y, cv2.ROTATE_180)
        else:
            if is_panorama:
                map_x = cv2.rotate(map_x, cv2.ROTATE_180)
                map_y = cv2.rotate(map_y, cv2.ROTATE_180)
        # Lakukan remap dengan OpenCV
        if pause_view:
            frame = self.get_saved_original_pause_view(index_view)
        else:
            frame = self.current_frame
        remapped = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)

        if is_panorama:
            remapped = cv2.resize(remapped, (remapped.shape[1] * 2, remapped.shape[0]))

        selected_point_transformation = view["selected_point_transformation"]
        if selected_point_transformation:
            remapped = self.perspective_transform(selected_point_transformation, remapped)

        if resolution is not None:
            width, height = map(int, resolution.split('x'))
            remapped = cv2.resize(remapped, (width, height), interpolation=cv2.INTER_LINEAR)

        # Konversi BGR ke RGB
        remapped_rgb = cv2.cvtColor(remapped, cv2.COLOR_BGR2RGB)

        # Buat QImage dari numpy array
        h, w, ch = remapped_rgb.shape
        bytes_per_line = ch * w
        qimg = QImage(remapped_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)

        # Buat QPixmap dari QImage
        pixmap = QPixmap.fromImage(qimg)

        return pixmap

    def create_pixmap_from_current_frame(self):
        if self.current_frame is None:
            logger.error("No frame to save")
            return

            # Convert OpenCV image (BGR) to QImage (RGB)
        frame = self.current_frame
        height, width, channel = frame.shape
        bytes_per_line = 3 * width
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        qimage = QImage(rgb_frame.data, width, height, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage)

        return pixmap

    def process_frame(self, frame):
        temp_canvas_height, temp_canvas_width = self.canvas_height, self.canvas_width
        temp_frame_height = self.frame_height
        if self.view_mode is not None:
            if self.view_mode == "global_mode":
                canvas = np.zeros((temp_canvas_height, temp_canvas_width, 3), dtype=np.uint8)

                panorama_maps = [maps_pano for i, maps_pano in enumerate(self.maps_pano)]
                map_x, map_y = panorama_maps[0]
                view_config = self.views_config[0]
                pause_view = view_config["pause_view"]

                if pause_view:
                    frame = self.get_saved_original_pause_view(0)
                else:
                    frame = self.current_frame

                pano_view = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)

                remapped_view = cv2.resize(pano_view,
                                           (pano_view.shape[1] * 2, pano_view.shape[0]),
                                           interpolation=cv2.INTER_LINEAR)

                if view_config.get("horizontal_flip", False):
                    remapped_view = cv2.flip(remapped_view, 1)  # Flip horizontally
                if view_config.get("vertical_flip", False):
                    remapped_view = cv2.flip(remapped_view, 0)  # Flip vertically

                # Split the remapped view vertically into two parts
                height, width, _ = remapped_view.shape
                split_index = width // 2  # Calculate the midpoint of the width

                remapped_left = remapped_view[:, :split_index]  # Left half
                remapped_right = remapped_view[:, split_index:]  # Right half

                # Fit remapped_left into the top half of the canvas
                self.place_view_on_canvas(canvas, remapped_left, 0, 0, temp_canvas_width, temp_frame_height)

                # Fit remapped_right into the bottom half of the canvas
                self.place_view_on_canvas(canvas, remapped_right, 0, temp_frame_height, temp_canvas_width,
                                          temp_frame_height)

                if pause_view:
                    self.put_icon_pause(canvas, text=self.label_pause_resolution[0])

                # Ensure that the `canvas` now contains the images placed properly
                processed_frame = canvas  # Final processed frame
                return processed_frame

            elif self.view_mode == "discussion_mode":
                canvas = np.zeros((temp_canvas_height, temp_canvas_width, 3), dtype=np.uint8)
                # Check panorama show
                has_panorama = self.set_panorama_show
                # Main code
                if has_panorama:
                    # --- Calculate ratios and pixel heights ---
                    ratio_panorama_height = 1 - self.slider_vertical
                    anypoint_ratio = self.slider_vertical
                    anypoint_height_px = int(temp_canvas_height * anypoint_ratio)
                    panorama_height_px = int(temp_canvas_height * ratio_panorama_height)
                    # --- Determine start positions dynamically ---
                    if self.anypoint_on_top:
                        anypoint_start_y = 0
                        panorama_start_y = anypoint_height_px
                    else:
                        anypoint_start_y = panorama_height_px
                        panorama_start_y = 0
                    # --- Panorama setup ---
                    map_x, map_y = self.maps_pano[0]
                    view_config = self.views_config[0]
                    pause_view = view_config["pause_view"]
                    if pause_view:
                        frame_pano = self.get_saved_original_pause_view(0)
                    else:
                        frame_pano = self.current_frame
                    pano_view = cv2.remap(frame_pano, map_x, map_y, interpolation=cv2.INTER_LINEAR)
                    # Resize the remapped panorama view to double its width
                    remapped_view = cv2.resize(
                        pano_view,
                        (pano_view.shape[1] * 2, pano_view.shape[0]),
                        interpolation=cv2.INTER_LINEAR
                    )
                    if view_config.get("horizontal_flip", False):
                        remapped_view = cv2.flip(remapped_view, 1)
                    if view_config.get("vertical_flip", False):
                        remapped_view = cv2.flip(remapped_view, 0)
                    self.panorama_image = remapped_view
                    # Place panorama on canvas at calculated position
                    self.place_view_on_canvas(
                        canvas, remapped_view, 0, panorama_start_y, temp_canvas_width, panorama_height_px
                    )
                    self.panorama_image_adjust = canvas[
                                                 panorama_start_y:panorama_start_y + panorama_height_px,
                                                 0:temp_canvas_width].copy()
                    if pause_view:
                        self.put_icon_pause(canvas, text=self.label_pause_resolution[0])
                    # --- Anypoint views ---
                    if len(self.maps) > 0:
                        remapped_views, anypoint_views = self.anypoint_process_show(self.maps, frame)
                        self.generate_grid_layout(
                            canvas, remapped_views, temp_canvas_width, anypoint_height_px,
                            start_y=anypoint_start_y,
                            anypoint_views=anypoint_views
                        )
                        self.grid_info.update({"start_x": 0, "start_y": anypoint_start_y})
                        # Update final anypoint image
                        self.anypoint_image = canvas
                else:
                    # Anypoint views fill all canvas
                    if len(self.maps) > 0:
                        remapped_views, anypoint_views = self.anypoint_process_show(self.maps, frame)
                        self.generate_grid_layout(canvas, remapped_views, temp_canvas_width, temp_canvas_height,
                                                  anypoint_views=anypoint_views)

                        self.anypoint_image = canvas

                processed_frame = cv2.resize(canvas, (temp_canvas_width, temp_canvas_height),
                                             interpolation=cv2.INTER_LINEAR)
                return processed_frame
            elif self.view_mode == "patrol_mode":
                # Create a blank canvas
                canvas = np.zeros((temp_canvas_height, temp_canvas_width, 3), dtype=np.uint8)

                # Bagian 25% untuk anypoint_maps
                map_x, map_y = self.maps[0]
                view_config = self.views_config[1]
                pause_view = view_config["pause_view"]
                if pause_view:
                    frame = self.get_saved_original_pause_view(1)
                else:
                    frame = self.current_frame

                anypoint_view = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)

                if view_config.get("horizontal_flip", False):
                    anypoint_view = cv2.flip(anypoint_view, 1)  # Flip horizontally
                if view_config.get("vertical_flip", False):
                    anypoint_view = cv2.flip(anypoint_view, 0)  # Flip vertically

                selected_point_transformation = view_config["selected_point_transformation"]
                horizontal_flip, vertical_flip = view_config["horizontal_flip"], view_config["vertical_flip"]
                if selected_point_transformation:
                    anypoint_view_original = anypoint_view
                    anypoint_view = self.perspective_transform(selected_point_transformation, anypoint_view,
                                                               horizontal_flip, vertical_flip)

                # split ratio horizontal slider
                ratio_anypoint_width = self.slider_horizontal
                ratio_panorama_width = 1 - ratio_anypoint_width
                # Round the values to 2 decimal places
                ratio_anypoint_width = round(ratio_anypoint_width, 2)
                ratio_panorama_width = round(ratio_panorama_width, 2)

                # Tentukan dimensi target untuk area 25%
                target_width = int(temp_canvas_width * ratio_anypoint_width)
                target_height = temp_canvas_height

                # Gunakan fungsi untuk menempatkan gambar di canvas dengan rasio yang terjaga
                self.place_view_on_canvas(
                    canvas=canvas,
                    view=anypoint_view,
                    x_start=0,  # Mulai dari sisi kiri canvas
                    y_start=0,  # Mulai dari atas canvas
                    target_width=target_width,
                    target_height=target_height,
                    custom_x_offset=None,  # Otomatis di tengah horizontal
                    custom_y_offset=None,
                    transformation=selected_point_transformation  # Otomatis di tengah vertikal
                )
                if selected_point_transformation:
                    # Hitung rasio aspek dari gambar asli
                    original_aspect_ratio = anypoint_view_original.shape[1] / anypoint_view_original.shape[0]

                    # Tentukan ukuran untuk mini-map berdasarkan rasio tersebut
                    mini_map_width = target_width // 4  # Sesuaikan ini dengan preferensimu
                    mini_map_height = int(mini_map_width / original_aspect_ratio)

                    # Pastikan mini-map tidak melebihi tinggi canvas yang tersedia
                    if mini_map_height > target_height // 4:
                        mini_map_height = target_height // 4
                        mini_map_width = int(mini_map_height * original_aspect_ratio)

                    # Resize gambar untuk mini-map
                    mini_map = cv2.resize(anypoint_view_original, (mini_map_width, mini_map_height))

                    # Tentukan posisi mini-map dengan margin 1px
                    mini_map_x = target_width - mini_map_width - 1  # 1px margin dari sisi kanan
                    mini_map_y = 1  # 1px margin dari sisi atas

                    # Tempatkan mini-map pada canvas dengan 1px jarak
                    canvas[mini_map_y:mini_map_y + mini_map_height, mini_map_x:mini_map_x + mini_map_width] = mini_map

                self.anypoint_image = canvas

                if pause_view:
                    self.put_icon_pause(canvas, text=self.label_pause_resolution[1])

                # Bagian 75% untuk panorama
                map_x, map_y = self.maps_pano[0]
                view_config = self.views_config[0]
                pause_view = view_config["pause_view"]
                if pause_view:
                    frame = self.get_saved_original_pause_view(0)
                else:
                    frame = self.current_frame
                pano_view = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)
                remapped_view = cv2.resize(pano_view, (pano_view.shape[1] * 2, pano_view.shape[0]),
                                           interpolation=cv2.INTER_LINEAR)

                if view_config.get("horizontal_flip", False):
                    remapped_view = cv2.flip(remapped_view, 1)  # Flip horizontally
                if view_config.get("vertical_flip", False):
                    remapped_view = cv2.flip(remapped_view, 0)  # Flip vertically

                original_height, original_width, _ = remapped_view.shape  # Get the dimensions of the remapped view
                custom_y_offset = original_height - int(original_height * 0.3)

                # Geser panorama dari kiri ke kanan
                display_width = int(temp_canvas_width * ratio_panorama_width)
                if original_width <= display_width:
                    self.current_offset = 0
                    cropped_panorama = remapped_view
                else:
                    # ✅ Lanjutkan patroli seperti biasa
                    self.current_offset += self.direction * 2

                    if self.current_offset + display_width >= original_width:
                        self.current_offset = original_width - display_width
                        self.direction *= -1

                    elif self.current_offset < 0:
                        self.current_offset = 0
                        self.direction *= -1

                    cropped_panorama = remapped_view[:, self.current_offset:self.current_offset + display_width]

                # Gunakan fungsi untuk menempatkan panorama di canvas
                self.place_view_on_canvas(
                    canvas=canvas,
                    view=cropped_panorama,
                    x_start=int(temp_canvas_width * ratio_anypoint_width),  # Mulai dari batas kanan 25% area anypoint
                    y_start=0,  # Mulai dari atas canvas
                    target_width=display_width,
                    target_height=temp_canvas_height,
                    custom_x_offset=None,
                    custom_y_offset=custom_y_offset,
                )
                if pause_view:
                    self.put_icon_pause(canvas, x_start=int(temp_canvas_width * ratio_anypoint_width),
                                        text=self.label_pause_resolution[0])

                # Tampilkan canvas
                processed_frame = canvas
                return processed_frame
            elif self.view_mode == "presentation_mode":
                # Create a blank canvas
                canvas = np.zeros((temp_canvas_height, temp_canvas_width, 3), dtype=np.uint8)
                anypoint_maps = [maps for i, maps in enumerate(self.maps)]
                map_x, map_y = anypoint_maps[self.default_view_presentation]
                view_config = self.views_config[self.default_view_presentation + 1]
                pause_view = view_config["pause_view"]
                if pause_view:
                    frame = self.get_saved_original_pause_view(self.default_view_presentation + 1)
                else:
                    frame = self.current_frame

                anypoint_view = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)

                if view_config.get("horizontal_flip", False):
                    anypoint_view = cv2.flip(anypoint_view, 1)  # Flip horizontally
                if view_config.get("vertical_flip", False):
                    anypoint_view = cv2.flip(anypoint_view, 0)  # Flip vertically

                selected_point_transformation = view_config["selected_point_transformation"]
                horizontal_flip, vertical_flip = view_config["horizontal_flip"], view_config["vertical_flip"]
                if selected_point_transformation:
                    anypoint_view_original = anypoint_view
                    anypoint_view = self.perspective_transform(selected_point_transformation, anypoint_view,
                                                               horizontal_flip, vertical_flip)

                # Tentukan dimensi target untuk area 25%
                target_width = temp_canvas_width
                target_height = temp_canvas_height

                # Gunakan fungsi untuk menempatkan gambar di canvas dengan rasio yang terjaga
                self.place_view_on_canvas(
                    canvas=canvas,
                    view=anypoint_view,
                    x_start=0,  # Mulai dari sisi kiri canvas
                    y_start=0,  # Mulai dari atas canvas
                    target_width=target_width,
                    target_height=target_height,
                    custom_x_offset=None,  # Otomatis di tengah horizontal
                    custom_y_offset=None,
                    transformation=selected_point_transformation  # Otomatis di tengah vertikal
                )
                if selected_point_transformation:
                    # Hitung rasio aspek dari gambar asli
                    original_aspect_ratio = anypoint_view_original.shape[1] / anypoint_view_original.shape[0]

                    # Tentukan ukuran untuk mini-map berdasarkan rasio tersebut
                    mini_map_width = target_width // 4  # Sesuaikan ini dengan preferensimu
                    mini_map_height = int(mini_map_width / original_aspect_ratio)

                    # Pastikan mini-map tidak melebihi tinggi canvas yang tersedia
                    if mini_map_height > target_height // 4:
                        mini_map_height = target_height // 4
                        mini_map_width = int(mini_map_height * original_aspect_ratio)

                    # Resize gambar untuk mini-map
                    mini_map = cv2.resize(anypoint_view_original, (mini_map_width, mini_map_height))

                    # Tentukan posisi mini-map dengan margin 1px
                    mini_map_x = target_width - mini_map_width - 1  # 1px margin dari sisi kanan
                    mini_map_y = 1  # 1px margin dari sisi atas

                    # Tempatkan mini-map pada canvas dengan 1px jarak
                    canvas[mini_map_y:mini_map_y + mini_map_height, mini_map_x:mini_map_x + mini_map_width] = mini_map

                self.anypoint_image = canvas

                if pause_view:
                    self.put_icon_pause(canvas, text=self.label_pause_resolution[self.default_view_presentation + 1])
                # Tampilkan canvas
                processed_frame = canvas
                return processed_frame
        else:
            fitting = self.place_with_aspect_ratio(self.current_frame.copy(), temp_canvas_width, temp_canvas_height)
            processed_frame = cv2.resize(fitting, (temp_canvas_width, temp_canvas_height),
                                         interpolation=cv2.INTER_LINEAR)
            return processed_frame

    def save_grid_cell_from_canvas(self, canvas, grid_info, idx, out_path, assume_bgr=True):
        """
        Simpan sel grid ke-idx dari kanvas berdasarkan grid_info.
        Urutan index diasumsikan row-major:
            [0, 1, ..., cols-1]
            [cols, ..., 2*cols-1]
            ...
        """
        rows = int(grid_info["rows"])
        cols = int(grid_info["cols"])
        ew = int(grid_info["each_width"])
        eh = int(grid_info["each_height"])
        sx = int(grid_info.get("start_x", 0))
        sy = int(grid_info.get("start_y", 0))
        views_count = int(grid_info.get("views_count", rows * cols))

        if idx < 0 or idx >= views_count:
            raise ValueError(f"idx {idx} di luar jangkauan (views_count={views_count}).")

        # Hitung baris/kolom (row-major)
        r = idx // cols
        c = idx % cols

        x1 = sx + c * ew
        y1 = sy + r * eh
        x2 = x1 + ew
        y2 = y1 + eh

        # Clamp ke batas kanvas biar aman
        H, W = canvas.shape[:2]
        x1c, y1c = max(0, x1), max(0, y1)
        x2c, y2c = min(W, x2), min(H, y2)
        if x1c >= x2c or y1c >= y2c:
            raise ValueError("ROI di luar kanvas—cek grid_info dan ukuran kanvas.")

        cell = canvas[y1c:y2c, x1c:x2c].copy()

        # Pastikan tipe & channel
        if cell.dtype != np.uint8:
            cell = np.clip(cell, 0, 255).astype(np.uint8)
        # Jika sumbernya RGB (bukan BGR), ubah dulu
        if not assume_bgr and cell.ndim == 3 and cell.shape[2] == 3:
            cell = cv2.cvtColor(cell, cv2.COLOR_RGB2BGR)

        ok = cv2.imwrite(out_path, cell)
        if not ok:
            raise IOError(f"Gagal menyimpan ke {out_path}")
        return out_path

    def anypoint_process_show(self, anypoint_maps, frame):
        # Proses anypoint_maps menggunakan indeks dari anypoint_maps
        remapped_views = []
        anypoint_views = []

        for idx, (map_x, map_y) in enumerate(anypoint_maps[:self.limit_anypoint_show]):
            # Ambil konfigurasi view berdasarkan indeks (menggunakan idx dari anypoint_maps)
            view_config = self.views_config[idx + 1]  # Menggunakan idx untuk mengambil konfigurasi terkait
            rotation_angle = view_config["rotation_angle"]
            selected_point_transformation = view_config["selected_point_transformation"]
            pause_view = view_config["pause_view"]
            show_original_fisheye = view_config["show_original_fisheye"]
            if pause_view:
                frame = self.get_saved_original_pause_view(idx + 1)
            else:
                frame = self.current_frame

            if rotation_angle != 0:
                frame = MoilUtils.rotate_image(frame.copy(), rotation_angle)

            anypoint_frame = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)

            remapped_view = anypoint_frame
            horizontal = view_config.get("horizontal_flip", False)
            vertical = view_config.get("vertical_flip", False)
            # Optional: Flip the remapped view
            if horizontal:
                remapped_view = cv2.flip(remapped_view, 1)  # Flip horizontally
            if vertical:
                remapped_view = cv2.flip(remapped_view, 0)  # Flip vertically

            anypoint_views.append(remapped_view)
            if selected_point_transformation:
                remapped_view = self.perspective_transform(view_config["selected_point_transformation"], remapped_view,
                                                           horizontal, vertical)

            if show_original_fisheye:
                remapped_view = frame
                # Menambahkan remapped_view ke dalam list remapped_views
            remapped_views.append(remapped_view)

        return remapped_views, anypoint_views

    def perspective_transform(self, selected_point, anypoint_frame, flip_horizontal=False, flip_vertical=False):
        points = selected_point
        temp_points = [tuple(pt) for pt in points
                       if isinstance(pt, (list, tuple)) and len(pt) == 2
                       and all(isinstance(x, (int, float)) for x in pt)]

        frame_h, frame_w = anypoint_frame.shape[:2]
        w_label, h_label = 640, 480
        # Scale selected points from label coordinates to original frame coordinates
        scale_x = frame_w / w_label
        scale_y = frame_h / h_label
        src_points = np.array([[x * scale_x, y * scale_y] for x, y in temp_points], dtype=np.float32)
        # ==== Koreksi titik agar sesuai dengan flip pada anypoint_frame ====
        if flip_horizontal:
            # Jika frame sudah di-flip horizontal, maka titik ikut dipantulkan horizontal
            src_points[:, 0] = frame_w - src_points[:, 0]
        if flip_vertical:
            # Jika frame sudah di-flip vertical, maka titik ikut dipantulkan vertical
            src_points[:, 1] = frame_h - src_points[:, 1]
        # ===================================================================
        # Hitung panjang sisi antara titik sumber untuk mempertahankan rasio aspek
        width_top = np.linalg.norm(src_points[0] - src_points[1])
        width_bottom = np.linalg.norm(src_points[3] - src_points[2])
        max_width = max(int(width_top), int(width_bottom))

        height_left = np.linalg.norm(src_points[0] - src_points[3])
        height_right = np.linalg.norm(src_points[1] - src_points[2])
        max_height = max(int(height_left), int(height_right))

        # Tentukan dst_points berdasarkan ukuran output dengan rasio yang sesuai
        dst_points = np.array([
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1]
        ], dtype=np.float32)

        # Hitung matriks transformasi perspektif
        matrix = cv2.getPerspectiveTransform(src_points, dst_points)

        # Warp perspektif dengan ukuran output yang sudah disesuaikan
        warped = cv2.warpPerspective(anypoint_frame, matrix, (max_width, max_height), borderValue=(0, 0, 0))
        if flip_horizontal and flip_vertical:
            warped = cv2.flip(warped, -1)  # Flip horizontal dan vertical sekaligus
        elif flip_horizontal:
            warped = cv2.flip(warped, 1)  # Flip horizontal
        elif flip_vertical:
            warped = cv2.flip(warped, 0)
        return warped

    def update_json_label_settings(self, index, label=None, font_size=None, position=None):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = self.get_cache_dir_for_frame()
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

            # Pastikan indeks yang diberikan valid
            if 0 <= index < len(config_data[self.placement_camera]["views_config"]):
                config_data[self.placement_camera]["views_config"][index]["label"][0] = label
                config_data[self.placement_camera]["views_config"][index]["label"][1] = font_size
                config_data[self.placement_camera]["views_config"][index]["label"][2] = position
                with open(cache_file, "w") as file:
                    json.dump(config_data, file, indent=4)

                self.reload_views_config()

            else:
                logger.error(f"Error: Index {index} out of range.")

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def put_text(self, idx, canvas, x_start=0, y_start=0, each_width=0, each_height=0):
        label = self.views_config[idx + 1]["label"][0]
        font_size = self.views_config[idx + 1]["label"][1]
        position = self.views_config[idx + 1]["label"][2]
        if label is None or label == "" or label == " ":
            label = f"V I E W   {idx + 1}"
        else:
            label = " ".join(label)
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_size_convert = round(font_size / 30, 2)
        if font_size is not None:
            font_scale = font_size_convert
        else:
            font_scale = 0.6
        font_thickness = 2
        text_color = (255, 255, 255)

        (text_width, text_height), baseline = cv2.getTextSize(label, font, font_scale, font_thickness)

        if position == "Center":
            x_start = x_start + (each_width - text_width) // 2
            y_start = y_start + (each_height + text_height) // 2
        elif position == "Top":
            x_start = x_start + (each_width - text_width) // 2
            y_start = y_start + text_height + 20
        elif position == "Top Right":
            x_start = x_start + each_width - text_width - 20
            y_start = y_start + text_height + 20
        elif position == "Top Left":
            x_start = x_start + 20
            y_start = y_start + text_height + 20
        elif position == "Bottom":
            x_start = x_start + (each_width - text_width) // 2
            y_start = y_start + each_height - 20
        elif position == "Bottom Left":
            x_start = x_start + 20
            y_start = y_start + each_height - 20
        elif position == "Bottom Right":
            x_start = x_start + each_width - text_width - 50
            y_start = y_start + each_height - 20

        def draw_rounded_rectangle(img, top_left, bottom_right, radius, color, thickness):
            x1, y1 = top_left
            x2, y2 = bottom_right

            # Draw four circles at corners
            cv2.circle(img, (x1 + radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y1 + radius), radius, color, -1)
            cv2.circle(img, (x1 + radius, y2 - radius), radius, color, -1)
            cv2.circle(img, (x2 - radius, y2 - radius), radius, color, -1)

            # Draw four rectangles to fill the edges
            cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
            cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)

        padding = 10  # Padding around the text
        corner_radius = 10  # Radius for rounded corners
        background_color = (181, 191, 0)  # Black background

        # Coordinates for the background rectangle (with padding)
        background_top_left = (x_start - padding, y_start - text_height - padding)
        background_bottom_right = (x_start + text_width + padding, y_start + padding)

        # Draw the rounded rectangle as the background
        draw_rounded_rectangle(canvas, background_top_left, background_bottom_right, corner_radius, background_color,
                               -1)

        # Add the text on the canvas
        cv2.putText(canvas, label, (x_start, y_start), font, font_scale, text_color, font_thickness)

    def change_default_view_presentation(self, index):
        self.default_view_presentation = index
        self.cache_model.update_cache(cache_path=self.cache_file, index_default_view_presentation_mode=index)

    def get_default_view_presentation(self):
        return self.default_view_presentation

    def get_cache_dir_for_frame(self):
        """Mendapatkan direktori cache berdasarkan tipe path yang dipilih."""
        if self.choose_path_frame == "media":
            self.file_extension = os.path.splitext(self.device)[1].lower()
            if self.file_extension in ['.jpg', '.jpeg', '.png', '.bmp', '.gif']:
                cache_dir = os.path.join(get_cache_dir(), "cache/media/image")
            elif self.file_extension in ['.mp4', '.avi', '.mov', '.mkv', '.webm']:
                cache_dir = os.path.join(get_cache_dir(), "cache/media/video")
        elif self.choose_path_frame == "camera":
            cache_dir = os.path.join(get_cache_dir(), "cache/camera")
        elif self.choose_path_frame == "camUrl":
            cache_dir = os.path.join(get_cache_dir(), "cache/cameraUrl")
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
        return cache_dir

    def change_anypoint_on_top(self, value):
        self.anypoint_on_top = value
        self.cache_model.update_cache(cache_path=self.cache_file, anypoint_on_top=value)
        self.view_parameters_dirty = True
        logger.info(f"Anypoint on Top set to: {self.anypoint_on_top}")
