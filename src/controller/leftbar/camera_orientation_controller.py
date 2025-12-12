from PySide6.QtCore import QObject, Signal, QElapsedTimer

import logging

logger = logging.getLogger(__name__)


class CameraOrientationController(QObject):
    orientation_changed = Signal(str)

    def __init__(self, view, /, parent=None):
        super().__init__(parent)
        self.ui = view
        self.orientation = None
        self._min_click_interval_ms = 300  # atur sesuai kebutuhan
        self._click_timer = QElapsedTimer()
        self._click_timer.start()
        self._connect_signals()

    def _connect_signals(self):
        for btn, icon_key in self.ui.button_info:
            btn.clicked.connect(lambda checked, m=icon_key: self.on_change_orientation(m))

    def on_change_orientation(self, value):
        # ignore if to fast
        if self._click_timer.elapsed() < self._min_click_interval_ms:
            return
        self._click_timer.restart()

        self.orientation = value
        self.set_orientation_from_value(value)
        self.orientation_changed.emit(value)

    def set_orientation_from_value(self, value: str):
        value = str(value)
        found = False
        for btn, icon_key in self.ui.button_info:
            orientation = icon_key
            is_active = (orientation == value)
            btn.setChecked(is_active)
            if is_active:
                found = True

        if found:
            self.orientation = value
