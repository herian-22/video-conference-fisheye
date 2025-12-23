import re

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox,
)
from PySide6.QtCore import Qt, QSize, Signal
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
from src.view.components.tooltip_manager import TooltipManager


def _only_number_from_text(text: str) -> int:
    m = re.search(r"\d+", text)
    return int(m.group()) if m else -1


class ViewListPanel(QWidget):
    sig_move = Signal(int, int)  # emit(view_number, delta)
    sig_pause = Signal(int)  # emit(view_number)
    sig_config = Signal(int)  # emit(view_number)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("viewListPanel")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(2)

        # === Title: Limit View ===
        title_limit = QLabel("Limit View")
        title_limit.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_limit)
        main_layout.addSpacing(8)

        # === Dropdown "View Limit" ===
        self.combo_limit = QComboBox()
        self.combo_limit.setMinimumWidth(260)
        self.combo_limit.setToolTip(TooltipManager.VIEW_LIMIT)
        self.combo_limit.setStyleSheet(StyleManager.generate_combo_purple_style())
        main_layout.addWidget(self.combo_limit)
        main_layout.addSpacing(8)

        # === Title: View List ===
        title_list = QLabel("View List")
        title_list.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_list)
        main_layout.addSpacing(8)

        # === Container untuk daftar view ===
        self.view_list_container = QWidget()
        self.view_list_layout = QVBoxLayout(self.view_list_container)
        self.view_list_layout.setSpacing(4)
        self.view_list_layout.setContentsMargins(0, 0, 0, 0)

        main_layout.addWidget(self.view_list_container)
        main_layout.addStretch()

        self.setFixedWidth(300)

    def populate_limit_combo(self, limit_texts, default_text):
        """Diatur oleh Controller untuk mengisi ComboBox."""
        self.combo_limit.clear()
        self.combo_limit.addItems(limit_texts)
        self.combo_limit.setCurrentText(default_text)

    def create_view_item(self, view_name, views_config=None):
        """Membuat widget item view dengan tampilan yang rapi (Logika UI tetap di View)"""
        # ... (Logika pembuatan item view sama seperti sebelumnya) ...
        view_item = QWidget()
        view_item.setStyleSheet("""
            background-color : #007ACC;
            border-radius : 4px;
        """)
        view_item.setFixedHeight(38)
        view_layout = QHBoxLayout(view_item)
        view_layout.setContentsMargins(6, 4, 6, 4)
        view_layout.setSpacing(6)

        # Tombol utama (biru)
        btn_view = QPushButton(f"    {view_name}")
        btn_view.setStyleSheet(
            StyleManager.BUTTON_PRIMARY_STYLE +
            StyleManager.BUTTON_LEFT_TEXT_STYLE +
            """
            QPushButton {
                border-radius: 4px;
                padding-left: 12px;
                text-align: left;
            }
            """
        )
        btn_view.setCursor(Qt.PointingHandCursor)
        btn_view.setMinimumHeight(30)
        view_layout.addWidget(btn_view, 1)

        view_num = _only_number_from_text(view_name) - 1

        # ... (Logika tombol aksi pause, up, down, settings) ...
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(4)

        btn_pause = QPushButton()
        if views_config is not None:
            if views_config[view_num+1]["pause_view"]:
                btn_pause.setIcon(get_icon("start"))
            else:
                btn_pause.setIcon(get_icon("pause_png"))
        btn_pause.setToolTip(TooltipManager.REC_PAUSE)
        btn_pause.setFixedSize(24, 24)
        btn_pause.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            """QPushButton {border-radius: 3px; font-size: 10px; font-weight: bold;}"""
        )
        btn_pause.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_pause)

        btn_up = QPushButton()
        btn_up.setIcon(get_icon("up_"))
        btn_up.setFixedSize(24, 24)
        btn_up.setToolTip(TooltipManager.NAV_UP)
        btn_up.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + """QPushButton {border-radius: 3px;}""")
        btn_up.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_up)

        btn_down = QPushButton()
        btn_down.setIcon(get_icon("down"))
        btn_down.setFixedSize(24, 24)
        btn_down.setToolTip(TooltipManager.NAV_DOWN)
        btn_down.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + """QPushButton {border-radius: 3px;}""")
        btn_down.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_down)

        btn_settings = QPushButton()
        btn_settings.setIcon(get_icon("settings"))
        btn_settings.setIconSize(QSize(14, 14))
        btn_settings.setFixedSize(24, 24)
        btn_settings.setToolTip(TooltipManager.CAM_SETTINGS)
        btn_settings.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + """QPushButton {border-radius: 3px;}""")
        btn_settings.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_settings)

        view_layout.addWidget(button_container)

        btn_pause.clicked.connect(lambda checked=False, n=view_num: self.on_pause_triggered(n))
        btn_up.clicked.connect(lambda checked=False, n=view_num: self.on_move_triggered(n, -1))
        btn_down.clicked.connect(lambda checked=False, n=view_num: self.on_move_triggered(n, 1))
        btn_settings.clicked.connect(lambda checked=False, n=view_num: self.on_config_view_triggered(n))

        return view_item

    def set_limit_combo_text(self, text: str):
        """
        Mengatur teks yang dipilih pada ComboBox.
        Memanggil ini akan memicu sinyal currentTextChanged.
        """
        # 'text' harus berupa string yang valid untuk QComboBox
        self.combo_limit.setCurrentText(text)

    def on_pause_triggered(self, n):
        self.sig_pause.emit(n)

    def on_move_triggered(self, n, direction):
        self.sig_move.emit(n, direction)

    def on_config_view_triggered(self, n):
        self.sig_config.emit(n)
