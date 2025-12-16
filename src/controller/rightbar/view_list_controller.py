from PySide6.QtCore import QObject
import logging
from src.models.rightbar.view_list_model import ViewListModel

logger = logging.getLogger(__name__)


class ViewListController(QObject):
    """
    Connecting ViewListPanel (View) and ViewListModel (Model).
    """
    def __init__(self, view):
        super().__init__()
        self.model = ViewListModel()
        self.view = view

        self.view.populate_limit_combo(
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
            self.view.combo_limit.currentTextChanged.connect(self.handle_limit_changed)

            # 2. Model -> Controller: When data in the Model changes,
            # The Controller will notify the View to update.
            self.model.data_changed.connect(self.update_view_display)

            logger.info("Signals connected successfully")
        except Exception as e:
            logger.error(f"Error connecting signals: {e}")

    def handle_limit_changed(self, text):
        """Handler for ComboBox limit changes in View."""
        try:
            logger.info(f"Limit change requested: {text}")
            self.model.set_limit_by_text(text)
            selected_id_int = self.model.get_limit_count_by_text(text)
            print(selected_id_int)
        except Exception as e:
            logger.error(f"Error handling limit change: {e}")

    def update_view_display(self):
        """
            Retrieves processed data from the Model and passes it to the View.
            Called when the Model emits the data_changed signal.
        """
        views_to_display = self.model.get_filtered_views()
        self.view.update_view_list(views_to_display)
        logger.info(f"View list updated with {len(views_to_display)} items.")