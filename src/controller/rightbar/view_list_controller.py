from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox,
    QFrame, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import QObject
import logging

logger = logging.getLogger(__name__)

class ViewListController(QObject):
    def __init__(self, view):
        super().__init__()
        self.ui = view
        self._connect_signals()
        logger.info("ViewListController initialized")

    def _connect_signals(self):
        """Menghubungkan semua sinyal UI"""
        try:
            self.ui.combo_limit.currentTextChanged.connect(self.handle_limit_changed)
            logger.info("Signals connected successfully")
        except Exception as e:
            logger.error(f"Error connecting signals: {e}")

    def handle_limit_changed(self, text):
        """Handle ketika dropdown limit berubah"""
        try:
            logger.info(f"Limit changed to: {text}")
            self.ui.update_view_list()
        except Exception as e:
            logger.error(f"Error handling limit change: {e}")

    def get_selected_limit(self):
        """Mendapatkan jumlah limit yang dipilih"""
        selected_text = self.ui.combo_limit.currentText()
        return self.ui.limit_mapping.get(selected_text, 9)

    def get_visible_view_names(self):
        """Mendapatkan daftar nama view yang sedang ditampilkan"""
        view_names = []
        try:
            for i in range(self.ui.view_list_layout.count()):
                widget = self.ui.view_list_layout.itemAt(i).widget()
                if widget:
                    # Cari QPushButton pertama (tombol view utama)
                    for child in widget.findChildren(QPushButton):
                        if child.text().startswith("   View"):
                            view_names.append(child.text().strip())
                            break
        except Exception as e:
            logger.error(f"Error getting visible view names: {e}")
        return view_names