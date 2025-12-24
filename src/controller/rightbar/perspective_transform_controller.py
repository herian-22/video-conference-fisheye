from __future__ import annotations
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QComboBox
from src.models.rightbar.perspective_transform_model import PerspectiveTransformModel


class PerspectiveTransformController(QObject):
    def __init__(self, ui, perspective_transform_model: PerspectiveTransformModel | None = None):
        super().__init__()
        self.ui = ui
        self.settings = perspective_transform_model or PerspectiveTransformModel()
        self._settings_key = "perspective_transform/last_view_id"
        self._setup_combo_items_with_id()
        self._restore_combo_state()
        self._connect_signals()

    def _setup_combo_items_with_id(self):
        cb: QComboBox = self.ui.combo_limit_perspective_transform

        cb.blockSignals(True)
        cb.clear()

        # id = 1..9 (userData)
        for view_id in range(1, 10):
            cb.addItem(f"View {view_id}", view_id)

        cb.blockSignals(False)

    def _restore_combo_state(self):
        cb: QComboBox = self.ui.combo_limit_perspective_transform

        saved_id = self.settings.get_value(self._settings_key, 1)
        try:
            saved_id = int(saved_id)
        except Exception:
            saved_id = 1

        idx = self._find_index_by_id(cb, saved_id)
        if idx < 0:
            idx = 0

        cb.blockSignals(True)
        cb.setCurrentIndex(idx)
        cb.blockSignals(False)

    def _connect_signals(self):
        cb: QComboBox = self.ui.combo_limit_perspective_transform
        cb.currentIndexChanged.connect(self._on_combo_changed)

    def _on_combo_changed(self, index: int):
        cb: QComboBox = self.ui.combo_limit_perspective_transform
        view_id = cb.itemData(index)  # ambil id dari userData
        if view_id is None:
            return
        self.settings.set_value(self._settings_key, int(view_id))

        # next logic:
        # self.model.set_active_view_id(int(view_id))
        # self.view_changed.emit(int(view_id))

    def _find_index_by_id(self, cb: QComboBox, target_id: int) -> int:
        for i in range(cb.count()):
            if cb.itemData(i) == target_id:
                return i
        return -1
