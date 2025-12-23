from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, 
    QGroupBox, QLineEdit, QGridLayout, QDoubleSpinBox
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


class ViewPanoramaSettingPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("viewPanoramaSettingPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(2)
 
        # === Title: Limit View ===
        title_limit = QLabel("Panorama Setting")
        title_limit.setStyleSheet(StyleManager.LABEL_MENU_STYLE )
        main_layout.addWidget(title_limit)


        # =============== ITEM VIDEO STATIS ===============
        # Container item
        item_widget = QWidget()
        item_layout = QHBoxLayout(item_widget)
        item_layout.setContentsMargins(8, 8, 8, 8)
        item_layout.setSpacing(12)

        # Thumbnail placeholder
        self.thumbnail_panorama = QLabel()
        self.thumbnail_panorama.setFixedSize(400, 300)
        self.thumbnail_panorama.setStyleSheet(
            "background-color: #333; border: 1px solid #555;")
        self.thumbnail_panorama.setAlignment(Qt.AlignCenter)
        self.thumbnail_panorama.setText("🖼️")
        item_layout.addWidget(self.thumbnail_panorama)

        main_layout.addWidget(item_widget)
        
        # === Parameter Settings ===
        title_param = QLabel(" Parameter Settings")
        title_param.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_param)
        main_layout.addSpacing(8)

        group_param = QGroupBox()
        group_param.setStyleSheet(StyleManager.MEDIA_BOX_STYLE)
        group_param.setFixedWidth(400)

        # layout for group param
        group_layout = QVBoxLayout()
        group_layout.setSpacing(10)
        group_layout.setContentsMargins(10, 10, 10, 10)

        # ---  navigasi button 
        param_setting_btn_layout = QHBoxLayout()
        param_setting_btn_layout.setSpacing(8)

        # --- Grid input (x, y, Alpha, Beta, Zoom) ---
        grid_layout = QGridLayout()
        grid_layout.setSpacing(8)

        rows = [
            ("Alpha Max", "crop top", "alpha_max", "crop_top", TooltipManager.PARAM_ALPHA,
             TooltipManager.PARAM_CROP_TOP),
            ("Alpha", "crop bottom", "alpha", "crop_bottom", TooltipManager.PARAM_ALPHA,
             TooltipManager.PARAM_CROP_BOTTOM),
            ("Beta", "crop left", "beta", "crop_left", TooltipManager.PARAM_BETA,
             TooltipManager.PARAM_CROP_LEFT),
            ("", "crop right", None, "crop_right", "", TooltipManager.PARAM_CROP_RIGHT),
        ]
        self.pano_spin = {}
        for row_idx, (left_label, right_label, left_key, right_key, left_tip, right_tip) in enumerate(rows):
            # ---- LEFT SIDE (col 0..2) ----
            grid_layout.addWidget(QLabel(left_label), row_idx, 0)
            grid_layout.addWidget(QLabel(":" if left_key is not None else ""), row_idx, 1)

            if left_key is not None:
                left_spin = QDoubleSpinBox()
                left_spin.setDecimals(2)
                left_spin.setRange(-9999.99, 9999.99)
                left_spin.setSingleStep(0.1)
                left_spin.setValue(0.0)
                if left_tip:
                    left_spin.setToolTip(left_tip)
                left_spin.setStyleSheet(StyleManager.generate_spinbox_style())
                grid_layout.addWidget(left_spin, row_idx, 2)
                self.pano_spin[left_key] = left_spin
            else:
                # kosongkan slot spinbox kiri supaya layout tetap 4 baris rapi
                grid_layout.addWidget(QLabel(""), row_idx, 2)

            # ---- RIGHT SIDE (col 3..5) ----
            grid_layout.addWidget(QLabel(right_label), row_idx, 3)
            grid_layout.addWidget(QLabel(":"), row_idx, 4)

            right_spin = QDoubleSpinBox()
            right_spin.setDecimals(2)
            right_spin.setRange(-9999.99, 9999.99)
            right_spin.setSingleStep(0.1)
            right_spin.setValue(0.0)
            right_spin.setToolTip(right_tip)
            right_spin.setStyleSheet(StyleManager.generate_spinbox_style())
            grid_layout.addWidget(right_spin, row_idx, 5)

            self.pano_spin[right_key] = right_spin
        grid_layout.addWidget(QLabel(right_label), row_idx, 3)
        grid_layout.addWidget(QLabel(":"), row_idx, 4)

        right_spin = QDoubleSpinBox()
        right_spin.setDecimals(2)
        right_spin.setRange(-9999.99, 9999.99)
        right_spin.setSingleStep(0.1)
        right_spin.setValue(0.0)
        right_spin.setToolTip(right_tip)
        right_spin.setStyleSheet(StyleManager.generate_spinbox_style())
        grid_layout.addWidget(right_spin, row_idx, 5)

        self.pano_spin[right_key] = right_spin

        group_layout.addLayout(grid_layout)


        # set layout ke group_param
        group_param.setLayout(group_layout)
        main_layout.addWidget(group_param, alignment=Qt.AlignHCenter)
        main_layout.addSpacing(8)

         # === Flip View
        title_flip_view = QLabel(" Flip View ")
        title_flip_view.setStyleSheet(StyleManager.LABEL_MENU_STYLE)   
        main_layout.addWidget(title_flip_view)
        main_layout.addSpacing(8)

        group_flip = QGroupBox()
        group_flip.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        group_flip.setFixedWidth(400)
        mode_flip = QHBoxLayout()
        mode_flip.setSpacing(8)

        self.btn_flip_horizontal = QPushButton("Horizontal")
        self.btn_flip_horizontal.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        self.btn_flip_horizontal.setChecked(True)
        self.btn_flip_horizontal.setIcon(get_icon("flip_h"))
        self.btn_flip_horizontal.setIconSize(QSize(16,16))
        self.btn_flip_horizontal.setToolTip(TooltipManager.FLIP_H)

        self.btn_flip_vertical = QPushButton("Vertical")
        self.btn_flip_vertical.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        self.btn_flip_vertical.setIcon(get_icon("flip_v"))
        self.btn_flip_vertical.setIconSize(QSize(16,16))
        self.btn_flip_vertical.setToolTip(TooltipManager.FLIP_V)
        self.btn_reset_flip = QPushButton("Reset")
        self.btn_reset_flip.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DANGER_STYLE
        )
        self.btn_reset_flip.setToolTip(TooltipManager.FLIP_RESET)

        mode_flip.addWidget(self.btn_flip_horizontal)
        mode_flip.addWidget(self.btn_flip_vertical)
        mode_flip.addWidget(self.btn_reset_flip)
        group_flip.setLayout(mode_flip)
        main_layout.addWidget(group_flip, alignment=Qt.AlignHCenter)

        main_layout.addStretch()
 
