from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QGroupBox, QLineEdit, QGridLayout, QComboBox, QDoubleSpinBox
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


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
        self.thumbnail = QLabel()
        self.thumbnail.setFixedSize(320, 220)
        self.thumbnail.setStyleSheet("background-color: #333; border: 1px solid #555;")
        self.thumbnail.setAlignment(Qt.AlignCenter)
        self.thumbnail.setText("🖼️")
        item_layout.addWidget(self.thumbnail)

        main_layout.addWidget(item_widget)
        
        # ======== Tombol Rotasi =========

        mode_widget = QWidget()
        mode_layout = QHBoxLayout(mode_widget)
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.setSpacing(6)
        mode_layout.setAlignment(Qt.AlignCenter)
        mode_widget.setFixedWidth(320)

        self.btn_left = QPushButton("Increase")
        self.btn_left.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        # self.btn_left.setIcon(get_icon("open"))
        self.btn_left.setToolTip(TooltipManager.ROTATE_INC)

        self.rotate_input = QDoubleSpinBox()
        self.rotate_input.setRange(-360, 360)
        self.rotate_input.setSingleStep(10)
        self.rotate_input.setValue(0)
        self.rotate_input.setSuffix("°")
        self.rotate_input.setDecimals(0)
        self.rotate_input.setStyleSheet(StyleManager.generate_spinbox_style())
        self.rotate_input.setMinimumWidth(70)
        self.rotate_input.setToolTip(TooltipManager.ROTATE_INPUT)

        self.btn_right = QPushButton("Decrease")
        self.btn_right.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        # self.btn_right.setIcon(get_icon("rotate_right"))
        self.btn_right.setToolTip(TooltipManager.ROTATE_DEC)


        mode_layout.addWidget(self.btn_left)
        mode_layout.addWidget(self.rotate_input)
        mode_layout.addWidget(self.btn_right)


        main_layout.addWidget(mode_widget, 0, Qt.AlignCenter)

        main_layout.addStretch()
        self.setMinimumWidth(300)