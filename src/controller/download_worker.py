# controller/qt_downloader.py
from __future__ import annotations
import os
import shutil
import time
from collections import deque
from PySide6.QtCore import QObject, Signal, QUrl
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply


class QtDownloader(QObject):
    progress = Signal(int)        # 0..100 (jika total diketahui)
    meta = Signal(int)            # total bytes (0 jika unknown)
    status = Signal(str)          # teks status (opsional)
    finished = Signal(str)        # path file final
    failed = Signal(str)          # pesan error
    cancelled = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._nam = QNetworkAccessManager(self)
        self._reply: QNetworkReply | None = None
        self._file_path: str | None = None
        self._tmp_path: str | None = None
        self._total: int = 0
        self._received: int = 0
        self._cancelled = False
        self._start_time = 0.0
        self._samples = deque()

    def start(self, url: str, dest_path: str):
        self._file_path = dest_path
        self._tmp_path = dest_path + ".part"
        self._total = 0
        self._received = 0
        self._cancelled = False
        self._start_time = time.time()
        self._samples.clear()
        self._samples.append((self._start_time, 0))

        # siapkan folder & file temp
        folder = os.path.dirname(dest_path) or "."
        os.makedirs(folder, exist_ok=True)
        try:
            # buka untuk truncate
            self._f = open(self._tmp_path, "wb")
        except OSError as e:
            self.failed.emit(f"Failed to open destination file: {e}")
            return

        req = QNetworkRequest(QUrl(url))
        req.setRawHeader(b"User-Agent", b"FisheyeVideoConferenceUpdater/1.0")
        self._reply = self._nam.get(req)

        # koneksi sinyal
        self._reply.downloadProgress.connect(self._on_progress)
        self._reply.readyRead.connect(self._on_ready_read)
        self._reply.finished.connect(self._on_finished)
        self._reply.errorOccurred.connect(self._on_error)

    def cancel(self):
        self._cancelled = True
        if self._reply:
            self._reply.abort()  # akan memicu finished() lalu error=OperationCanceledError

    # ---- slots ----
    def _on_progress(self, received: int, total: int):
        self._received = received
        self._total = total if total > 0 else 0
        self.meta.emit(self._total)

        now = time.time()
        # simpan sampel terbaru
        self._samples.append((now, received))
        # buang sampel yang lebih tua dari 2 detik
        window = 2.0
        while len(self._samples) >= 2 and (now - self._samples[0][0]) > window:
            self._samples.popleft()

        # hitung speed dari delta bytes / delta waktu di jendela
        if len(self._samples) >= 2:
            dt = self._samples[-1][0] - self._samples[0][0]
            db = self._samples[-1][1] - self._samples[0][1]
            inst_bps = (db / dt) if dt > 0 else 0.0
        else:
            inst_bps = 0.0

        inst_MBps = inst_bps / (1024 * 1024)  # MegaBytes per second
        inst_Mbps = inst_MBps * 8  # Megabits per second

        if self._total > 0:
            pct = int(received * 100 / self._total)
            self.progress.emit(pct)
            self.status.emit(
                f"{received // (1024 * 1024)} / {self._total // (1024 * 1024)} MB  •  "
                f"{inst_MBps:.1f} MB/s ({inst_Mbps:.0f} Mb/s)"
            )
        else:
            self.status.emit(
                f"{received // (1024 * 1024)} MB downloaded  •  "
                f"{inst_MBps:.1f} MB/s ({inst_Mbps:.0f} Mb/s)"
            )

    def _on_ready_read(self):
        if self._reply and not self._reply.isFinished():
            try:
                data = self._reply.readAll()
                if data:
                    self._f.write(bytes(data))
            except OSError as e:
                # hentikan jika gagal tulis
                self._reply.abort()
                self.failed.emit(f"Failed to write to file: {e}")

    def _on_error(self, code):
        # biarkan _on_finished yang tutup file; cukup catat status
        if self._cancelled:
            self.status.emit("Canceled.")
        else:
            self.status.emit(f"Error: {self._reply.errorString() if self._reply else code}")

    def _on_finished(self):
        try:
            if self._reply is None:
                self.failed.emit("No network reply.")
                return

            # pastikan flush semua buffer
            self._on_ready_read()

            if self._cancelled or self._reply.error() == QNetworkReply.NetworkError.OperationCanceledError:
                try:
                    self._f.close()
                except Exception:
                    pass
                if self._tmp_path and os.path.exists(self._tmp_path):
                    try:
                        os.remove(self._tmp_path)
                    except Exception:
                        pass
                self.cancelled.emit()
                return

            if self._reply.error() != QNetworkReply.NetworkError.NoError:
                err = self._reply.errorString()
                try:
                    self._f.close()
                except Exception:
                    pass
                if self._tmp_path and os.path.exists(self._tmp_path):
                    try:
                        os.remove(self._tmp_path)
                    except Exception:
                        pass
                self.failed.emit(f"Failed to download: {err}")
                return

            # success: tutup & rename
            try:
                self._f.close()
            except Exception:
                pass

            try:
                os.replace(self._tmp_path, self._file_path)
            except PermissionError:
                # fallback copy jika rename ditolak AV
                shutil.copyfile(self._tmp_path, self._file_path)
                os.remove(self._tmp_path)

            # verifikasi ukuran jika diketahui
            if self._total > 0:
                final_size = os.path.getsize(self._file_path)
                if final_size != self._total:
                    self.failed.emit(
                        f"File size does not match. Expected {self._total} B, obtained {final_size} B"
                    )
                    return

            self.progress.emit(100)
            self.status.emit("Finished.")
            self.finished.emit(self._file_path)

        finally:
            if self._reply:
                self._reply.deleteLater()
                self._reply = None
