import numpy as np
from filterpy.kalman import KalmanFilter
from scipy.optimize import linear_sum_assignment


def iou(bb_test, bb_gt):
    """
    Hitung IoU (Intersection over Union) antara dua bbox:
    bb = [x1, y1, x2, y2]
    """
    xx1 = max(bb_test[0], bb_gt[0])
    yy1 = max(bb_test[1], bb_gt[1])
    xx2 = min(bb_test[2], bb_gt[2])
    yy2 = min(bb_test[3], bb_gt[3])

    w = max(0.0, xx2 - xx1)
    h = max(0.0, yy2 - yy1)
    inter = w * h

    area1 = max(0.0, (bb_test[2] - bb_test[0])) * max(0.0, (bb_test[3] - bb_test[1]))
    area2 = max(0.0, (bb_gt[2] - bb_gt[0])) * max(0.0, (bb_gt[3] - bb_gt[1]))

    union = area1 + area2 - inter
    if union <= 0:
        return 0.0
    return inter / union


def convert_bbox_to_z(bbox):
    """
    [x1, y1, x2, y2] -> [x, y, s, r]
    x, y = center
    s    = area
    r    = aspect ratio
    """
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = bbox[0] + w / 2.0
    y = bbox[1] + h / 2.0
    s = w * h
    r = w / (h + 1e-6)
    return np.array([x, y, s, r]).reshape((4, 1))


def convert_x_to_bbox(x, score=None):
    """
    [x, y, s, r, x', y', s'] -> [x1, y1, x2, y2]
    """
    x_c, y_c, s, r = x[0], x[1], x[2], x[3]
    w = np.sqrt(s * r)
    h = s / (w + 1e-6)
    x1 = x_c - w / 2.0
    y1 = y_c - h / 2.0
    x2 = x_c + w / 2.0
    y2 = y_c + h / 2.0
    if score is None:
        return np.array([x1, y1, x2, y2]).reshape((1, 4))
    else:
        return np.array([x1, y1, x2, y2, score]).reshape((1, 5))


class KalmanBoxTracker:
    """
    Tracker untuk satu objek (satu ID).
    Menggunakan Kalman Filter di ruang [x, y, s, r, x', y', s'].
    """

    count = 0

    def __init__(self, bbox):
        """
        bbox: [x1, y1, x2, y2]
        """
        # Buat KF 7 state, 4 measurement
        self.kf = KalmanFilter(dim_x=7, dim_z=4)

        # Matriks transisi
        dt = 1.0
        self.kf.F = np.array([
            [1, 0, 0, 0, dt, 0,  0],
            [0, 1, 0, 0, 0,  dt, 0],
            [0, 0, 1, 0, 0,  0,  dt],
            [0, 0, 0, 1, 0,  0,  0],
            [0, 0, 0, 0, 1,  0,  0],
            [0, 0, 0, 0, 0,  1,  0],
            [0, 0, 0, 0, 0,  0,  1],
        ], dtype=float)

        # Matriks observasi
        self.kf.H = np.array([
            [1, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0, 0],
            [0, 0, 0, 1, 0, 0, 0],
        ], dtype=float)

        # Covariances
        self.kf.R *= 1.0     # noise measurement
        self.kf.P *= 10.0    # uncertainty awal
        self.kf.Q *= 0.01    # noise proses

        # Inisialisasi state
        self.kf.x[:4] = convert_bbox_to_z(bbox)

        self.time_since_update = 0
        self.id = KalmanBoxTracker.count
        KalmanBoxTracker.count += 1

        self.history = []
        self.hits = 0
        self.hit_streak = 0
        self.age = 0

    def update(self, bbox):
        """
        Update state dengan measurement baru.
        bbox: [x1, y1, x2, y2]
        """
        self.time_since_update = 0
        self.history = []
        self.hits += 1
        self.hit_streak += 1

        z = convert_bbox_to_z(bbox)
        self.kf.update(z)

    def predict(self):
        """
        Prediksi posisi ke frame berikutnya tanpa measurement.
        """
        if (self.kf.x[2] + self.kf.x[6]) <= 0:
            # handle area negatif kecil
            self.kf.x[6] *= 0.0

        self.kf.predict()

        self.age += 1
        if self.time_since_update > 0:
            self.hit_streak = 0
        self.time_since_update += 1

        self.history.append(convert_x_to_bbox(self.kf.x))
        return self.history[-1]

    def get_state(self):
        """
        Ambil bbox state saat ini (x1, y1, x2, y2)
        """
        return convert_x_to_bbox(self.kf.x)


