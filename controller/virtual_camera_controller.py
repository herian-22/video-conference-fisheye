import time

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

    def __init__(self, camera_parameter, camera_token, device, parent=None):
        super().__init__(parent)
        self.camera_parameter = camera_parameter
        self.camera_token = camera_token
        self.device = device
        self.running = True

    def run(self):
        try:
            video_path = int(self.device)
            cap = cv2.VideoCapture(video_path, cv2.CAP_DSHOW)
            if not cap.isOpened():
                self.error_signal.emit(f"Error: Unable to open video device '{video_path}'.")
                return

            moildev = Moildev.Moildev("E:/Perseverence/video-conference-using-fisheye/util/syue_7730v1_7_2592x1944_yuanman_Andy_20231031.json")
            # map_x, map_y = moildev.maps_panorama_car(180, 80, 180)
            map_x, map_y = moildev.maps_panorama_car(110, 0, 160)
            # Set frame dimensions for the video
            imageWidth, imageHeight = 2592, 1944
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, imageWidth)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, imageHeight)
            fourcc = cv2.VideoWriter_fourcc(*'MJPG')
            cap.set(cv2.CAP_PROP_FOURCC, fourcc)

            WIDTH, HEIGHT = 640, 480
            PROCESSED_WIDTH, PROCESSED_HEIGHT = WIDTH * 2, HEIGHT

            with pyvirtualcam.Camera(width=WIDTH, height=HEIGHT, fps=30, fmt=PixelFormat.BGR) as cam:
                while self.running and cap.isOpened():

                    time_start = time.time()
                    ret, frame = cap.read()
                    if not ret:
                        self.error_signal.emit("End of video file or error reading the frame.")
                        break

                    frame = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)
                    processed_frame = cv2.resize(frame, (PROCESSED_WIDTH, PROCESSED_HEIGHT), interpolation=cv2.INTER_LINEAR)
                    start_x = (PROCESSED_WIDTH - WIDTH) // 2
                    cropped_frame = processed_frame[:, start_x:start_x + WIDTH]

                    cam.send(cropped_frame)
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
                    print(f"Frame processing time: {time.time() - time_start:.3f}s")

            cap.release()
        except Exception as e:
            self.error_signal.emit(str(e))

    def stop(self):
        self.running = False
        self.quit()
        self.wait()
