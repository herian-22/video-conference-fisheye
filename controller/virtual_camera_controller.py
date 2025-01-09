import time

import numpy as np
from PySide6.QtCore import QThread, Signal
import cv2
import pyvirtualcam
from PySide6.QtGui import QPixmap, QImage
from pyvirtualcam import PixelFormat
# from ultralytics import YOLO
from util.moildev import Moildev
class VirtualCameraWorker(QThread):
    frame_processed = Signal(QPixmap)  # Signal to update the main window with frames
    error_signal = Signal(str)  # Signal to handle errors

    def __init__(self, camera_parameter, camera_token, device, view, parent=None):
        super().__init__(parent)
        self.camera_parameter = camera_parameter
        self.camera_token = camera_token
        self.device = device
        self.running = True
        self.view_mode = view
        self.moildev = Moildev.Moildev("E:/Perseverence/video-conference-using-fisheye/util/syue_7730v1_7_2592x1944_yuanman_Andy_20231031.json")
        # Initialize view parameters
        self.map_x, self.map_y = None, None
        self.WIDTH, self.HEIGHT = 640, 480
        self.PROCESSED_WIDTH, self.PROCESSED_HEIGHT = 640, 480
        self.view_parameters_dirty = True
    def run(self):
        try:
            video_path = int(self.device)
            cap = cv2.VideoCapture(video_path, cv2.CAP_DSHOW)
            if not cap.isOpened():
                self.error_signal.emit(f"Error: Unable to open video device '{video_path}'.")
                return

            imageWidth, imageHeight = 2592, 1944
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, imageWidth)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, imageHeight)
            fourcc = cv2.VideoWriter_fourcc(*'MJPG')
            cap.set(cv2.CAP_PROP_FOURCC, fourcc)

            # map_x, map_y, WIDTH, HEIGHT, PROCESSED_WIDTH, PROCESSED_HEIGHT = self.get_view_parameters()


            with pyvirtualcam.Camera(width= self.WIDTH, height= self.HEIGHT, fps=30, fmt=PixelFormat.BGR) as cam:
                while self.running and cap.isOpened():
                    if self.view_parameters_dirty:
                        self.refresh_view_parameters()
                    # time_start = time.time()
                    ret, frame = cap.read()
                    if not ret:
                        self.error_signal.emit("End of video file or error reading the frame.")
                        break

                    if self.map_x is not None and self.map_y is not None:
                        # Apply the mapping
                        processed_frame = cv2.remap(frame,  self.map_x,  self.map_y, interpolation=cv2.INTER_LINEAR)
                        if self.view_mode == "panorama":
                            processed_frame = cv2.resize(processed_frame, ( self.PROCESSED_WIDTH,  self.PROCESSED_HEIGHT),
                                                         interpolation=cv2.INTER_LINEAR)
                            # Calculate aspect ratio
                            original_height, original_width = processed_frame.shape[:2]
                            scale = min(self.WIDTH / original_width, self.HEIGHT / original_height)

                            # Calculate new dimensions
                            new_width = int(original_width * scale)
                            new_height = int(original_height * scale)

                            # Resize the frame to the new dimensions
                            resized_frame = cv2.resize(processed_frame, (new_width, new_height),
                                                       interpolation=cv2.INTER_LINEAR)

                            # Create a black canvas to fit the target dimensions
                            fitted_frame = np.zeros((self.HEIGHT, self.WIDTH, 3), dtype=np.uint8)

                            # Calculate offsets to center the resized frame
                            y_offset = (self.HEIGHT - new_height) // 2
                            x_offset = (self.WIDTH - new_width) // 2

                            # Place the resized frame onto the canvas
                            fitted_frame[y_offset:y_offset + new_height, x_offset:x_offset + new_width] = resized_frame

                            processed_frame = fitted_frame  # Update the processed frame with the padded result

                        elif self.view_mode == "anypoint":
                            processed_frame = cv2.resize(processed_frame, (self.WIDTH, self.HEIGHT),
                                                         interpolation=cv2.INTER_LINEAR)
                        else:
                            processed_frame = cv2.resize(processed_frame, ( self.WIDTH,  self.HEIGHT),
                                                         interpolation=cv2.INTER_LINEAR)
                    else:
                        processed_frame = cv2.resize(frame, (self.WIDTH,  self.HEIGHT),
                                                     interpolation=cv2.INTER_LINEAR)

                    cam.send(processed_frame)
                    cam.sleep_until_next_frame()

                    # Convert frame to QPixmap for QLabel
                    rgb_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                    height, width, channel = rgb_frame.shape
                    bytes_per_line = channel * width
                    qimage = QImage(rgb_frame.data, width, height, bytes_per_line, QImage.Format_RGB888)
                    pixmap = QPixmap.fromImage(qimage)

                    # Emit the processed frame to the main thread
                    self.frame_processed.emit(pixmap)

                    # Log processing time for the frame
                    # print(f"Frame processing time: {time.time() - time_start:.3f}s")

            cap.release()
        except Exception as e:
            self.error_signal.emit(str(e))

    def stop(self):
        self.running = False
        self.quit()
        self.wait()

    def refresh_view_parameters(self):
        """Refresh mapping and dimensions based on the current view mode."""
        if self.view_mode == "panorama":
            self.map_x, self.map_y = self.moildev.maps_panorama_car(110, 0, 160)
            self.WIDTH, self.HEIGHT = 640, 480
            self.PROCESSED_WIDTH, self.PROCESSED_HEIGHT = self.WIDTH * 2, self.HEIGHT
            print("Refreshed to panorama view parameters.")
        elif self.view_mode == "anypoint":
            self.map_x, self.map_y = self.moildev.maps_anypoint_mode1(0, 180, 4)
            self.WIDTH, self.HEIGHT = 640, 480
            self.PROCESSED_WIDTH, self.PROCESSED_HEIGHT = self.WIDTH, self.HEIGHT
            print("Refreshed to anypoint view parameters.")
        elif self.view_mode is None:
            self.map_x, self.map_y = None, None
            self.WIDTH, self.HEIGHT = 640, 480
            self.PROCESSED_WIDTH, self.PROCESSED_HEIGHT = self.WIDTH, self.HEIGHT
            print("Refreshed to default view parameters (None).")
        else:
            raise ValueError(f"Invalid view type: {self.view_mode}")

        self.view_parameters_dirty = False  # Reset the flag

    def set_view_mode(self, view_mode):
        """Update the view mode dynamically and mark parameters for refresh."""
        if view_mode not in ["panorama", "anypoint", None]:
            raise ValueError(f"Invalid view mode: {view_mode}")
        self.view_mode = view_mode
        self.view_parameters_dirty = True  # Mark parameters for refresh
        print(f"View mode set to: {self.view_mode}")