def associate_detections_to_trackers(detections, trackers, iou_threshold=0.3):
    """
    Cocokkan deteksi dengan tracker pakai IoU + Hungarian.
    detections: Nx4
    trackers:   Mx4
    return:
      matches: list [det_idx, trk_idx]
      unmatched_dets: list idx det yang tidak cocok
      unmatched_trks: list idx tracker yang tidak cocok
    """

    if len(trackers) == 0:
        unmatched_dets = list(range(len(detections)))
        return np.empty((0, 2), dtype=int), unmatched_dets, []

    iou_matrix = np.zeros((len(detections), len(trackers)), dtype=np.float32)
    dist_matrix = np.zeros_like(iou_matrix)

    # hitung IoU dan jarak center
    for d, det in enumerate(detections):
        det_xc = (det[0] + det[2]) / 2.0
        det_yc = (det[1] + det[3]) / 2.0
        for t, trk in enumerate(trackers):
            trk_xc = (trk[0] + trk[2]) / 2.0
            trk_yc = (trk[1] + trk[3]) / 2.0

            iou_matrix[d, t] = iou(det, trk)

            dx = det_xc - trk_xc
            dy = det_yc - trk_yc
            dist_matrix[d, t] = np.sqrt(dx * dx + dy * dy)

    # normalisasi jarak (biar skala masuk akal)
    if dist_matrix.size > 0:
        max_dist = dist_matrix.max() if dist_matrix.max() > 0 else 1.0
    else:
        max_dist = 1.0
    dist_norm = dist_matrix / max_dist

    # cost = kombinasi (IoU tinggi + jarak dekat)
    # 0.5 dan 0.5 bisa diubah sesuai selera
    cost_matrix = 0.5 * (1.0 - iou_matrix) + 0.5 * dist_norm

    row_ind, col_ind = linear_sum_assignment(cost_matrix)

    matches = []
    unmatched_dets = list(range(len(detections)))
    unmatched_trks = list(range(len(trackers)))

    for r, c in zip(row_ind, col_ind):
        if iou_matrix[r, c] < iou_threshold:
            continue
        matches.append([r, c])
        if r in unmatched_dets:
            unmatched_dets.remove(r)
        if c in unmatched_trks:
            unmatched_trks.remove(c)

    return np.array(matches, dtype=int), unmatched_dets, unmatched_trks


class Sort:
    """
    Simple Online and Realtime Tracking (SORT).
    update(dets): dets = [[x1,y1,x2,y2,score], ...]
    return: [[x1,y1,x2,y2,track_id], ...]
    """

    def __init__(self, max_age=10, min_hits=3, iou_threshold=0.3):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold

        self.trackers = []
        self.frame_count = 0

    def update(self, dets=np.empty((0, 5))):
        """
        Update tracker dengan deteksi baru.
        dets: ndarray Nx5 (x1,y1,x2,y2,score)
        """
        self.frame_count += 1

        # Prediksi posisi semua tracker ke frame ini
        trks = np.zeros((len(self.trackers), 4), dtype=np.float32)
        to_del = []
        for t, trk in enumerate(self.trackers):
            pos = trk.predict()
            trks[t, :] = pos[0]
            # kalau ada NaN, buang
            if np.any(np.isnan(pos)):
                to_del.append(t)

        for t in reversed(to_del):
            self.trackers.pop(t)
        trks = np.array(trks)

        # Asosiasi deteksi dengan tracker
        if dets.shape[0] > 0 and trks.shape[0] > 0:
            matches, unmatched_dets, unmatched_trks = associate_detections_to_trackers(
                dets[:, :4], trks, self.iou_threshold
            )
        else:
            matches = np.empty((0, 2), dtype=int)
            unmatched_dets = list(range(dets.shape[0]))
            unmatched_trks = list(range(len(self.trackers)))

        # Update tracker yang dapat deteksi baru
        for m in matches:
            det_idx, trk_idx = m
            self.trackers[trk_idx].update(dets[det_idx, :4])

        # Buat tracker baru untuk deteksi yang belum punya tracker
        for idx in unmatched_dets:
            trk = KalmanBoxTracker(dets[idx, :4])
            self.trackers.append(trk)

        # Kumpulkan output
        ret = []
        for trk in self.trackers:
            # HANYA keluarkan tracker yang baru di-update pada frame ini
            if trk.time_since_update == 0 and \
                    (trk.hits >= self.min_hits or self.frame_count <= self.min_hits):
                bbox = trk.get_state()[0]
                ret.append([bbox[0], bbox[1], bbox[2], bbox[3], trk.id])

        # Hapus tracker yang sudah terlalu lama tidak terlihat
        self.trackers = [t for t in self.trackers if t.time_since_update < self.max_age]

        if len(ret) == 0:
            return np.empty((0, 5), dtype=np.float32)
        return np.array(ret, dtype=np.float32)
