from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox, QDoubleSpinBox,
    QGroupBox, QLineEdit, QGridLayout, 
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager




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
        self.combo_limit = QComboBox()
        self.combo_limit.setStyleSheet(StyleManager.generate_combo_purple_style())
        self.combo_limit.addItems(
            ["View 9", "View 6", "View 4", "View 2"])
        self.combo_limit.setFixedWidth(400)
        self.combo_limit.setToolTip(TooltipManager.VIEW_LIMIT)
        main_layout.addWidget(self.combo_limit, alignment=Qt.AlignHCenter)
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
        image_result = QLabel()
        image_result.setFixedSize(400, 220)
        image_result.setStyleSheet(
            "background-color: #333; border: 1px solid #555;")
        image_result.setAlignment(Qt.AlignCenter)
        image_result.setText("🖼️")
        item_layout_image.addWidget(image_result)

        main_layout.addWidget(item_image)

        

        # === AnyPoint Modes ===
        title_anypoint_modes = QLabel(" Anypoint Modes")
        title_anypoint_modes.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_anypoint_modes)

        group_anypoint = QGroupBox()
        group_anypoint.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        group_anypoint.setFixedWidth(400)
        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(8)

        btn_car = QPushButton("Car")
        btn_car.setFixedWidth(140)
        btn_car.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        btn_car.setChecked(True)
        btn_car.setToolTip(TooltipManager.MODE_CAR)

        btn_tube = QPushButton("Tube")
        btn_tube.setFixedWidth(140)
        btn_tube.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
        )
        btn_tube.setToolTip(TooltipManager.MODE_TUBE)

        mode_layout.addWidget(btn_car)
        mode_layout.addWidget(btn_tube)
        mode_layout.setAlignment(Qt.AlignCenter)
        group_anypoint.setLayout(mode_layout)
        group_anypoint.setAlignment(Qt.AlignCenter)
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

        btn_up = QPushButton()
        btn_left = QPushButton()
        btn_front = QPushButton()
        btn_right = QPushButton()
        btn_down = QPushButton()

        directions = [
            ("up_", btn_up, TooltipManager.NAV_UP),
            ("left", btn_left, TooltipManager.NAV_LEFT),
            ("front", btn_front, TooltipManager.NAV_FRONT),
            ("right", btn_right, TooltipManager.NAV_RIGHT),
            ("down", btn_down, TooltipManager.NAV_DOWN)
        ]

        for name, btn, tooltip in directions:
            btn.setIcon(get_icon(name))
            btn.setToolTip(tooltip)
            btn.setStyleSheet(StyleManager.BUTTON_BASE_SMALL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)

        btn_up.setChecked(True)
        param_setting_btn_layout.addWidget(btn_up)
        param_setting_btn_layout.addWidget(btn_left)
        param_setting_btn_layout.addWidget(btn_front)
        param_setting_btn_layout.addWidget(btn_right)
        param_setting_btn_layout.addWidget(btn_down)

        group_layout.addLayout(param_setting_btn_layout)

        # --- Grid input (x, y, Alpha, Beta, Zoom) ---
        grid_layout = QGridLayout()
        grid_layout.setSpacing(8)

        
        rows = [
            ("x", "crop top", TooltipManager.PARAM_X, TooltipManager.PARAM_CROP_TOP),
            ("y", "crop bottom", TooltipManager.PARAM_Y, TooltipManager.PARAM_CROP_BOTTOM),
            ("Alpha", "crop left", TooltipManager.PARAM_ALPHA, TooltipManager.PARAM_CROP_LEFT),
            ("Beta", "crop right", TooltipManager.PARAM_BETA, TooltipManager.PARAM_CROP_RIGHT),
            ("Zoom", "rotate original", TooltipManager.PARAM_ZOOM, TooltipManager.PARAM_ROTATE),
        ]

        for row_idx, (left_label, right_label, left_tip, right_tip) in enumerate(rows):
            # Left spinbox
            left_spinbox = QDoubleSpinBox()
            left_spinbox.setStyleSheet(StyleManager.generate_spinbox_style())  
            left_spinbox.setDecimals(2)
            left_spinbox.setRange(-1000.0, 1000.0)
            left_spinbox.setSingleStep(0.1)
            left_spinbox.setToolTip(left_tip)
            
            # Right spinbox
            right_spinbox = QDoubleSpinBox()
            right_spinbox.setStyleSheet(StyleManager.generate_spinbox_style())  
            right_spinbox.setDecimals(2)
            right_spinbox.setRange(-1000.0, 1000.0)
            right_spinbox.setSingleStep(0.1)
            right_spinbox.setToolTip(right_tip)
            
            # Tambahkan ke grid
            grid_layout.addWidget(QLabel(left_label), row_idx, 0)
            grid_layout.addWidget(QLabel(":"), row_idx, 1)
            grid_layout.addWidget(left_spinbox, row_idx, 2)
            grid_layout.addWidget(QLabel(right_label), row_idx, 3)
            grid_layout.addWidget(QLabel(":"), row_idx, 4)
            grid_layout.addWidget(right_spinbox, row_idx, 5)
            
            # Jika ingin style khusus untuk Zoom
            if left_label == "Zoom":
                left_spinbox.setStyleSheet(StyleManager.generate_spinbox_style())
                left_spinbox.setRange(0.1, 10.0)
                left_spinbox.setValue(1.0)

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
        name_input = QLineEdit()
        name_input.setStyleSheet("background-color: #333; color: white; border: 1px solid #555; padding: 2px;")
        name_input.setToolTip(TooltipManager.LABEL_NAME)
        name_layout.addWidget(name_input)
        confirm_btn = QPushButton("Confirm")
        confirm_btn.setStyleSheet(StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)
        confirm_btn.setToolTip(TooltipManager.LABEL_CONFIRM)
        name_layout.addWidget(confirm_btn)
        edit_layout.addLayout(name_layout)

       # Font Size & Position (dengan ComboBox)
        font_pos_layout = QHBoxLayout()
        font_pos_layout.setSpacing(6)

        # --- Font Size Combo ---
        font_size_label = QLabel("font size :")
        font_size_label.setStyleSheet("color: #fff; font-size: 14px;")
        font_pos_layout.addWidget(font_size_label)

        self.font_size_combo = QComboBox()
        self.font_size_combo.addItems(["10px", "12px", "14px", "16px"])
        self.font_size_combo.setCurrentText("12px")  # default
        self.font_size_combo.setEditable(False)
        self.font_size_combo.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            "padding: 2px 6px; font-size: 14px; min-width: 60px;"
        )
        self.font_size_combo.setToolTip(TooltipManager.LABEL_FONT_SIZE)
        font_pos_layout.addWidget(self.font_size_combo)

        # --- Position Combo ---
        pos_label = QLabel("position :")
        pos_label.setStyleSheet("color: #fff; font-size: 14px;")
        font_pos_layout.addWidget(pos_label)

        self.position_combo = QComboBox()
        self.position_combo.addItems(["small", "medium", "large", "center"])
        self.position_combo.setCurrentText("small")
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

        btn_flip_horizontal = QPushButton("Horizontal")
        btn_flip_horizontal.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        btn_flip_horizontal.setChecked(True)
        btn_flip_horizontal.setIcon(get_icon("flip_h"))
        btn_flip_horizontal.setIconSize(QSize(16,16))
        btn_flip_horizontal.setToolTip(TooltipManager.FLIP_H)

        btn_flip_vertical = QPushButton("Vertical")
        btn_flip_vertical.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        btn_flip_vertical.setIcon(get_icon("flip_v"))
        btn_flip_vertical.setIconSize(QSize(16,16))
        btn_flip_vertical.setToolTip(TooltipManager.FLIP_V)
        btn_reset = QPushButton("Reset")
        btn_reset.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DANGER_STYLE
        )
        btn_reset.setToolTip(TooltipManager.FLIP_RESET)

        mode_flip.addWidget(btn_flip_horizontal)
        mode_flip.addWidget(btn_flip_vertical)
        mode_flip.addWidget(btn_reset) 
        group_flip.setLayout(mode_flip)
        mode_flip.setAlignment(Qt.AlignCenter)
        group_flip.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(group_flip, alignment=Qt.AlignHCenter)

        main_layout.addStretch()
        self.setMinimumWidth(300)