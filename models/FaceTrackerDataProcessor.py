import time
from PySide6.QtCore import QThread, Signal
import cv2
import logging
from config import resource_path
logger = logging.getLogger(__name__)


class FaceTrackerDataProcessor(QThread):
    data_updated = Signal(object)  # Signal to send results back to main thread

    def __init__(self, moildev, worker):
        super().__init__()
        self.importlibrary = True
        self.moildev = moildev
        self.worker = worker
        self.coords_with_index = {}
        self.last_check_time = time.time()
        self.limit = None
        self.frame = None
        self.running = False  # Initially, set the thread to not running
        self.model = None

    def start_processing(self):
        """Start processing the data"""
        if not self.running:
            self.running = True
            self.start()  # Start the QThread
            logger.info("thread start face")

    def stop_processing(self):
        """Stop processing and terminate the thread"""
        self.running = False
        self.quit()  # Quit the QThread
        self.wait()  # Wait for the thread to finish

    def is_duplicate(self, x, y, threshold_min=-100, threshold_max=100):
        """
        Check if coordinates already exist within the threshold range.
        """
        for index, (prev_x, prev_y, _) in self.coords_with_index.items():
            if (threshold_min <= (x - prev_x) <= threshold_max) and (threshold_min <= (y - prev_y) <= threshold_max):
                return index
        return None

    def get_empty_index(self):
        """
        Get the first empty index from coords_with_index.
        """
        views_config = self.worker.views_config
        # Loop through all the keys and check for missing indices
        for i in range(1, self.worker.limit_anypoint_show + 1):  # Check until the next possible index
            if i not in self.coords_with_index:
                if not views_config[i]["lock_ai_tracking"] and not views_config[i]["pause_view"]:
                    return i
        # If no empty index
        for i in range(1, self.worker.limit_anypoint_show + 1):
            if not views_config[i]["lock_ai_tracking"] and not views_config[i]["pause_view"]:
                return i

        return None

    def cleanup_old_data(self, timeout=2):
        """
        Remove data that hasn't been updated for a specific timeout.
        """
        current_time = time.time()
        keys_to_remove = []

        for index, (_, _, timestamp) in self.coords_with_index.items():
            if current_time - timestamp > timeout:
                keys_to_remove.append(index)

        # Remove old data
        for key in keys_to_remove:
            del self.coords_with_index[key]

        if len(self.coords_with_index) > self.worker.limit_anypoint_show:
            excess_keys = sorted(self.coords_with_index.keys())[:len(self.coords_with_index) - self.worker.limit_anypoint_show]
            for key in excess_keys:
                del self.coords_with_index[key]

    def process_data(self, frame, original_width, original_height):
        """
        Process data in the background.
        """
        resized_width, resized_height = 200, 200
        resized_frame = cv2.resize(frame, (resized_width, resized_height))

        # Calculate scaling factor
        scale_x = original_width / resized_width
        scale_y = original_height / resized_height

        # Detect objects using YOLO
        results = self.model(resized_frame, conf=0.7, max_det=self.worker.limit_anypoint_show)

        processed_data = []
        for result in results[0].boxes:
            x1, y1, x2, y2 = map(int, result.xyxy[0])
            # Convert to original coordinates
            x1_original = int(x1 * scale_x)
            y1_original = int(y1 * scale_y)
            x2_original = int(x2 * scale_x)
            y2_original = int(y2 * scale_y)

            midpoint_x = (x1_original + x2_original) // 2
            midpoint_y = (y1_original + y2_original) // 2
            box_width = x2_original - x1_original
            box_height = y2_original - y1_original

            processed_data.append({
                'midpoint_x': midpoint_x,
                'midpoint_y': midpoint_y,
                'box_width': box_width,
                'box_height': box_height,
            })

        return processed_data

    def update_coordinates(self, processed_data):
        """
        Update coordinates after background processing.
        """
        current_time = time.time()
        for data in processed_data:
            midpoint_x = data['midpoint_x']
            midpoint_y = data['midpoint_y']
            box_width = data['box_width']
            box_height = data['box_height']

            # Check if coordinates are duplicates
            duplicate_index = self.is_duplicate(midpoint_x, midpoint_y)
            if duplicate_index is None:
                # Find the first empty index in coords_with_index
                new_index = self.get_empty_index()
                if new_index is not None:
                    self.coords_with_index[new_index] = (midpoint_x, midpoint_y, current_time)
                    alpha, beta = self.moildev.get_alpha_beta(midpoint_x, midpoint_y)
                    zoom = self.calculate_zoom(box_width, box_height)
                    self.worker.update_json_and_generate_map(new_index, alpha, beta, zoom)
            else:
                x, y, _ = self.coords_with_index[duplicate_index]
                self.coords_with_index[duplicate_index] = (x, y, current_time)

        self.cleanup_old_data()

    def calculate_zoom(self, box_width, box_height, min_zoom=6, max_zoom=15):
        """
        Calculate zoom value based on bounding box size as a percentage of the original frame size.
        Zoom value decreases as the bounding box increases.
        """
        # Hitung persentase area bounding box terhadap frame asli
        box_area = box_width * box_height
        frame_area = 640 * 640  # Misalnya, ukuran frame adalah 200x200

        # Persentase area bounding box terhadap area frame
        box_percentage = box_area / frame_area

        # Tentukan batas area untuk perhitungan zoom (misalnya antara 0.05% dan 80% dari area frame)
        min_percentage = 0.05  # Persentase minimum (contoh: 5% dari area frame)
        max_percentage = 0.8  # Persentase maksimum (contoh: 80% dari area frame)

        # Perhitungan zoom berdasarkan persentase area
        zoom = max_zoom - ((box_percentage - min_percentage) / (max_percentage - min_percentage)) * (
                    max_zoom - min_zoom)

        # Pastikan zoom berada di antara min_zoom dan max_zoom
        return max(min_zoom, min(max_zoom, zoom))

    def run(self):
        """
        Loop to process data in the background.
        """
        while self.running:
            if self.importlibrary:
                from ultralytics import YOLO
                self.model = YOLO(resource_path('models/util/yolo-custom.pt'))
                self.importlibrary = False
            self.process_frame(self.worker.current_frame)

    def stop(self):
        """
        Stop the thread.
        """
        self.coords_with_index = {}
        self.running = False
        self.quit()
        self.wait()

    def process_frame(self, frame):
        """
        Call from the main thread to process a frame.
        """
        original_height, original_width = frame.shape[:2]
        processed_data = self.process_data(frame, original_width, original_height)
        self.update_coordinates(processed_data)
