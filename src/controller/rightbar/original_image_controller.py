from PySide6.QtCore import QObject, Signal
import logging
from src.models.rightbar.view_list_model import ViewListModel

logger = logging.getLogger(__name__)


class OriginalImageController(QObject):

    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        # self._connect_signals()

    # def _connect_signals(self):
    #     self.ui.btn_left.clicked.connect(self.rotate_left)
    #     self.ui.btn_right.clicked.connect(self.rotate_right)
    #
    # def rotate_left(self):
    #
    # def rotate_right(self):


