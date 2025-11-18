from __future__ import annotations
import os
import shutil
import time
from collections import deque
from PySide6.QtCore import QObject, Signal, QUrl
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

class QtDownloader(QObject):
    progress = Signal(int)        # 0..100 ( jika total diketahui )
    meta = Signal(int)            # total bytes (0 jika unknown)
    status = Signal(str)          # status text
    finished = Signal(str)        # final path
    failed = Signal(str)          # error message
    cancelled = Signal()          # cancelled

    def __init__(self, parent=None):
        super().__init__(parent)
        self._nam = QNetworkAccessManager(self)
        self._reply: QNetworkReply | None = None
        self._file_path: str | None = None
        self._tmp_path: str | None = None
        self._total: int = 0
        self._received: int = 0
        self._cancelled: bool = False
        self._start_time = 0.0
        self._samples = deque()
        self._f = None

    def start(self, url: str, dest_path: str):
        self._file_path = dest_path
        self._tmp_path = dest_path + ".part"
        self._total = 0
        self._received = 0
        self._cancelled = False
        self._start_time = time.time()
        self._samples.clear()
        self._samples.append((self._start_time, 0))

        folder = os.path.dirname(dest_path) or "."
        os.makedirs(folder, exist_ok=True)

        try:
            self._f = open(self._tmp_path, "wb")
        except OSError as e:
            self.failed.emit(f"Failed to open destination file: {e}")
            return

        req = QNetworkRequest(QUrl(url))
        req.setRawHeader(b"User-Agent", b"FisheyeVideoConferenceUpdater/1.0")

        self._reply = self._nam.get(req)
        self._reply.downloadProgress.connect(self._on_progress)
        self._reply.readyRead.connect(self._on_ready_read)
        self._reply.finished.connect(self._on_finished)
        self._reply.errorOccurred.connect(self._on_error)

    # Called when user cancels
    def cancel(self):
        if self._cancelled:
            return
        self._cancelled = True

        if self._reply:
            try:
                self._reply.finished.disconnect(self._on_finished)
            except Exception:
                pass

            self._reply.close()  # <--- Use close() instead of abort()
            self.status.emit("Canceling...")

    # ---------------- Private Slots ---------------- #

    def _on_progress(self, received: int, total: int):
        if self._cancelled or not self._reply or self._reply.isFinished():
            return

        self._received = received
        self._total = total if total > 0 else 0
        self.meta.emit(self._total)

        # speed calculation
        now = time.time()
        self._samples.append((now, received))
        while len(self._samples) >= 2 and (now - self._samples[0][0]) > 2.0:
            self._samples.popleft()

        if len(self._samples) >= 2:
            dt = self._samples[-1][0] - self._samples[0][0]
            db = self._samples[-1][1] - self._samples[0][1]
            speed_bps = (db / dt) if dt > 0 else 0.0
        else:
            speed_bps = 0.0

        speed_MBps = speed_bps / (1024 * 1024)
        speed_Mbps = speed_MBps * 8

        if self._total > 0:
            pct = int(received * 100 / self._total)
            self.progress.emit(pct)
            self.status.emit(
                f"{received // (1024 * 1024)} / {self._total // (1024 * 1024)} MB  •  "
                f"{speed_MBps:.1f} MB/s ({speed_Mbps:.0f} Mb/s)"
            )
        else:
            self.status.emit(
                f"{received // (1024 * 1024)} MB downloaded  •  "
                f"{speed_MBps:.1f} MB/s ({speed_Mbps:.0f} Mb/s)"
            )

    def _on_ready_read(self):
        if (self._cancelled
                or not self._reply
                or self._reply.isFinished()
                or self._reply.error() != QNetworkReply.NoError
                or not self._reply.isReadable()):
            return

        try:
            data = self._reply.read(32768)  # read in small chunks
            if data:
                self._f.write(data)
        except Exception:
            if self._reply and not self._reply.isFinished():
                self._reply.abort()
            self.failed.emit("Failed to write downloaded data.")

    def _on_error(self, code):
        if self._cancelled:
            self.status.emit("Canceled.")
        else:
            if self._reply:
                self.status.emit(f"Error: {self._reply.errorString()}")

    def _on_finished(self):
        # stop receiving readyRead after finish
        if self._reply:
            try:
                self._reply.downloadProgress.disconnect(self._on_progress)
                self._reply.readyRead.disconnect(self._on_ready_read)
            except Exception:
                pass

        try:
            # final flush
            if not self._cancelled and self._reply and not self._reply.isFinished():
                self._on_ready_read()

            # cancelled
            if self._cancelled or (self._reply and self._reply.error() == QNetworkReply.OperationCanceledError):
                self._cleanup_temp()
                self.cancelled.emit()
                return

            # network error
            if self._reply and self._reply.error() != QNetworkReply.NoError:
                err = self._reply.errorString()
                self._cleanup_temp()
                self.failed.emit(f"Failed to download: {err}")
                return

            # close and rename
            try:
                self._f.close()
            except Exception:
                pass

            try:
                os.replace(self._tmp_path, self._file_path)
            except PermissionError:
                shutil.copyfile(self._tmp_path, self._file_path)
                os.remove(self._tmp_path)

            # verify size
            if self._total > 0:
                final_size = os.path.getsize(self._file_path)
                if final_size != self._total:
                    self.failed.emit(
                        f"File size mismatch. Expected {self._total} B, got {final_size} B"
                    )
                    return

            self.progress.emit(100)
            self.status.emit("Finished.")
            self.finished.emit(self._file_path)

        finally:
            if self._reply:
                self._reply.deleteLater()
                self._reply = None

    # ---------------- Utilities ---------------- #

    def _cleanup_temp(self):
        try:
            if self._f:
                self._f.close()
        except Exception:
            pass

        if self._tmp_path and os.path.exists(self._tmp_path):
            try:
                os.remove(self._tmp_path)
            except Exception:
                pass
