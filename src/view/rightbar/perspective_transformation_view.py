from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, 
    QGroupBox, QLineEdit, QGridLayout, QComboBox
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager

class ViewTransformSettingPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("viewTransformPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(2)
 
        # === Title: Limit View ===
        title_limit = QLabel("Perspective Transformation Settings")
        title_limit.setStyleSheet(StyleManager.LABEL_MENU_STYLE )
        main_layout.addWidget(title_limit)
        main_layout.addSpacing(8)

        # === Dropdown "View Limit 9" berwarna ungu ===
        self.combo_limit_perspective_transform = QComboBox()
        self.combo_limit_perspective_transform.setStyleSheet(StyleManager.generate_combo_purple_style())
        self.combo_limit_perspective_transform.addItems(
            ["View 1", "View 2", "View 3", "View 4", "View 5", "View 6", "View 7", "View 8", "View 9"])
        self.combo_limit_perspective_transform.setToolTip(TooltipManager.VIEW_LIMIT)
        self.combo_limit_perspective_transform.setFixedWidth(320)
        main_layout.addWidget(self.combo_limit_perspective_transform, alignment=Qt.AlignHCenter)
        main_layout.addSpacing(8)

        # =============== ITEM VIDEO STATIS  ===============
        # Container item
        item_widget = QWidget()
        item_layout = QHBoxLayout(item_widget)
        item_layout.setContentsMargins(8, 8, 8, 8)
        item_layout.setSpacing(12)

        # Thumbnail placeholder
        thumbnail = QLabel()
        thumbnail.setFixedSize(320, 220)
        thumbnail.setStyleSheet(
            "background-color: #333; border: 1px solid #555;")
        thumbnail.setAlignment(Qt.AlignCenter)
        thumbnail.setText("🖼️")
        item_layout.addWidget(thumbnail)

        main_layout.addWidget(item_widget)
        
        # === Parameter Settings ===
        title_param = QLabel("Preview Result")
        title_param.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_param)

        # =============== ITEM VIDEO STATIS  ===============
        # Container item
        item_widget_result = QWidget()
        item_layout_result = QHBoxLayout(item_widget_result)
        item_layout_result.setContentsMargins(8, 8, 8, 8)
        item_layout_result.setSpacing(12)

        # Thumbnail placeholder
        image_result = QLabel()
        image_result.setFixedSize(320, 220)
        image_result.setStyleSheet(
            "background-color: #333; border: 1px solid #555;")
        image_result.setAlignment(Qt.AlignCenter)
        image_result.setText("🖼️")
        item_layout_result.addWidget(image_result)

        main_layout.addWidget(item_widget_result)

         # === Action View
        title_action_view = QLabel(" Action ")
        title_action_view.setStyleSheet(StyleManager.LABEL_MENU_STYLE)   
        main_layout.addWidget(title_action_view)

        group_action = QGroupBox()
        group_action.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        group_action.setFixedWidth(320)
        mode_action = QHBoxLayout()
        mode_action.setSpacing(8 )

        btn_action = QPushButton("Action")
        btn_action.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        btn_action.setToolTip(TooltipManager.PT_ACTION)
        btn_action.setChecked(True)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
        )
        btn_cancel.setToolTip(TooltipManager.PT_CANCEL)
        btn_reset = QPushButton("Reset")
        btn_reset.setStyleSheet(
            StyleManager.BUTTON_BASE_NORMAL_STYLE + StyleManager.BUTTON_VARIANT_DANGER_STYLE
        )
        btn_reset.setToolTip(TooltipManager.PT_RESET)

        mode_action.addWidget(btn_action)
        mode_action.addWidget(btn_cancel)
        mode_action.addWidget(btn_reset) 
        group_action.setLayout(mode_action)
        main_layout.addWidget(group_action, alignment=Qt.AlignHCenter)

        main_layout.addStretch()
