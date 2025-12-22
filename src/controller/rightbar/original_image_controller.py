import cv2
from PIL.ImageQt import QPixmap
from PySide6.QtCore import QObject, Signal
import logging

from PySide6.QtGui import QImage

from src.models.util.moilutils import MoilUtils

logger = logging.getLogger(__name__)


def _cv_to_qimage(frame):
    # frame OpenCV biasanya BGR
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    h, w, ch = rgb.shape
    bytes_per_line = ch * w
    return QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()


class OriginalImageController(QObject):

    rotate_original_image_changed = Signal(int)
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self._connect_signals()

    def _connect_signals(self):
        self.ui.btn_left.clicked.connect(self.rotate_left)
        self.ui.btn_right.clicked.connect(self.rotate_right)
        self.ui.rotate_input.valueChanged.connect(self.on_rotate_changed)

    def rotate_left(self):
        value = self.ui.rotate_input.value()
        self.ui.rotate_input.setValue(value+10)

    def rotate_right(self):
        value = self.ui.rotate_input.value()
        self.ui.rotate_input.setValue(value-10)

    def on_rotate_changed(self):
        self.rotate_original_image_changed.emit(self.ui.rotate_input.value())

    def set_original_image(self, frame):
        frame = MoilUtils.rotate_image(frame.copy(), self.ui.rotate_input.value())
        # target ukuran area thumbnail (ambil dari UI, tapi yang diubah frame-nya)
        target_w = max(1, self.ui.thumbnail.width())
        target_h = max(1, self.ui.thumbnail.height())

        h, w = frame.shape[:2]

        # hitung skala agar masuk ke area thumbnail dan tetap aspect ratio
        scale = min(target_w / w, target_h / h)
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))

        resized_frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)

        image = _cv_to_qimage(resized_frame)
        self.ui.thumbnail.setPixmap(QPixmap.fromImage(image))

    def set_value_rotation(self, value):
        self.ui.rotate_input.setValue(value)

