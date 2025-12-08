from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox,
    QGroupBox, QLineEdit,
    QFrame, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class AnypointSettingsPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("anypointPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(12)

        # === Title: Limit View ===
        title_view = QLabel(" View Settings")
        title_view.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_view)

        # === Dropdown "View Limit 9" berwarna ungu ===
        self.combo_limit = QComboBox()
        self.combo_limit.addItems(
            ["View Limit 9", "View Limit 6", "View Limit 4", "View Limit 2"])
        self.combo_limit.setFixedWidth(220)
        self.combo_limit.setStyleSheet(StyleManager.COMBO_VARIANT_PURPLE_STYLE)
        main_layout.addWidget(self.combo_limit)
        main_layout.addSpacing(12)
        # Mode Anypoint
        title_anypoint_modes = QLabel(" Anypoint Modes v ")
        title_anypoint_modes.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_anypoint_modes)
        # === AnyPoint Mode Group Box ===
        group_anypoint = QGroupBox()
        group_anypoint.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)

        mode_layout = QHBoxLayout(group_anypoint)
        mode_layout.setSpacing(8)

        btn_car = QPushButton("Car")
        btn_car.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            StyleManager.BUTTON_CENTER_TEXT_STYLE
        )
        btn_car.setChecked(True)

        btn_tube = QPushButton("Tube")
        btn_tube.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        mode_layout.addWidget(btn_car)
        mode_layout.addWidget(btn_tube)
        mode_layout.addStretch()

        main_layout.addWidget(group_anypoint)

        # === Parameter Settings Group Box ===
        group_param = QGroupBox("Parameter Settings")
        group_param.setStyleSheet("""
            QGroupBox {
                border: 1px solid #333;
                border-radius: 4px;
                margin-top: 8px;
                padding: 8px;
                background-color: #222;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 4px;
                color: #aaa;
                font-size: 12px;
            }
        """)

        param_layout = QVBoxLayout(group_param)
        param_layout.setSpacing(6)

        # Dropdown parameter
        param_combo = QComboBox()
        param_combo.addItems(["X", "Y", "Alpha", "Beta", "Zoom"])
        param_combo.setFixedWidth(80)
        param_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        param_layout.addWidget(param_combo)

        # Input fields
        for param_name in ["crop top", "crop bottom", "crop left", "crop right", "rotate original", "rotate anypoint"]:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(6)

            label = QLabel(f"{param_name}:")
            label.setStyleSheet("color: #aaa; font-size: 12px;")
            row_layout.addWidget(label)

            input_field = QLineEdit()
            input_field.setFixedWidth(60)
            input_field.setStyleSheet(
                "background-color: #333; color: white; border: 1px solid #555; padding: 2px;")
            row_layout.addWidget(input_field)

            row_layout.addStretch()

            param_layout.addLayout(row_layout)

        main_layout.addWidget(group_param)

        # === Edit Label Group Box ===
        group_edit = QGroupBox("Edit Label")
        group_edit.setStyleSheet("""
            QGroupBox {
                border: 1px solid #333;
                border-radius: 4px;
                margin-top: 8px;
                padding: 8px;
                background-color: #222;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 4px;
                color: #aaa;
                font-size: 12px;
            }
        """)

        edit_layout = QVBoxLayout(group_edit)
        edit_layout.setSpacing(6)

        # Label Name
        name_layout = QHBoxLayout()
        name_layout.setSpacing(6)

        name_label = QLabel("Label Name:")
        name_label.setStyleSheet("color: #aaa; font-size: 12px;")
        name_layout.addWidget(name_label)

        name_input = QLineEdit()
        name_input.setStyleSheet(
            "background-color: #333; color: white; border: 1px solid #555; padding: 2px;")
        name_layout.addWidget(name_input)

        edit_layout.addLayout(name_layout)

        # Font Size & Position
        font_layout = QHBoxLayout()
        font_layout.setSpacing(6)

        font_label = QLabel("font size:")
        font_label.setStyleSheet("color: #aaa; font-size: 12px;")
        font_layout.addWidget(font_label)

        btn_font_10px = QPushButton("10px")
        btn_font_10px.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            "padding: 2px 6px; font-size: 10px;"
        )

        btn_font_small = QPushButton("small")
        btn_font_small.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            "padding: 2px 6px; font-size: 10px;"
        )

        pos_label = QLabel("position:")
        pos_label.setStyleSheet("color: #aaa; font-size: 12px;")
        font_layout.addWidget(pos_label)

        btn_pos_small = QPushButton("small")
        btn_pos_small.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            "padding: 2px 6px; font-size: 10px;"
        )

        font_layout.addWidget(btn_font_10px)
        font_layout.addWidget(btn_font_small)
        font_layout.addWidget(btn_pos_small)

        edit_layout.addLayout(font_layout)

        main_layout.addWidget(group_edit)
        main_layout.addStretch()
        self.setMinimumWidth(300)
