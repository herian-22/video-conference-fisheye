from PySide6.QtCore import Qt, QSize
from src.models.config import get_icon
from src.models.styles import StyleManager
from PySide6.QtGui import QDrag, QPixmap
from PySide6.QtCore import QMimeData, Signal
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QWidget, QMessageBox
from src.view.dialog_camera_settings import CameraSettingsForm
import logging
import json
import os

logger = logging.getLogger(__name__)

class DeviceListWidget(QWidget):
    moved_up = Signal(str)
    moved_down = Signal(str)

    def __init__(self, parent=None, limit=2):
        super().__init__(parent)
        self.worker = None
        self.limit = limit
        self.setAcceptDrops(True)
        self.cards = []

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 10, 10, 10)
        self.main_layout.setSpacing(15)

        self.update_device_list(limit)
        self.main_layout.addStretch()

    class DeviceCard(QFrame):
        moved_up = Signal(str)
        moved_down = Signal(str)

        def __init__(self, name, parent=None, worker=None):
            super().__init__(parent)
            self.label = None
            self.worker = worker
            self.index = -1
            self.pause_view = None
            self.view_config = None
            self.associated_map = None

            # Initialize UI
            self.setup_ui(name)

        def setup_ui(self, name):
            """Setup the card UI components and layout"""
            self.setObjectName(name)
            self.setFixedSize(280, 50)

            # Main styling
            self.setStyleSheet("""
                DeviceCard {
                    background-color: #00473E;
                    border-radius: 6px;
                    padding: 6px;
                }
                QLabel {
                    font-size: 16px;
                    font-weight: bold;
                }
            """)

            # Main layout
            main_layout = QVBoxLayout(self)
            main_layout.setContentsMargins(5, 5, 5, 5)
            main_layout.setSpacing(5)

            # Top row layout (label + buttons)
            top_layout = QHBoxLayout()
            top_layout.setContentsMargins(0, 0, 0, 0)
            top_layout.setSpacing(5)

            # Label
            self.label = QLabel(name)
            top_layout.addWidget(self.label)
            top_layout.addStretch()

            # Buttons
            self.setup_buttons(top_layout)

            main_layout.addLayout(top_layout)

        def update_title(self, new_title):
            """Metode untuk memperbarui teks pada label judul saja."""
            self.label.setText(new_title)

        def setup_buttons(self, layout):
            """Initialize and setup all buttons"""
            # Create buttons
            self.up_button = self.create_button(
                icon="up_dark",
                tooltip="Set Card Move Up",
                icon_size=QSize(22, 22)
            )

            self.down_button = self.create_button(
                icon="down_dark",
                tooltip="Set Card Move Down",
                icon_size=QSize(22, 22)
            )

            self.setting_button = self.create_button(
                icon="configuration_dark",
                tooltip="Camera Settings",
                icon_size=QSize(16, 16),
                callback=self.show_camera_setting
            )

            self.play_button = self.create_button(
                icon="play_dark",  # Will be updated in toggle_play
                tooltip="Play View",
                icon_size=QSize(18, 18),
                callback=self.toggle_play
            )

            # Add buttons to layout
            for button in [self.play_button, self.up_button, self.down_button, self.setting_button]:
                button.setFixedSize(30, 25)  # Smaller buttons
                layout.addWidget(button)

            # Connect signals
            self.up_button.clicked.connect(lambda: self.moved_up.emit(self.objectName()))
            self.down_button.clicked.connect(lambda: self.moved_down.emit(self.objectName()))

        def create_button(self, icon, tooltip, icon_size, callback=None):
            """Helper method to create consistent buttons"""
            button = QPushButton()
            button.setIcon(get_icon(icon))
            button.setIconSize(icon_size)
            button.setToolTip(tooltip)
            button.setStyleSheet(StyleManager.SIDEBAR_CARD_BUTTON_STYLE + StyleManager.TOOLTIP_STYLE)

            if callback:
                button.clicked.connect(callback)

            return button

        def mousePressEvent(self, event):
            if event.button() == Qt.LeftButton:
                viewmode = self.worker.view_mode
                if viewmode == "presentation_mode":
                    return
                drag = QDrag(self)
                mime_data = QMimeData()
                mime_data.setText(self.objectName())
                drag.setMimeData(mime_data)

                pixmap = QPixmap(self.size())
                self.render(pixmap)
                drag.setPixmap(pixmap)

                drag.exec(Qt.MoveAction)

        def show_camera_setting(self):
            parent_layout = self.parent().layout()
            viewmode = self.worker.view_mode
            if viewmode == "presentation_mode":
                index = self.worker.get_default_view_presentation()
                logger.info(f"Card ke-{index + 1} dipilih")
                dialog = CameraSettingsForm( (index + 1), self.worker)
                old_virtual_status = self.worker.virtual_status
                self.worker.virtual_status = False
                if dialog.exec():
                    logger.info("Dialog closed with OK")
                    self.worker.virtual_status = old_virtual_status
                else:
                    logger.info("Dialog canceled")
                    self.worker.virtual_status = old_virtual_status

            else:
                index = parent_layout.indexOf(self)
                logger.info(f"Card ke-{index + 1} dipilih")
                dialog = CameraSettingsForm( (index + 1), self.worker)
                old_virtual_status = self.worker.virtual_status
                self.worker.virtual_status = False
                if dialog.exec():
                    logger.info("Dialog closed with OK")
                    self.worker.virtual_status = old_virtual_status
                else:
                    logger.info("Dialog canceled")
                    self.worker.virtual_status = old_virtual_status

        def set_associated_map(self, map_data):
            self.associated_map = map_data

        def set_worker_and_index(self, worker, index):
            """Set the worker, index, and initial state for the play/pause button."""
            self.worker = worker
            self.index = index + 1

            if self.worker:
                self.play_button.setEnabled(True)
                # Read initial config from the worker
                self.view_config = self.worker.views_config[self.index]
                initial_pause_state = self.view_config.get("pause_view", True)
                self.set_pause_state(initial_pause_state)  # Set initial state based on worker config
            else:
                self.play_button.setEnabled(False)

        def set_pause_state(self, is_paused):
            self.pause_view = is_paused
            self.update_play_button_icon()

        def update_play_button_icon(self):
            if self.pause_view:
                self.play_button.setIcon(get_icon("play_dark"))
                self.play_button.setToolTip("Play View")
            else:
                self.play_button.setIcon(get_icon("pause_dark"))
                self.play_button.setToolTip("Pause View")

        def toggle_play(self):
            if self.worker.generate8K[self.index]:
                QMessageBox.information(self, "Information", "Can't resume video in 8K mode")
            else:
                if self.worker is None or self.index == -1:
                    return

                # Toggle the state of pause_view
                new_state = not self.pause_view
                self.set_pause_state(new_state)
                self.pause_resume_specific_view(self.index, status=new_state)

        def pause_resume_specific_view(self, index_view, status=False):
            self.worker.update_json_pause_resume_view(index_view, status)

    def _on_view_state_changed(self, index, new_status):
        if 0 <= index <= len(self.cards):
            # Perintahkan kartu yang benar untuk memperbarui state-nya
            self.cards[index - 1].set_pause_state(new_status)

    def update_device_list(self, limit, reset_all=False, set_viewcard=None):
        """
        Memperbarui daftar device card dengan lebih robust, menangani kasus di mana
        set_viewcard berada di luar jangkauan card yang ada saat ini.
        """
        if reset_all:
            for card in self.cards:
                self.main_layout.removeWidget(card)
                card.setParent(None)
            self.cards = []
        # FIX: Jika set_viewcard diminta dan card tersebut belum ada,
        # kita harus memastikan 'limit' cukup besar untuk membuatnya.
        if set_viewcard is not None and set_viewcard >= len(self.cards):
            limit = set_viewcard + 1

        current_card_count = len(self.cards)

        # --- Bagian 1: Sinkronisasi Jumlah Card (Tambah/Kurang) ---

        # Jika limit lebih besar, kita perlu MENAMBAH card baru
        if limit > current_card_count:
            # Hapus 'stretch' di akhir jika ada, agar card baru bisa ditambahkan
            item = self.main_layout.takeAt(self.main_layout.count() - 1)
            if item and not item.spacerItem():
                self.main_layout.addItem(item)

            for i in range(current_card_count, limit):
                card = self.DeviceCard(f"VIEW {i + 1}", self, self.worker)
                card.label.setStyleSheet("""
                    QLabel {
                        background: transparent;
                        font-size: 14px;
                        font-weight: bold;
                    }
                """)
                card.moved_up.connect(self.move_card_up)
                card.moved_down.connect(self.move_card_down)

                self.main_layout.addWidget(card)
                self.cards.append(card)

        # Jika limit lebih kecil, kita perlu MENGHAPUS card berlebih
        elif limit < current_card_count:
            for _ in range(current_card_count - limit):
                card_to_remove = self.cards.pop()
                self.main_layout.removeWidget(card_to_remove)
                card_to_remove.deleteLater()

        # --- Bagian 2: Atur Visibilitas Card ---

        # Setelah jumlah card sesuai, atur mana yang terlihat
        if set_viewcard is not None:
            for i, card in enumerate(self.cards):
                # Tampilkan hanya card yang cocok, sembunyikan sisanya
                card.setVisible(i == set_viewcard)
        else:
            # Jika tidak dalam mode set_viewcard, pastikan semua terlihat
            for card in self.cards:
                card.setVisible(True)

        # --- Bagian 3: Perbarui State & Layout ---

        # Selalu perbarui judul dan state semua card yang ada
        for i, card in enumerate(self.cards):
            card.update_title(f"VIEW {i + 1}")
            if self.worker:
                card.set_worker_and_index(self.worker, i)

        # Hapus semua stretch yang mungkin ada untuk menghindari duplikasi
        for i in reversed(range(self.main_layout.count())):
            item = self.main_layout.itemAt(i)
            if item and item.spacerItem():
                self.main_layout.removeItem(item)

        # Tambahkan satu stretch baru di paling akhir untuk mendorong card ke atas
        self.main_layout.addStretch()

    def set_worker(self, worker):
        if worker is not None:
            self.worker = worker
            self.worker.view_state_changed.connect(self._on_view_state_changed)
            for i, card in enumerate(self.cards):
                if i < len(worker.maps):
                    card.set_associated_map(worker.maps[i])
                card.set_worker_and_index(worker, i)

    def reset_device_list(self):
        for card in self.cards:
            self.main_layout.removeWidget(card)
        for i, card in enumerate(self.cards):
            self.main_layout.insertWidget(i, card)
        self.main_layout.addStretch()

    def move_card_up(self, card_name):
        self._move_card(card_name, direction=-1)

    def move_card_down(self, card_name):
        self._move_card(card_name, direction=1)

    def _move_card(self, card_name, direction):
        current_index = next((i for i, c in enumerate(self.cards) if c.objectName() == card_name), None)
        if current_index is None:
            return
        new_index = current_index + direction
        if 0 <= new_index < len(self.cards):
            self.cards[current_index], self.cards[new_index] = self.cards[new_index], self.cards[current_index]
            if self.worker:
                self.worker.maps[current_index], self.worker.maps[new_index] = self.worker.maps[new_index], \
                self.worker.maps[current_index]
                self.worker.swap_cache_and_files_images(current_index + 1, new_index + 1)
                self.update_json_order(current_index + 1, new_index + 1)
                self.worker.reload_views_config()
                self.worker.check_pause_8K_first()

            if self.worker.view_mode == "discussion_mode":
                self.update_device_list(len(self.cards), reset_all=True)
            else:
                self.update_device_list(9, reset_all=True, set_viewcard=self.worker.get_default_view_presentation())

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        source_name = event.mimeData().text()
        source_widget = self.findChild(self.DeviceCard, source_name)

        if source_widget and source_widget in self.cards:
            pos = event.position().toPoint()
            new_index = None
            for i in range(len(self.cards)):
                widget = self.cards[i]
                if pos.y() < widget.geometry().center().y():
                    new_index = i
                    break
            if new_index is None:
                new_index = len(self.cards) - 1

            old_index = self.cards.index(source_widget)
            if new_index != old_index:
                self.cards.pop(old_index)
                self.cards.insert(new_index, source_widget)
                if self.worker:
                    self.worker.maps[old_index], self.worker.maps[new_index] = \
                        self.worker.maps[new_index], self.worker.maps[old_index]
                    self.worker.swap_cache_and_files_images(old_index + 1, new_index + 1)
                    self.update_json_order(old_index + 1, new_index + 1)
                    self.worker.reload_views_config()
                    self.worker.check_pause_8K_first()
                self.update_device_list(len(self.cards), reset_all=True)

            event.accept()
        else:
            event.ignore()

    def update_json_order(self, old_index, new_index):
        cache_dir = self.worker.get_cache_dir_for_frame()
        json_file = os.path.join(cache_dir, "views_config.json")
        try:
            with open(json_file, "r") as file:
                config_data = json.load(file)

            placement_camera = config_data["placement_camera"]
            config_data_by_placement_camera = config_data[placement_camera]
            views_config = config_data_by_placement_camera.get("views_config", [])

            # Ensure the indices are valid
            if 0 <= old_index < len(views_config) and 0 <= new_index < len(views_config):
                # Swap the items at old_index and new_index
                views_config[old_index], views_config[new_index] = views_config[new_index], views_config[old_index]

                # Save the updated config data back to the file
                with open(json_file, "w") as file:
                    json.dump(config_data, file, indent=5)
                logger.info(f"Successfully swapped items at indices {old_index} and {new_index}.")
            else:
                logger.error(f"Invalid indices: old_index={old_index}, new_index={new_index}")
        except Exception as e:
            logger.error(f"Error updating JSON: {e}")
