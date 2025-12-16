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

    def __init__(self, ui):
        super().__init__()
        self.model = ViewListModel()
        self.ui = ui

        self.ui.populate_limit_combo(
            self.model.limit_texts,
            self.model.current_limit_text
        )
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

            logger.info("Signals connected successfully")
        except Exception as e:
            logger.error(f"Error connecting signals: {e}")

    def set_initial_limit(self, new_limit_text: str):
        """
        Metode yang dipanggil oleh sumber eksternal untuk mengatur limit tampilan.
        Menerima teks lengkap ComboBox (e.g., "View Limit 6").
        """
        self.ui.set_limit_combo_text(new_limit_text)
        self.handle_limit_changed(new_limit_text)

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
        self.ui.update_view_list(views_to_display)
        logger.info(f"View list updated with {len(views_to_display)} items.")