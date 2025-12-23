from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout , QLabel, QPushButton, QComboBox, QDoubleSpinBox, QGroupBox
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


class ModesPanel(QWidget):
    """
    Panel untuk Camera Orientation.
    Expose:
        self.btn_ori_mode
        self.btn_discussion_mode
        self.btn_global_mode
        self.btn_presentation_mode
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("modesView")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 20)
        # ← Ini mengatur jarak antar widget (termasuk tombol)
        layout.setSpacing(8)

        # === Section: Modes ===
        title = QLabel("Modes")
        title.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(title)
        layout.addSpacing(4)  # Spasi kecil setelah judul

        self.btn_ori_mode = QPushButton("   Original Mode")
        self.btn_ori_mode.setToolTip(TooltipManager.MODE_ORIGINAL)
        self.btn_discussion_mode = QPushButton("   Discussion Mode")
        self.btn_discussion_mode.setToolTip(TooltipManager.MODE_DISCUSSION)
        self.btn_global_mode = QPushButton("   Global Mode")
        self.btn_global_mode.setToolTip(TooltipManager.MODE_GLOBAL)
        self.btn_patrol_mode = QPushButton("   Patrol Mode")
        self.btn_patrol_mode.setToolTip(TooltipManager.MODE_PATROL)
        self.btn_presentation_mode = QPushButton("   Presentation Mode")
        self.btn_presentation_mode.setToolTip(TooltipManager.MODE_PRESENTATION)

        self.button_info = [
            (self.btn_ori_mode, "original_mode"),
            (self.btn_discussion_mode, "discussion_mode"),
            (self.btn_global_mode, "global_mode"),
            (self.btn_patrol_mode, "patrol_mode"),
            (self.btn_presentation_mode, "presentation_mode"),
        ]

        for btn, icon_key in self.button_info:
            btn.setIcon(get_icon(icon_key))
            btn.setIconSize(QSize(16, 16))
            btn.setCheckable(True)
            btn.setStyleSheet(StyleManager.CAMERA_OPTION_BUTTON_STYLE)

        self.btn_patrol_mode.setChecked(True)

        layout.addWidget(self.btn_ori_mode)
        layout.addWidget(self.btn_discussion_mode)
        layout.addWidget(self.btn_global_mode)
        layout.addWidget(self.btn_patrol_mode)
        layout.addWidget(self.btn_presentation_mode)

        # === Section: Show Panorama ===
        self.title_panorama = QLabel("Show Panorama")
        self.title_panorama.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(self.title_panorama)
        layout.addSpacing(4)  # ← Tambahkan spasi setelah judul ini juga!

        self.btn_hide_show_panorama = QPushButton("   Panorama Show")
        self.btn_hide_show_panorama.setToolTip(TooltipManager.PANO_SHOW)
        self.btn_switch_panorama = QPushButton("   Switch Panorama")
        self.btn_switch_panorama.setToolTip(TooltipManager.PANO_SWITCH)

        # Set icon & behavior
        self.btn_hide_show_panorama.setIcon(get_icon("visible"))
        self.btn_hide_show_panorama.setIconSize(QSize(16, 16))
        self.btn_hide_show_panorama.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_SUCCESS_STYLE
        )

        self.btn_switch_panorama.setIcon(get_icon("swap"))
        self.btn_switch_panorama.setIconSize(QSize(16, 16))
        # self.btn_swap.setCheckable(True)
        self.btn_switch_panorama.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE
            + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )

        layout.addWidget(self.btn_hide_show_panorama)
        layout.addWidget(self.btn_switch_panorama)
        # === Section: Label COnfiguration ===
        self.title_label_configuration = QLabel("Label Configuration")
        self.title_label_configuration.setStyleSheet(
            StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(self.title_label_configuration)
        layout.addSpacing(4)

        self.btn_view_label = QPushButton("   View Label Show")
        self.btn_view_label.setToolTip(TooltipManager.LABEL_SHOW)
        self.btn_reset_label = QPushButton("   Reset Label Default")
        self.btn_reset_label.setToolTip(TooltipManager.LABEL_RESET)

        # Set icon & behavior
        self.btn_view_label.setIcon(get_icon("visible"))
        self.btn_view_label.setIconSize(QSize(16, 16))
        self.btn_view_label.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_SUCCESS_STYLE
        )

        self.btn_reset_label.setIcon(get_icon("reset"))
        self.btn_reset_label.setIconSize(QSize(16, 16))
        self.btn_reset_label.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )

        layout.addWidget(self.btn_view_label)
        layout.addWidget(self.btn_reset_label)

        # === Section: panorama value ===
        self.title_vertical_threshold = QLabel("Vertical Threshold")
        self.title_vertical_threshold.setStyleSheet(
            StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(self.title_vertical_threshold)
        layout.addSpacing(4)
        self.title_vertical_threshold.hide()
        
        self.vertical_threshold_group = QGroupBox()
        self.vertical_threshold_group.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)

        vertical_threshold_layout = QVBoxLayout()
        self.vertical_threshold_value_label = QLabel("Vertical Threshold Value : ")
        self.vertical_threshold_value = QDoubleSpinBox()
        self.vertical_threshold_value.setRange(0.04, 0.98)
        self.vertical_threshold_value.setDecimals(2)
        self.vertical_threshold_value.setSingleStep(0.01)

        self.vertical_threshold_value.setStyleSheet(StyleManager.generate_spinbox_style())
        vertical_threshold_layout.addWidget(self.vertical_threshold_value_label)
        vertical_threshold_layout.addWidget(self.vertical_threshold_value)
        
        self.vertical_threshold_group.setLayout(vertical_threshold_layout)
        self.vertical_threshold_group.hide()
        layout.addWidget(self.vertical_threshold_group)

        # === Section: main value ===
        self.title_horizontal_threshold = QLabel("Horizontal Threshold")
        self.title_horizontal_threshold.setStyleSheet(
            StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(self.title_horizontal_threshold)
        layout.addSpacing(4)
        self.title_horizontal_threshold.hide()
        
        self.horizontal_threshold_group = QGroupBox()
        self.horizontal_threshold_group.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)

        horizontal_threshold_layout = QVBoxLayout()
        self.horizontal_threshold_value_label = QLabel("Horizontal Threshold Value : ")
        self.horizontal_threshold_value = QDoubleSpinBox()
        self.horizontal_threshold_value.setRange(0.25, 0.56)
        self.horizontal_threshold_value.setDecimals(2)
        self.horizontal_threshold_value.setSingleStep(0.01)
        self.horizontal_threshold_value.setStyleSheet(StyleManager.generate_spinbox_style())
        horizontal_threshold_layout.addWidget(self.horizontal_threshold_value_label)
        horizontal_threshold_layout.addWidget(self.horizontal_threshold_value)
        
        self.horizontal_threshold_group.setLayout(horizontal_threshold_layout)
        self.horizontal_threshold_group.hide()
        layout.addWidget(self.horizontal_threshold_group)

        self.setLayout(layout)

        layout.addStretch()

        self.setFixedWidth(235)