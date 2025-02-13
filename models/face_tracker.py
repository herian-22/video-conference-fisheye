import time

from models.DataProcessorThread import DataProcessorThread


class FaceTracker:
    def __init__(self, model_path, moildev, worker=None):
        self.worker = worker
        self.moildev = moildev
        self.coords_with_index = {}
        self.last_check_time = time.time()

        self.limit = self.worker.limit_anypoint_show
        self.data_processor = DataProcessorThread(model_path, moildev, FaceTracker)
        self.data_processor.data_updated.connect(self.update_coordinates)  # Sambungkan sinyal
        self.data_processor.start()

    def is_duplicate(self, x, y, threshold_min=-2000, threshold_max=2000):
        """
        Memeriksa apakah koordinat sudah ada sebelumnya dengan batas threshold.
        """
        for index, (prev_x, prev_y, _) in self.coords_with_index.items():
            if (threshold_min <= (x - prev_x) <= threshold_max) and (threshold_min <= (y - prev_y) <= threshold_max):
                print(f"(x - prev_x) = {(x - prev_x)} | (y - prev_y) = {(y - prev_y)}")
                return index
        return None

    def cleanup_old_data(self, timeout=5):
        """
        Hapus data yang tidak diperbarui selama waktu tertentu dan batasi jumlah data sesuai dengan self.limit.
        """
        current_time = time.time()
        keys_to_remove = []

        # Cari data yang sudah melebihi batas waktu
        for index, (_, _, timestamp) in self.coords_with_index.items():
            if current_time - timestamp > timeout:
                keys_to_remove.append(index)

        # Hapus data lama berdasarkan timeout
        for key in keys_to_remove:
            del self.coords_with_index[key]

        # Urutkan ulang data yang tersisa
        updated_coords = {}
        for new_index, (old_index, (x, y, timestamp)) in enumerate(self.coords_with_index.items(), start=1):
            updated_coords[new_index] = (x, y, timestamp)

        self.coords_with_index = updated_coords

        # Batasi jumlah data sesuai dengan self.limit
        print(f"Limit={self.limit}")
        if len(self.coords_with_index) > self.limit:
            excess_keys = sorted(self.coords_with_index.keys())[:len(self.coords_with_index) - self.limit]
            for key in excess_keys:
                del self.coords_with_index[key]

        # Urutkan kembali setelah pembatasan
        updated_coords = {}
        for new_index, (old_index, (x, y, timestamp)) in enumerate(self.coords_with_index.items(), start=1):
            updated_coords[new_index] = (x, y, timestamp)

        self.coords_with_index = updated_coords

    def process_frame(self, frame):
        """
        Kirim frame ke DataProcessorThread.
        """
        self.data_processor.process_frame(frame)

    def update_coordinates(self, processed_data):
        """
        Perbarui data setelah diproses di latar belakang.
        """
        current_time = time.time()
        for data in processed_data:
            midpoint_x = data['midpoint_x']
            midpoint_y = data['midpoint_y']
            box_width = data['box_width']
            box_height = data['box_height']

            # Periksa apakah koordinat sudah ada
            # Print the duplicate_index to verify its value
            duplicate_index = self.is_duplicate(midpoint_x, midpoint_y)
            if duplicate_index is None:
                new_index = len(self.coords_with_index) + 1
                self.coords_with_index[new_index] = (midpoint_x, midpoint_y, current_time)
                alpha, beta = self.moildev.get_alpha_beta(midpoint_x, midpoint_y)
                zoom = self.calculate_zoom(box_width, box_height)
                self.worker.update_json_and_generate_map(new_index, alpha, beta, zoom)
                print(f"New Coordinates: Index={new_index}, ({midpoint_x}, {midpoint_y}) -> Alpha: {alpha}, Beta: {beta}, Zoom: {zoom}")
            else:
                x, y, _ = self.coords_with_index[duplicate_index]
                self.coords_with_index[duplicate_index] = (x, y, current_time)
                print(f"Duplicate Coordinates Found at Index={duplicate_index} -> Timestamp Updated.")

        # Bersihkan data lama dan batasi jumlah data
        self.cleanup_old_data()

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
