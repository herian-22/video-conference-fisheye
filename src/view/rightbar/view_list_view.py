from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox,
    QFrame, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class ViewListPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("viewListPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(2)

        # === Title: Limit View ===
        title_limit = QLabel("Limit View")
        title_limit.setStyleSheet(StyleManager.CAMERA_OPTION_BUTTON_STYLE)
        main_layout.addWidget(title_limit)

        # === Dropdown "View Limit 9" berwarna ungu ===
        self.combo_limit = QComboBox()
        self.combo_limit.addItems(
            ["View Limit 9", "View Limit 6", "View Limit 4", "View Limit 2"])
        self.combo_limit.setFixedWidth(260)
        self.combo_limit.setStyleSheet(StyleManager.COMBO_VARIANT_PURPLE_STYLE)
        main_layout.addWidget(self.combo_limit)
        main_layout.addSpacing(8)

        # === Title: View List ===
        title_list = QLabel("View List")
        title_list.setStyleSheet(StyleManager.CAMERA_OPTION_BUTTON_STYLE)
        main_layout.addWidget(title_list)

        # === Daftar View (View 1 sampai View 9) ===
        views = ["   View 1", "   View 2", "   View 3",
                 "   View 4", "   View 6", "   View 8", "   View 9"]

        for view_name in views:
            # Container tiap view
            view_item = QWidget()
            view_layout = QHBoxLayout(view_item)

            # Tombol utama (biru)
            btn_view = QPushButton(view_name)
            btn_view.setStyleSheet(
                StyleManager.BUTTON_PRIMARY_STYLE + StyleManager.BUTTON_LEFT_TEXT_STYLE)
            btn_view.setFixedSize(260, 30)
            view_layout.addWidget(btn_view)

            # Tombol Pause (||)
            btn_pause = QPushButton("||")
            btn_pause.setFixedSize(20, 20)
            btn_pause.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)
            view_layout.addWidget(btn_pause)

            # Tombol Up / Down Arrow
            btn_up = QPushButton()
            btn_up.setIcon(get_icon("up_"))
            btn_down = QPushButton()
            btn_down.setIcon(get_icon("down"))
            for btn in [btn_up, btn_down]:
                btn.setFixedSize(20, 20)
                btn.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)

            view_layout.addWidget(btn_up)
            view_layout.addWidget(btn_down)

            # Tombol Settings (gear)
            btn_settings = QPushButton()
            # Pastikan icon "settings" tersedia
            btn_settings.setIcon(get_icon("settings"))
            btn_settings.setIconSize(QSize(16, 16))
            btn_settings.setFixedSize(20, 20)
            btn_settings.setStyleSheet(
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)
            view_layout.addWidget(btn_settings)

            # Tambahkan ke layout utama
            main_layout.addWidget(view_item)

        main_layout.addStretch()
        self.setFixedWidth(300)
