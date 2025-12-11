import cv2
import sys
import time
import numpy as np
from ultralytics import YOLO
from src.models.util.moildev import Moildev
from src.models.util.sort import Sort   # <-- pakai SORT biasa


class MainApp:
    def __init__(self):
        # ==== Moildev / kamera fisheye ====
        self.moildev = Moildev.Moildev('camera_parameters.json', "syue_7730v1_2")

        self.imageWidth = self.moildev.image_width
        self.imageHeight = self.moildev.image_height

        self.map_x, self.map_y = None, None
        self.placement_camera = "UP"

        self.generate_pano_image()

        # ==== YOLO model ====
        self.yolo_model = YOLO('pano-face.pt')

        # frame counter
        self.frame_idx = 0

        # ==== SORT tracker ====
        # param bisa kamu tweak: max_age, min_hits, iou_threshold
        self.tracker = Sort(
            max_age=3,
            min_hits=2,
            iou_threshold=0.1
        )

    def generate_pano_image(self):
        ori_map_x, ori_map_y = self.moildev.maps_panorama_car(110, 0, 160)
        is_panorama = True
        self.map_x, self.map_y = self.resize_maps(ori_map_x, ori_map_y, is_panorama)

    def resize_maps(self, map_x, map_y, is_panorama=False):
        """Resize the remap maps to the desired output dimensions."""
        width, height = 1280, 960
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

    def open_simple_camera(self, device=0):
        # ==== buka kamera ====
        if sys.platform.startswith('win'):
            cap = cv2.VideoCapture(device, cv2.CAP_DSHOW)
        elif sys.platform.startswith('linux'):
            cap = cv2.VideoCapture(device, cv2.CAP_V4L2)
        else:
            cap = cv2.VideoCapture(device)

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.imageWidth)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.imageHeight)

        fourcc = cv2.VideoWriter_fourcc(*'MJPG')
        cap.set(cv2.CAP_PROP_FOURCC, fourcc)

        if not cap.isOpened():
            print("Gagal membuka kamera")
            return

        while True:
            loop_start = time.time()

            ret, frame = cap.read()
            if not ret:
                print("Gagal membaca frame")
                break

            self.frame_idx += 1

            # ==== FISHEYE -> PANORAMA ====
            pano_view = cv2.remap(frame, self.map_x, self.map_y, interpolation=cv2.INTER_LINEAR)

            remapped_view = cv2.resize(
                pano_view,
                (pano_view.shape[1] * 2, pano_view.shape[0]),
                interpolation=cv2.INTER_LINEAR
            )

            scale = 0.5
            new_w = int(remapped_view.shape[1] * scale)
            new_h = int(remapped_view.shape[0] * scale)

            remapped_view = cv2.resize(
                remapped_view,
                (new_w, new_h),
                interpolation=cv2.INTER_LINEAR
            )

            im_det = remapped_view.copy()

            # ============ YOLO SETIAP FRAME ============
            results = self.yolo_model(remapped_view, conf=0.5, verbose=False)
            r = results[0]
            names = r.names  # dict: {0: 'face', ...}

            # detections untuk SORT: Nx5 [x1,y1,x2,y2,score]
            det_list = []

            if r.boxes is not None and len(r.boxes) > 0:
                for box in r.boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    conf = float(box.conf[0].cpu().numpy())
                    cls_id = int(box.cls[0].cpu().numpy())
                    label = names.get(cls_id, str(cls_id))

                    # kalau model punya banyak kelas, filter hanya 'face'
                    if label != "face":
                        continue

                    det_list.append([x1, y1, x2, y2, conf])

            if len(det_list) > 0:
                detections = np.array(det_list, dtype=np.float32)
            else:
                detections = np.empty((0, 5), dtype=np.float32)

            # ============ SORT UPDATE ============
            # output: Nx5 [x1,y1,x2,y2,track_id]
            tracks = self.tracker.update(detections)

            for trk in tracks:
                x1, y1, x2, y2, track_id = trk
                x1i, y1i, x2i, y2i = int(x1), int(y1), int(x2), int(y2)
                track_id = int(track_id)

                # center
                cx = (x1 + x2) / 2.0
                cy = (y1 + y2) / 2.0

                # gambar bbox + ID
                cv2.rectangle(im_det, (x1i, y1i), (x2i, y2i), (0, 255, 0), 2)
                cv2.circle(im_det, (int(cx), int(cy)), 3, (0, 0, 255), -1)

                text = f"ID {track_id}"
                (tw, th), baseline = cv2.getTextSize(
                    text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
                )
                cv2.rectangle(
                    im_det,
                    (x1i, y1i - th - baseline),
                    (x1i + tw, y1i),
                    (0, 255, 0),
                    -1
                )
                cv2.putText(
                    im_det,
                    text,
                    (x1i, y1i - baseline),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 0),
                    1
                )

                # print(f"Frame {self.frame_idx} | Track ID {track_id}: center=({cx:.1f},{cy:.1f})")

            # ============ FPS ============
            loop_end = time.time()
            dt = loop_end - loop_start
            fps = 1.0 / dt if dt > 0 else 0.0
            fps_text = f"FPS: {fps:.2f}"

            cv2.putText(
                im_det,
                fps_text,
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

            cv2.imshow("Moildev + YOLO Face + SORT / 1 Frame", im_det)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()


app = MainApp()
app.open_simple_camera(1)
