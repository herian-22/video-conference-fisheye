import os
import cv2
import platform
import logging
logger = logging.getLogger(__name__)

# OS specific imports
if platform.system() == 'Windows':
    from pygrabber.dshow_graph import FilterGraph
elif platform.system() == 'Darwin':  # MacOS
    import AVFoundation


class DialogMediaModel:
    def __init__(self):
        self.path_file = os.path.dirname(os.path.realpath(__file__))
        self.available_cameras = []  # To store detected cameras
        self._detected = False  # Detect cameras during initialization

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
        else:
            logger.info(f"OS '{system_platform}' not supported for camera detection.")

        self._detected = True

    def _detect_cameras_windows(self):
        """Detect cameras on Windows using pygrabber."""
        logger.info("Detecting cameras on Windows...")
        graph = FilterGraph()
        camera_list = graph.get_input_devices()  # Get camera names from pygrabber

        for index, camera_name in enumerate(camera_list):
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)  # Use DirectShow backend
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    self.available_cameras.append((index, camera_name))
                    logger.info(f"Camera {index}: {camera_name}")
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
