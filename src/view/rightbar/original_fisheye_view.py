from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QGroupBox, QLineEdit, QGridLayout, QComboBox
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class ViewOriginalImagePanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("viewOriginalPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(2)
 
        # === Title: Limit View ===
        title_limit = QLabel("Original Image")
        title_limit.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_limit)
        main_layout.addSpacing(8)

        # =============== ITEM VIDEO STATIS ===============
        # Container item
        item_widget = QWidget()
        item_layout = QHBoxLayout(item_widget)
        item_layout.setContentsMargins(8, 8, 8, 8)
        item_layout.setSpacing(12)

        # Thumbnail placeholder
        thumbnail = QLabel()
        thumbnail.setFixedSize(320, 220)
        thumbnail.setStyleSheet("background-color: #333; border: 1px solid #555;")
        thumbnail.setAlignment(Qt.AlignCenter)
        thumbnail.setText("🖼️")
        item_layout.addWidget(thumbnail)

        main_layout.addWidget(item_widget)
        
        # ======== Tombol Rotasi =========

        mode_widget = QWidget()
        mode_widget.setStyleSheet("align-center;")
        mode_layout = QHBoxLayout(mode_widget)
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.setSpacing(12)

        self.btn_left = QPushButton("Rotate Left")
        self.btn_left.setStyleSheet(
            StyleManager.BUTTON_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        self.btn_left.setIcon(get_icon("rotate_left"))
        self.btn_left.setToolTip("Rotate Left")


        self.btn_right = QPushButton("Rotate Right")
        self.btn_right.setStyleSheet(
            StyleManager.BUTTON_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        self.btn_right.setIcon(get_icon("rotate_right"))


        mode_layout.addWidget(self.btn_left)
        mode_layout.addStretch()
        mode_layout.addWidget(self.btn_right)


        main_layout.addWidget(mode_widget, 0, Qt.AlignCenter)

        main_layout.addStretch()
        self.setMinimumWidth(300)