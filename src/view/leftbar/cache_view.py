from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


class CachePanel(QWidget):
    """
    Panel untuk Camera Orientation.
    Expose:
        self.btn_reset
        self.btn_export
        self.btn_import
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("cachePanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 20)
        layout.setSpacing(8)

        # Title
        title = QLabel("Cache Features")
        title.setStyleSheet(StyleManager.LABEL_MENU_STYLE)

        # Buttons (Ikon + Label)
        self.btn_reset = QPushButton("   Reset Cache")
        self.btn_reset.setToolTip(TooltipManager.CACHE_RESET)
        self.btn_export = QPushButton("   Export Cache")
        self.btn_export.setToolTip(TooltipManager.CACHE_EXPORT)
        self.btn_import = QPushButton("   Import Cache")
        self.btn_import.setToolTip(TooltipManager.CACHE_IMPORT)

        # Set icons + styles
        button_info = [
            (self.btn_reset, "reset_all"),
            (self.btn_export, "export"),
            (self.btn_import, "import"),
        ]

        for btn, icon_key in button_info:
            btn.setIcon(get_icon(icon_key))
            btn.setIconSize(QSize(20, 20))
            btn.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE
                + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)

        # Layout order
        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(self.btn_reset)
        layout.addWidget(self.btn_export)
        layout.addWidget(self.btn_import)
        layout.addStretch()

        # width sesuai desain lama
        self.setFixedWidth(235)
