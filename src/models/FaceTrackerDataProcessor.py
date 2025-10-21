import time
from PySide6.QtCore import QThread, Signal
import cv2
import logging
from math import sqrt
from src.models.config import resource_path
from collections import defaultdict  # Tambahan untuk struktur data yang lebih rapi

logger = logging.getLogger(__name__)


class FaceTrackerDataProcessor(QThread):
    # Signal opsional untuk kirim info ke UI/main thread
    data_updated = Signal(object)
    # Signal baru
    index_moving = Signal(int)  # index view mulai bergerak
    index_stopped = Signal(int)  # index view berhenti ≥ static_timeout

    def __init__(self, moildev, worker):
        super().__init__()
        # dependensi eksternal
        self.importlibrary = True
        self.model = None

        # referensi eksternal
        self.moildev = moildev
        self.worker = worker  # harus punya: current_frame, limit_anypoint_show, views_config, update_json_and_generate_map

        # ====== STATE KOMPATIBILITAS LAMA ======
        self.coords_with_index = {}

        # ====== STATE TRACKING ======
        self.tracks = {}
        self.track_to_index = {}
        self.next_track_id = 1

        # ====== PARAMETER TRACKING ======
        self.match_threshold_ratio = 0.05
        self.min_update_interval = 1.0
        self.min_move_px = 25
        self.move_ratio_bbox = 0.3
        self.move_ratio_frame = 0.015
        self.motion_ema_decay = 0.8
        self.motion_recent_window = 1.0
        self.low_motion_score = 7.0
        self.static_timeout = 5.0
        self.preempt_static = True
        self.max_missed_frames = 10

        self.last_frame_area = None
        self.last_frame_diag = None

        self.running = False
        self.last_check_time = time.time()
        self.limit = None
        self.frame = None

        # Mengubah struktur data untuk kemudahan lookup
        self.index_to_track = defaultdict(lambda: None)

    # ================== LIFECYCLE ==================
    def start_processing(self):
        """Mulai QThread processing."""
        if not self.running:
            self.running = True
            self.start()
            logger.info("thread start face")

    def stop_processing(self):
        """Hentikan processing dan akhiri thread."""
        self.running = False
        self.quit()
        self.wait()

    def stop(self):
        """Reset dan hentikan thread (kompatibel dengan kode lamamu)."""
        self.coords_with_index = {}
        self.tracks.clear()
        self.track_to_index.clear()
        self.index_to_track.clear()
        self.running = False
        self.quit()
        self.wait()

    # ================== UTIL KOMPATIBILITAS ==================
    def is_duplicate(self, x, y, threshold_min=-100, threshold_max=100):
        """(Tidak dipakai lagi untuk assign ID) - disisakan untuk kompatibilitas."""
        for index, (prev_x, prev_y, _) in self.coords_with_index.items():
            if (threshold_min <= (x - prev_x) <= threshold_max) and (threshold_min <= (y - prev_y) <= threshold_max):
                return index
        return None

    def _view_available(self, i):
        views_config = self.worker.views_config
        used = set(self.track_to_index.values())
        return (i not in used) and (not views_config[i]["lock_ai_tracking"]) and (not views_config[i]["pause_view"])

    def get_empty_index(self):
        """
        Ambil index view kosong (1..limit_anypoint_show) yang tidak terkunci dan tidak pause.
        """
        for i in range(1, self.worker.limit_anypoint_show + 1):
            if self._view_available(i):
                return i
        return None

    def cleanup_old_data(self, timeout=2):
        """
        Bersihkan entry coords_with_index yang terlalu lama agar tidak membengkak.
        """
        current_time = time.time()
        keys_to_remove = []
        for index, (_, _, timestamp) in self.coords_with_index.items():
            if current_time - timestamp > timeout:
                keys_to_remove.append(index)
        for key in keys_to_remove:
            self.coords_with_index.pop(key, None)

        if len(self.coords_with_index) > self.worker.limit_anypoint_show:
            excess_keys = sorted(self.coords_with_index.keys())[
                          :len(self.coords_with_index) - self.worker.limit_anypoint_show]
            for key in excess_keys:
                self.coords_with_index.pop(key, None)

    # ================== PRIORITIZATION HELPERS ==================
    def _dynamic_move_threshold(self, bbox):
        bw, bh = bbox
        bbox_diag = sqrt(max(1, bw) ** 2 + max(1, bh) ** 2)
        frame_diag = self.last_frame_diag or 1000.0
        return max(self.min_move_px, self.move_ratio_bbox * bbox_diag, self.move_ratio_frame * frame_diag)

    def _mark_motion(self, track_id, step_dist):
        """Update motion_score & last_motion_time berdasarkan perpindahan frame ini."""
        now = time.time()
        st = self.tracks[track_id]
        st["motion_score"] = st.get("motion_score", 0.0) * self.motion_ema_decay + (
                    1.0 - self.motion_ema_decay) * step_dist
        if step_dist >= max(1.0, self._dynamic_move_threshold(st["bbox"]) * 0.33):
            st["last_motion_time"] = now

    def _is_moving(self, track_id):
        """True bila baru bergerak dalam jendela waktu atau motion_score cukup besar."""
        now = time.time()
        st = self.tracks[track_id]
        last_mv = st.get("last_motion_time", 0.0)
        if (now - last_mv) <= self.motion_recent_window:
            return True
        return st.get("motion_score", 0.0) >= self.low_motion_score

    def _is_static_candidate(self, track_id):
        """Kandidat dicabut slot: tidak terkunci, motion kecil, dan lama tidak bergerak."""
        st = self.tracks[track_id]
        idx = self.track_to_index.get(track_id)
        if idx is None:
            return False
        vc = self.worker.views_config[idx]
        if vc["lock_ai_tracking"] or vc["pause_view"]:
            return False
        now = time.time()
        last_mv = st.get("last_motion_time", 0.0)
        if (now - last_mv) < self.static_timeout:
            return False
        if st.get("motion_score", 0.0) >= self.low_motion_score:
            return False
        return True

    def _acquire_index_for_track(self, track_id):
        """
        Beri index untuk track ini.
        1) kalau ada slot kosong → pakai.
        2) kalau penuh & preempt_static & track ini bergerak → rebut slot dari track statis paling 'adem'.
        """
        idx = self.get_empty_index()
        if idx is not None:
            return idx

        if not self.preempt_static:
            return None
        if not self._is_moving(track_id):
            return None

        candidates = [tid for tid, st in self.tracks.items() if
                      st.get("has_index", False) and self._is_static_candidate(tid)]
        if not candidates:
            return None

        def score_stat(tid):
            st = self.tracks[tid]
            last_mv = st.get("last_motion_time", 0.0)
            return (st.get("motion_score", 0.0), last_mv)

        victim = sorted(candidates, key=lambda tid: (score_stat(tid)[0], score_stat(tid)[1]))[0]

        victim_idx = self.track_to_index.pop(victim, None)
        if victim_idx is not None:
            self.tracks[victim]["has_index"] = False
            self.coords_with_index.pop(victim_idx, None)
            # tambahkan baris ini untuk menghapus dari map baru juga
            self.index_to_track.pop(victim_idx, None)
            return victim_idx
        return None

    def _init_index_for_track(self, track_id):
        """
        Coba beri index ke track (prioritaskan yang bergerak).
        Jika sukses, generate map PERTAMA kali untuk track tersebut.
        """
        st = self.tracks[track_id]
        idx = self._acquire_index_for_track(track_id)
        if idx is None:
            return False

        now = time.time()
        cx, cy = st["centroid"]
        bw, bh = st["bbox"]

        self.track_to_index[track_id] = idx
        self.index_to_track[idx] = track_id  # Tambahan: map index -> track
        st["has_index"] = True
        self.coords_with_index[idx] = (cx, cy, now)

        alpha, beta = self.moildev.get_alpha_beta(cx, cy)
        zoom = self.calculate_zoom(bw, bh, self.last_frame_area)
        self.worker.update_json_and_generate_map(idx, alpha, beta, zoom)

        st["last_update_pos"] = (cx, cy)
        st["last_update_time"] = now

        # HAPUS _maybe_emit_motion_events() di sini
        return True

    # ================== MOTION EVENT EMITTER ==================
    def _maybe_emit_motion_events(self, track_id):
        """
        Emit signal saat index mulai bergerak / berhenti ≥ static_timeout.
        """
        st = self.tracks.get(track_id)
        if not st:
            return

        if not st.get("has_index", False):
            return
        idx = self.track_to_index.get(track_id)
        if idx is None:
            st["has_index"] = False
            return

        now = time.time()
        last_mv = st.get("last_motion_time", 0.0)

        # Cek apakah objek sedang bergerak
        moving_now = self._is_moving(track_id)
        was_moving = st.get("is_moving_state", False)

        # Transisi: bergerak -> diam dan diam ≥ static_timeout
        if moving_now and not was_moving:
            self.index_moving.emit(idx)  # Emit signal jika mulai bergerak
            st["is_moving_state"] = True
            st["last_motion_time"] = now  # Update waktu gerakan terakhir

        # Transisi: bergerak -> diam setelah 5 detik
        if not moving_now and was_moving and ((now - last_mv) >= self.static_timeout):
            self.index_stopped.emit(idx)  # Emit signal jika berhenti lebih dari static_timeout
            st["is_moving_state"] = False
            st["last_motion_time"] = now  # Update waktu berhenti

        # Jika objek bergerak, pastikan kita terus mengirimkan index_moving
        if moving_now and was_moving:
            self.index_moving.emit(idx)  # Pastikan sinyal dikirim terus selama bergerak
            st["last_motion_time"] = now  # Update waktu gerakan terakhir

    # ================== DETEKSI ==================
    def process_data(self, frame, original_width, original_height):
        resized_width, resized_height = 200, 200
        resized_frame = cv2.resize(frame, (resized_width, resized_height))

        scale_x = original_width / resized_width
        scale_y = original_height / resized_height

        max_det_cap = max(self.worker.limit_anypoint_show * 3, 64)
        results = self.model(resized_frame, conf=0.85, max_det=max_det_cap, verbose=False)

        processed_data = []
        for result in results[0].boxes:
            x1, y1, x2, y2 = map(int, result.xyxy[0])
            x1o = int(x1 * scale_x)
            y1o = int(y1 * scale_y)
            x2o = int(x2 * scale_x)
            y2o = int(y2 * scale_y)

            cx = (x1o + x2o) // 2
            cy = (y1o + y2o) // 2
            bw = x2o - x1o
            bh = y2o - y1o

            processed_data.append({
                'midpoint_x': cx,
                'midpoint_y': cy,
                'box_width': bw,
                'box_height': bh,
            })
        return processed_data

    # ================== TRACKING ==================
    def _distance(self, p1, p2):
        return sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    def _match_detections_to_tracks(self, detections, gate_threshold):
        track_ids = list(self.tracks.keys())
        det_ids = list(range(len(detections)))

        pairs = []
        for ti in track_ids:
            tc = self.tracks[ti]["centroid"]
            for di in det_ids:
                dc = (detections[di]['midpoint_x'], detections[di]['midpoint_y'])
                d = self._distance(tc, dc)
                pairs.append((d, ti, di))

        pairs.sort(key=lambda x: x[0])

        matched_tracks = {}
        matched_dets = set()
        used_tracks = set()

        for d, ti, di in pairs:
            if d > gate_threshold:
                continue
            if (ti in used_tracks) or (di in matched_dets):
                continue
            matched_tracks[ti] = di
            used_tracks.add(ti)
            matched_dets.add(di)

        unmatched_tracks = [ti for ti in track_ids if ti not in matched_tracks]
        unmatched_dets = [di for di in det_ids if di not in matched_dets]
        return matched_tracks, unmatched_tracks, unmatched_dets

    def _update_for_motion(self, track_id, centroid, bbox):
        now = time.time()
        prev_c = self.tracks[track_id]["centroid"]
        step_dist = self._distance(prev_c, centroid)

        st = self.tracks[track_id]
        st["centroid"] = centroid
        st["bbox"] = bbox
        st["last_seen"] = now
        st["missed"] = 0

        self._mark_motion(track_id, step_dist)

        if not st.get("has_index", False):
            self._init_index_for_track(track_id)
            return

        index_view = self.track_to_index.get(track_id)
        if index_view is None:
            st["has_index"] = False
            return

        self.coords_with_index[index_view] = (centroid[0], centroid[1], now)

        threshold_px = self._dynamic_move_threshold(bbox)
        last_pos = st.get("last_update_pos", centroid)
        moved_from_last_update = self._distance(last_pos, centroid)
        last_upd_time = st.get("last_update_time", 0)

        # HAPUS _maybe_emit_motion_events() di sini juga

        if (now - last_upd_time) < self.min_update_interval:
            return

        if moved_from_last_update >= threshold_px:
            alpha, beta = self.moildev.get_alpha_beta(centroid[0], centroid[1])
            bw, bh = bbox
            zoom = self.calculate_zoom(bw, bh, self.last_frame_area)
            self.worker.update_json_and_generate_map(index_view, alpha, beta, zoom)
            st["last_update_pos"] = centroid
            st["last_update_time"] = now

    def update_tracks(self, processed_data, original_width, original_height):
        now = time.time()
        self.last_frame_area = original_width * original_height
        diag = sqrt(original_width ** 2 + original_height ** 2)
        self.last_frame_diag = diag
        gate_threshold = max(30, int(self.match_threshold_ratio * diag))

        # Simpan status gerak sebelum pembaruan
        prev_moving_state = {tid: self.tracks[tid].get("is_moving_state", False) for tid in self.tracks}

        if not self.tracks:
            for det in processed_data:
                cx, cy = det['midpoint_x'], det['midpoint_y']
                bw, bh = det['box_width'], det['box_height']
                track_id = self.next_track_id
                self.next_track_id += 1
                self.tracks[track_id] = {
                    "centroid": (cx, cy), "bbox": (bw, bh), "last_seen": now, "missed": 0,
                    "last_update_pos": (cx, cy), "last_update_time": now,
                    "motion_score": 0.0, "last_motion_time": 0.0, "has_index": False,
                    "is_moving_state": False,
                }
            for tid in list(self.tracks.keys()):
                self._init_index_for_track(tid)
            self.cleanup_old_data()
            return

        matched, unmatched_tracks, unmatched_dets = self._match_detections_to_tracks(processed_data, gate_threshold)

        for ti, di in matched.items():
            det = processed_data[di]
            cx, cy = det['midpoint_x'], det['midpoint_y']
            bw, bh = det['box_width'], det['box_height']
            self._update_for_motion(ti, (cx, cy), (bw, bh))

        to_delete = []
        for ti in unmatched_tracks:
            st = self.tracks[ti]
            st["missed"] += 1
            st["last_seen"] = now
            if st["missed"] > self.max_missed_frames:
                idx = self.track_to_index.pop(ti, None)
                if idx is not None:
                    self.coords_with_index.pop(idx, None)
                    self.index_to_track.pop(idx, None)  # Hapus dari map baru
                to_delete.append(ti)
        for ti in to_delete:
            self.tracks.pop(ti, None)

        for di in unmatched_dets:
            det = processed_data[di]
            cx, cy = det['midpoint_x'], det['midpoint_y']
            bw, bh = det['box_width'], det['box_height']
            track_id = self.next_track_id
            self.next_track_id += 1
            self.tracks[track_id] = {
                "centroid": (cx, cy), "bbox": (bw, bh), "last_seen": now, "missed": 0,
                "last_update_pos": (cx, cy), "last_update_time": 0.0,
                "motion_score": 0.0, "last_motion_time": 0.0, "has_index": False,
                "is_moving_state": False,
            }
            self._init_index_for_track(track_id)

        # Pindahkan logika emisi sinyal ke akhir proses pembaruan
        for tid, st in self.tracks.items():
            current_idx = self.track_to_index.get(tid)
            if current_idx:
                moving_now = self._is_moving(tid)
                was_moving = prev_moving_state.get(tid, False)

                # Hanya panggil jika ada transisi status
                if moving_now and not was_moving:
                    self.index_moving.emit(current_idx)
                    st["is_moving_state"] = True
                elif not moving_now and was_moving and ((now - st.get("last_motion_time", 0.0)) >= self.static_timeout):
                    self.index_stopped.emit(current_idx)
                    st["is_moving_state"] = False

        self.cleanup_old_data()

    # ================== ZOOM ==================
    def calculate_zoom(self, box_width, box_height, frame_area, min_zoom=5, max_zoom=25):

        frame_area = 200 * 200

        box_area = max(1, box_width * box_height)
        box_percentage = box_area / frame_area

        min_percentage = 0.05
        max_percentage = 0.80

        denom = max(1e-6, (max_percentage - min_percentage))
        t = (box_percentage - min_percentage) / denom
        t = max(0.0, min(1.0, t))

        zoom = max_zoom - t * (max_zoom - min_zoom)
        return max(min_zoom, min(max_zoom, zoom))

    # ================== THREAD LOOP ==================
    def run(self):
        while self.running:
            if self.importlibrary:
                from ultralytics import YOLO
                self.model = YOLO(resource_path('models/util/yolo-custom.pt'))
                self.importlibrary = False
                logger.info("YOLO model loaded for FaceTrackerDataProcessor")

            frame = getattr(self.worker, "current_frame", None)
            if frame is not None:
                self.process_frame(frame)
            time.sleep(0.001)

    def process_frame(self, frame):
        original_height, original_width = frame.shape[:2]
        processed_data = self.process_data(frame, original_width, original_height)
        self.update_tracks(processed_data, original_width, original_height)