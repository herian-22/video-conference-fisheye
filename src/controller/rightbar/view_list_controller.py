from PySide6.QtCore import QObject, Signal
import logging
from src.models.rightbar.view_list_model import ViewListModel

logger = logging.getLogger(__name__)


class ViewListController(QObject):
    """
        Connects ViewListPanel (View) and ViewListModel (Model).
        Acts as a central notifier.
    """
    limit_changed = Signal()
    limit_selected = Signal(int)
    pause_trigger = Signal(int)
    move_trigger = Signal(int, int)
    config_view_trigger = Signal(int)

    def __init__(self, ui):
        super().__init__()
        self.model = ViewListModel()
        self.ui = ui

        self.ui.populate_limit_combo(
            self.model.limit_texts,
            self.model.current_limit_text
        )

        self.views_config = None
        self.update_view_display()
        self._connect_signals()
        logger.info("ViewListController initialized")

    def _connect_signals(self):
        """Connecting View signals to Controller handlers and Model to View."""
        try:
            # 1. View -> Controller: When the ComboBox is changed
            self.ui.combo_limit.currentTextChanged.connect(self.handle_limit_changed)

            """ 
                2. Controller -> Controller: When data in the Controller is changed (set_limit),
                it emits its own data_changed signal, which is connected to the
                update_view_display method in the Controller itself.
            """
            self.limit_changed.connect(self.update_view_display)
            self.ui.sig_pause.connect(self.on_signal_pause)
            self.ui.sig_move.connect(self.on_signal_move)
            self.ui.sig_config.connect(self.on_signal_config_view)

            logger.info("Signals connected successfully")
        except Exception as e:
            logger.error(f"Error connecting signals: {e}")

    def on_signal_pause(self, view_number):
        self.pause_trigger.emit(view_number+1)

    def on_signal_move(self, view_number, direction):
        self.move_trigger.emit(view_number, direction)

    def on_signal_config_view(self, view_number):
        self.config_view_trigger.emit(view_number)

    def set_initial_limit(self, new_limit_text: str, views_config):
        """
        Metode yang dipanggil oleh sumber eksternal untuk mengatur limit tampilan.
        Menerima teks lengkap ComboBox (e.g., "View Limit 6").
        """
        self.views_config = views_config
        self.ui.set_limit_combo_text(new_limit_text)
        self.handle_limit_changed(new_limit_text)
        self.update_view_display()

    def handle_limit_changed(self, text: str):
        """Handler for ComboBox limit changes in View."""
        try:
            is_changed = self.model.set_limit_by_text(text)
            if is_changed:
                selected_id_int = self.model.get_limit_count_by_text(text)
                self.limit_selected.emit(selected_id_int)
                self.limit_changed.emit()
        except Exception as e:
            logger.error(f"Error handling limit change: {e}")

    def update_view_display(self):
        """
            Retrieves processed data from the Model and passes it to the View.
            Called when the Model emits the data_changed signal.
        """
        views_to_display = self.model.get_filtered_views()
        self.update_view_list(views_to_display)
        logger.info(f"View list updated with {len(views_to_display)} items.")

    def update_view_list(self, views_data):
        """
        Memperbarui daftar view berdasarkan data dari Model (melalui Controller).
        """
        # Hapus semua widget yang ada di container
        while self.ui.view_list_layout.count():
            item = self.ui.view_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Tambahkan view yang sesuai
        for view_data in views_data:
            # Gunakan 'name' dari data model (yang sudah diproses/difilter)
            view_item = self.ui.create_view_item(view_data["name"], self.views_config)
            self.ui.view_list_layout.addWidget(view_item)

        # Tambahkan stretch/spacer setelah daftar untuk menjaga tata letak
        self.ui.view_list_layout.addStretch()

    def handle_limit_changed(self, text: str):
        try:
            is_changed = self.model.set_limit_by_text(text)
            if is_changed:
                # Kirim angka limit (misal: "View Limit 6" -> 6)
                selected_id_int = self.model.get_limit_count_by_text(text)
                self.limit_selected.emit(selected_id_int)  # Ini akan mengirim angka 6
                self.limit_changed.emit()
        except Exception as e:
            logger.error(f"Error handling limit change: {e}")