from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox, QDoubleSpinBox,
    QGroupBox, QLineEdit, QGridLayout, 
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager
from src.controller.components.mouse_event_frame_controller import ClickableLabelFisheyeOriginal



class AnypointSettingsPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("anypointPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(12)

        # === Title: View Settings ===
        title_view = QLabel(" Anypoint Settings")
        title_view.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_view)

        # === Dropdown "View Limit" ===
        self.combo_limit_anypoint = QComboBox()
        self.combo_limit_anypoint.setStyleSheet(StyleManager.generate_combo_purple_style())
        # self.combo_limit_anypoint.addItems(
        #     ["View 1", "View 2", "View 3", "View 4", "View 5", "View 6", "View 7", "View 8", "View 9"])
        self.combo_limit_anypoint.setFixedWidth(400)
        self.combo_limit_anypoint.setToolTip(TooltipManager.VIEW_LIMIT)
        main_layout.addWidget(self.combo_limit_anypoint, alignment=Qt.AlignHCenter)
        main_layout.addSpacing(8)

        # Label Video
        title_view = QLabel(" Original Image")
        title_view.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_view)

        # Container item
        item_image = QWidget()
        item_layout_image = QHBoxLayout(item_image)
        item_layout_image.setContentsMargins(8, 8, 8, 8)
        item_layout_image.setSpacing(12)

        # Thumbnail placeholder
        self.thumbnail_original_fisheye = QLabel()
        self.thumbnail_original_fisheye = ClickableLabelFisheyeOriginal()
        self.thumbnail_original_fisheye.setFixedSize(325, 246)
        self.thumbnail_original_fisheye.setStyleSheet(
            "background-color: #333; border: 1px solid #555;")
        self.thumbnail_original_fisheye.setAlignment(Qt.AlignCenter)
        self.thumbnail_original_fisheye.setText("🖼️")
        item_layout_image.addWidget(self.thumbnail_original_fisheye)

        main_layout.addWidget(item_image)

        # === AnyPoint Modes ===
        title_anypoint_modes = QLabel(" Anypoint Modes")
        title_anypoint_modes.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_anypoint_modes)

        group_anypoint = QGroupBox()
        group_anypoint.setFixedWidth(400)
        group_anypoint.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(8)

        self.btn_mode_car = QPushButton("Car Mode")
        self.btn_mode_car.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        self.btn_mode_car.setChecked(True)
        self.btn_mode_car.setToolTip(TooltipManager.MODE_CAR)

        self.btn_mode_tube = QPushButton("Tube Mode")
        self.btn_mode_tube.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
        )
        self.btn_mode_tube.setToolTip(TooltipManager.MODE_TUBE)

        mode_layout.addWidget(self.btn_mode_car)
        mode_layout.addWidget(self.btn_mode_tube)
        group_anypoint.setLayout(mode_layout)
        main_layout.addWidget(group_anypoint, alignment=Qt.AlignHCenter)

        # === Parameter Settings ===
        title_param = QLabel(" Parameter Settings")
        title_param.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_param)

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

        self.btn_up = QPushButton()
        self.btn_left = QPushButton()
        self.btn_front = QPushButton()
        self.btn_right = QPushButton()
        self.btn_down = QPushButton()

        directions = [
            ("up_", self.btn_up, TooltipManager.NAV_UP),
            ("left", self.btn_left, TooltipManager.NAV_LEFT),
            ("front", self.btn_front, TooltipManager.NAV_FRONT),
            ("right", self.btn_right, TooltipManager.NAV_RIGHT),
            ("down", self.btn_down, TooltipManager.NAV_DOWN)
        ]

        for name, btn, tooltip in directions:
            btn.setIcon(get_icon(name))
            btn.setToolTip(tooltip)
            btn.setStyleSheet(StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)

        self.btn_up.setChecked(True)
        param_setting_btn_layout.addWidget(self.btn_up)
        param_setting_btn_layout.addWidget(self.btn_left)
        param_setting_btn_layout.addWidget(self.btn_front)
        param_setting_btn_layout.addWidget(self.btn_right)
        param_setting_btn_layout.addWidget(self.btn_down)

        group_layout.addLayout(param_setting_btn_layout)

        # --- Grid input (x, y, Alpha, Beta, Zoom) ---
        grid_layout = QGridLayout()
        grid_layout.setSpacing(8)

        rows = [
            ("x", "crop top", "x", "crop_top", TooltipManager.PARAM_X, TooltipManager.PARAM_CROP_TOP),
            ("y", "crop bottom", "y", "crop_bottom", TooltipManager.PARAM_Y, TooltipManager.PARAM_CROP_BOTTOM),
            ("Alpha", "crop left", "alpha", "crop_left", TooltipManager.PARAM_ALPHA, TooltipManager.PARAM_CROP_LEFT),
            ("Beta", "crop right", "beta", "crop_right", TooltipManager.PARAM_BETA, TooltipManager.PARAM_CROP_RIGHT),
            ("Zoom", "rotate original", "zoom", "rotate_original", TooltipManager.PARAM_ZOOM,
             TooltipManager.PARAM_ROTATE),

            # baris tambahan: hanya kanan
            (None, "rotate anypoint", None, "rotate_anypoint", None, TooltipManager.PARAM_ROTATE),
        ]

        self.anypoint_spin = {}  # key -> QDoubleSpinBox
        self.anypoint_label = {}  # key -> QLabel

        for row_idx, (left_label, right_label, left_key, right_key, left_tip, right_tip) in enumerate(rows):

            # ===== LEFT (optional) =====
            if left_label is not None and left_key is not None:
                left_lbl = QLabel(left_label)
                left_spinbox = QDoubleSpinBox()
                left_spinbox.setStyleSheet(StyleManager.generate_spinbox_style())
                left_spinbox.setDecimals(2)
                left_spinbox.setRange(-8000.0, 8000.0)
                left_spinbox.setSingleStep(0.1)
                if left_tip:
                    left_spinbox.setToolTip(left_tip)

                # Add to dict (left)
                self.anypoint_label[left_key] = left_lbl
                self.anypoint_spin[left_key] = left_spinbox

                # Add to grid (left)
                grid_layout.addWidget(left_lbl, row_idx, 0)
                grid_layout.addWidget(QLabel(":"), row_idx, 1)
                grid_layout.addWidget(left_spinbox, row_idx, 2)
            else:
                # kosongkan kolom kiri (biar layout rapi)
                grid_layout.addWidget(QLabel(""), row_idx, 0)
                grid_layout.addWidget(QLabel(""), row_idx, 1)
                grid_layout.addWidget(QLabel(""), row_idx, 2)

            # ===== RIGHT (always) =====
            right_lbl = QLabel(right_label if right_label is not None else "")
            right_spinbox = QDoubleSpinBox()
            right_spinbox.setStyleSheet(StyleManager.generate_spinbox_style())
            right_spinbox.setDecimals(2)
            right_spinbox.setRange(0, 360)
            right_spinbox.setSingleStep(1)
            if right_tip:
                right_spinbox.setToolTip(right_tip)

            # Add to dict (right) - hanya kalau key valid
            if right_key is not None:
                self.anypoint_label[right_key] = right_lbl
                self.anypoint_spin[right_key] = right_spinbox

            # Add to grid (right)
            grid_layout.addWidget(right_lbl, row_idx, 3)
            grid_layout.addWidget(QLabel(":"), row_idx, 4)
            grid_layout.addWidget(right_spinbox, row_idx, 5)

            # Special case: Zoom
            if left_key == "zoom":
                self.anypoint_spin["zoom"].setRange(0.1, 10.0)
                self.anypoint_spin["zoom"].setValue(1.0)

        group_layout.addLayout(grid_layout)

        # set layout ke group_param
        group_param.setLayout(group_layout)
        main_layout.addWidget(group_param, alignment=Qt.AlignHCenter)

        # === Edit Label Group Box ===
        title_edit_label = QLabel(" Edit Label ")
        title_edit_label.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_edit_label)
        group_edit = QGroupBox()
        group_edit.setStyleSheet(StyleManager.MEDIA_BOX_STYLE)
        group_edit.setFixedWidth(400)

        edit_layout = QVBoxLayout()
        edit_layout.setSpacing(6)

        # Label Name
        name_layout = QHBoxLayout()
        name_layout.setSpacing(6)
        name_label = QLabel("Label Name:")
        name_label.setStyleSheet("color: #fff; font-size: 14px;")
        name_layout.addWidget(name_label)
        self.name_input = QLineEdit()
        self.name_input.setMaxLength(13)
        self.name_input.setStyleSheet("background-color: #333; color: white; border: 1px solid #555; padding: 2px;")
        self.name_input.setToolTip(TooltipManager.LABEL_NAME)
        name_layout.addWidget(self.name_input)
        self.save_btn = QPushButton("Save")
        self.save_btn.setStyleSheet(StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)
        self.save_btn.setToolTip(TooltipManager.LABEL_CONFIRM)
        name_layout.addWidget(self.save_btn)
        edit_layout.addLayout(name_layout)

       # Font Size & Position (dengan ComboBox)
        font_pos_layout = QHBoxLayout()
        font_pos_layout.setSpacing(6)

        # --- Font Size Combo ---
        font_size_label = QLabel("font size :")
        font_size_label.setStyleSheet("color: #fff; font-size: 14px;")
        font_pos_layout.addWidget(font_size_label)

        self.font_size_input = QDoubleSpinBox()
        self.font_size_input.setFixedWidth(80)
        self.font_size_input.setRange(10, 24)
        self.font_size_input.setSingleStep(1)
        self.font_size_input.setValue(10)
        self.font_size_input.setSuffix(" px")
        self.font_size_input.setDecimals(0)
        self.font_size_input.setStyleSheet(StyleManager.generate_spinbox_style() +
                                           "padding: 2px 6px; font-size: 14px; min-width: 30px;"
                                           )
        font_pos_layout.addWidget(self.font_size_input)

        # --- Position Combo ---
        pos_label = QLabel("position :")
        pos_label.setStyleSheet("color: #fff; font-size: 14px;")
        font_pos_layout.addWidget(pos_label)

        self.position_combo = QComboBox()
        self.position_combo.addItems(["Center",
                                      "Top",
                                      "Top Right",
                                      "Top Left",
                                      "Bottom",
                                      "Bottom Left",
                                      "Bottom Right"]
                                     )
        self.position_combo.setCurrentText("Center")
        self.position_combo.setEditable(False)
        self.position_combo.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            "padding: 2px 6px; font-size: 14px; min-width: 60px;"
        )
        self.position_combo.setToolTip(TooltipManager.LABEL_POSITION)
        font_pos_layout.addWidget(self.position_combo)

        edit_layout.addLayout(font_pos_layout)
        group_edit.setLayout(edit_layout)
        main_layout.addWidget(group_edit, alignment=Qt.AlignHCenter)
         # === Flip View
        title_flip_view = QLabel(" Flip View ")
        title_flip_view.setStyleSheet(StyleManager.LABEL_MENU_STYLE)   
        main_layout.addWidget(title_flip_view)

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
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DANGER_STYLE
        )
        self.btn_reset.setToolTip(TooltipManager.FLIP_RESET)

        mode_flip.addWidget(self.btn_flip_horizontal)
        mode_flip.addWidget(self.btn_flip_vertical)
        mode_flip.addWidget(self.btn_reset)
        group_flip.setLayout(mode_flip)
        main_layout.addWidget(group_flip, alignment=Qt.AlignHCenter)

        main_layout.addStretch()