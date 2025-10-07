import cv2
import torch
import numpy as np
from deep_sort_realtime.deepsort_tracker import DeepSort
from ultralytics import YOLO


# Fungsi untuk memuat model YOLO dan DeepSORT
def load_models():
    """Memuat model YOLOv8 dan menginisialisasi DeepSORT."""
    yolo_model = YOLO('models/util/yolo-custom.pt')
    deepsort = DeepSort()
    return yolo_model, deepsort


# Fungsi untuk memproses video dan pelacakan objek
def process_video(video_path):
    """Memproses video, mendeteksi, dan melacak objek menggunakan YOLO dan DeepSORT."""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Error: Could not open video.")
        return

    yolo_model, deepsort = load_models()
    last_positions = {}

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # Simpan dimensi frame asli untuk penskalaan
        original_h, original_w = frame.shape[:2]
        # Menggunakan resolusi yang lebih kecil untuk efisiensi
        resized_width, resized_height = int(original_w / 2), int(original_h / 2)

        frame = cv2.resize(frame, (resized_width, resized_height))

        # Deteksi objek dengan YOLOv8
        results = yolo_model(frame, conf=0.85)

        # Siapkan daftar deteksi untuk DeepSORT
        detections = []
        if results and len(results) > 0:
            for box in results[0].boxes:
                # Ambil koordinat bounding box dalam format xyxy
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                # Konversi ke format xywh (dibutuhkan oleh DeepSORT)
                w = x2 - x1
                h = y2 - y1
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                # Tambahkan deteksi ke daftar
                detections.append(([x1, y1, w, h], confidence, class_id))

        # Lakukan pelacakan dengan DeepSORT
        tracks = deepsort.update_tracks(detections, frame=frame)

        # Buat dictionary baru untuk menyimpan posisi dari ID yang terdeteksi di frame ini
        current_positions = {}

        # Gambar hasil pelacakan pada frame
        for track in tracks:
            # Hanya tampilkan objek yang terkonfirmasi (sedang terdeteksi)
            if not track.is_confirmed():
                continue

            track_id = track.track_id
            bbox = track.to_ltrb().astype(int)
            x1, y1, x2, y2 = bbox

            # Hitung pusat bounding box saat ini
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            current_position = (center_x, center_y)

            # Simpan posisi saat ini untuk perbandingan di frame berikutnya
            current_positions[track_id] = current_position

            # (Opsional) Logika untuk mendeteksi pergerakan
            if track_id in last_positions:
                prev_position = last_positions[track_id]
                distance = np.sqrt(
                    (current_position[0] - prev_position[0]) ** 2 + (current_position[1] - prev_position[1]) ** 2)
                if distance > 5:
                    cv2.putText(frame, "Bergerak", (x1, y1 - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            # Gambar bounding box dan ID
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"ID: {track_id}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Perbarui last_positions dengan posisi dari frame saat ini
        last_positions = current_positions

        # Tampilkan frame yang sudah diproses
        cv2.imshow("Tracking", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


# Uji dengan file video MP4
# video_path = "../../Downloads/recorded_video_Original_FisheyeView_20250114_142133.avi"
video_path = "../../Downloads/20250922 ai_tracking_material.mkv"
process_video(video_path)

