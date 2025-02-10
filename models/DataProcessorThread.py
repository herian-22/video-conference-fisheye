
import time
from PySide6.QtCore import QThread, Signal
import cv2
from ultralytics import YOLO


class DataProcessorThread(QThread):
    data_updated = Signal(object)  # Signal untuk mengirim hasil data kembali ke thread utama

    def __init__(self, model_path, moildev):
        super().__init__()
        self.model = YOLO(model_path)
        self.moildev = moildev
        self.running = True

    def process_data(self, frame, original_width, original_height):
        """
        Proses data di latar belakang.
        """
        resized_width, resized_height = 640, 360
        resized_frame = cv2.resize(frame, (resized_width, resized_height))

        # Hitung scaling factor
        scale_x = original_width / resized_width
        scale_y = original_height / resized_height

        # Deteksi wajah menggunakan YOLO
        results = self.model(resized_frame, conf=0.4)

        processed_data = []
        for result in results[0].boxes:
            x1, y1, x2, y2 = map(int, result.xyxy[0])
            # Konversi ke koordinat asli
            x1_original = int(x1 * scale_x)
            y1_original = int(y1 * scale_y)
            x2_original = int(x2 * scale_x)
            y2_original = int(y2 * scale_y)

            midpoint_x = (x1_original + x2_original) // 2
            midpoint_y = (y1_original + y2_original) // 2
            box_width = x2_original - x1_original
            box_height = y2_original - y1_original

            alpha, beta = self.moildev.get_alpha_beta(midpoint_x, midpoint_y)
            zoom = self.calculate_zoom(box_width, box_height)

            processed_data.append({
                'midpoint_x': midpoint_x,
                'midpoint_y': midpoint_y,
                'alpha': alpha,
                'beta': beta,
                'zoom': zoom
            })

        return processed_data

    def calculate_zoom(self, box_width, box_height, min_zoom=6, max_zoom=15):
        """
        Menghitung nilai zoom berdasarkan ukuran bounding box.
        """
        box_area = box_width * box_height

        # Area threshold untuk ukuran box
        max_area = 10000  # Area maksimum (ukuran box besar)
        min_area = 2000  # Area minimum (ukuran box kecil)

        # Perhitungan skala (semakin besar box, semakin kecil zoom)
        zoom = min_zoom + ((box_area - min_area) / (max_area - min_area)) * (max_zoom - min_zoom)

        # Pastikan nilai zoom berada dalam rentang yang valid
        return max(min_zoom, min(max_zoom, zoom))

    def run(self):
        """
        Loop untuk memproses data.
        """
        while self.running:
            time.sleep(0.01)  # Hindari konsumsi CPU berlebih

    def process_frame(self, frame):
        """
        Panggilan dari thread utama untuk memproses frame.
        """
        original_height, original_width = frame.shape[:2]
        processed_data = self.process_data(frame, original_width, original_height)
        self.data_updated.emit(processed_data)  # Kirim hasil kembali ke thread utama

    def stop(self):
        """
        Hentikan thread.
        """
        self.running = False
        self.quit()
        self.wait()