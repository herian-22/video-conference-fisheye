from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox,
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
        title_limit.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_limit)
        main_layout.addSpacing(8)

        # === Dropdown "View Limit" ===
        self.combo_limit = QComboBox()
        self.combo_limit.setMinimumWidth(260)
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

    def update_view_list(self, views_data):
        """
        Memperbarui daftar view berdasarkan data dari Model (melalui Controller).
        """
        # Hapus semua widget yang ada di container
        while self.view_list_layout.count():
            item = self.view_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Tambahkan view yang sesuai
        for view_data in views_data:
            # Gunakan 'name' dari data model (yang sudah diproses/difilter)
            view_item = self.create_view_item(view_data["name"])
            self.view_list_layout.addWidget(view_item)

        # Tambahkan stretch/spacer setelah daftar untuk menjaga tata letak
        self.view_list_layout.addStretch()

    @staticmethod
    def create_view_item(view_name):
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

        # ... (Logika tombol aksi pause, up, down, settings) ...
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(4)

        btn_pause = QPushButton("||")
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
        btn_up.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + """QPushButton {border-radius: 3px;}""")
        btn_up.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_up)

        btn_down = QPushButton()
        btn_down.setIcon(get_icon("down"))
        btn_down.setFixedSize(24, 24)
        btn_down.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + """QPushButton {border-radius: 3px;}""")
        btn_down.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_down)

        btn_settings = QPushButton()
        btn_settings.setIcon(get_icon("settings"))
        btn_settings.setIconSize(QSize(14, 14))
        btn_settings.setFixedSize(24, 24)
        btn_settings.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + """QPushButton {border-radius: 3px;}""")
        btn_settings.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_settings)

        view_layout.addWidget(button_container)

        return view_item

    def set_limit_combo_text(self, text: str):
        """
        Mengatur teks yang dipilih pada ComboBox.
        Memanggil ini akan memicu sinyal currentTextChanged.
        """
        # 'text' harus berupa string yang valid untuk QComboBox
        self.combo_limit.setCurrentText(text)