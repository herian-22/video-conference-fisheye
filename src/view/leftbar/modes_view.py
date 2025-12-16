from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout , QLabel, QPushButton, QComboBox, QDoubleSpinBox, QGroupBox
from PySide6.QtCore import QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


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
        self.btn_discussion_mode = QPushButton("   Discussion Mode")
        self.btn_global_mode = QPushButton("   Global Mode")
        self.btn_patrol_mode = QPushButton("   Patrol Mode")
        self.btn_presentation_mode = QPushButton("   Presentation Mode")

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
        title_panorama = QLabel("Show Panorama")
        title_panorama.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(title_panorama)
        layout.addSpacing(4)  # ← Tambahkan spasi setelah judul ini juga!

        self.btn_hide_show_panorama = QPushButton("   Panorama Show")
        self.btn_switch_panorama = QPushButton("   Switch Panorama")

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
        title_label_configuration = QLabel("Label Configuration")
        title_label_configuration.setStyleSheet(
            StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(title_label_configuration)
        layout.addSpacing(4)

        self.btn_view_label = QPushButton("   View Label Show")
        self.btn_reset_label = QPushButton("   Reset Label Default")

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
        self.title_label_panorama = QLabel("Panorama Configuration")
        self.title_label_panorama.setStyleSheet(
            StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(self.title_label_panorama)
        layout.addSpacing(4)
        self.title_label_panorama.hide()
        
        self.panorama_group = QGroupBox()
        self.panorama_group.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)

        panorama_layout = QVBoxLayout()
        self.panorama_value_label = QLabel("Panorama Height Value : ")
        self.panorama_value = QDoubleSpinBox()
        self.panorama_value.setStyleSheet(StyleManager.generate_spinbox_style())
        panorama_layout.addWidget(self.panorama_value_label)
        panorama_layout.addWidget(self.panorama_value)
        
        self.panorama_group.setLayout(panorama_layout)
        self.panorama_group.hide()
        layout.addWidget(self.panorama_group)

        # === Section: main value ===
        self.title_label_main_view = QLabel("Main View")
        self.title_label_main_view.setStyleSheet(
            StyleManager.CAMERA_PANEL_TITLE_STYLE)
        layout.addWidget(self.title_label_main_view)
        layout.addSpacing(4)
        self.title_label_main_view.hide()
        
        self.main_view_group = QGroupBox()
        self.main_view_group.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)

        main_view_layout = QVBoxLayout()
        self.main_view_value_label = QLabel("Main Width Value : ")
        self.main_view_value = QDoubleSpinBox()
        self.main_view_value.setStyleSheet(StyleManager.generate_spinbox_style())
        main_view_layout.addWidget(self.main_view_value_label)
        main_view_layout.addWidget(self.main_view_value)
        
        self.main_view_group.setLayout(main_view_layout)
        self.main_view_group.hide()
        layout.addWidget(self.main_view_group)

        self.setLayout(layout)

        layout.addStretch()

        self.setFixedWidth(235)