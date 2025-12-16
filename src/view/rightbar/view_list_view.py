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
        
        # Data view yang tersedia
        self.available_views = [
            {"name": "   View 1", "id": 1},
            {"name": "   View 2", "id": 2},
            {"name": "   View 3", "id": 3},
            {"name": "   View 4", "id": 4},
            {"name": "   View 6", "id": 6},
            {"name": "   View 8", "id": 8},
            {"name": "   View 9", "id": 9}
        ]
        
        # Mapping limit dropdown ke jumlah view
        self.limit_mapping = {
            "View Limit 2": 2,
            "View Limit 3": 3,
            "View Limit 4": 4,
            "View Limit 6": 6,
            "View Limit 8": 8,
            "View Limit 9": 9,
        }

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
        self.combo_limit.addItems(list(self.limit_mapping.keys()))
        self.combo_limit.setCurrentText("View Limit 2")  # Default
        self.combo_limit.setMinimumWidth(260)
        self.combo_limit.setStyleSheet(StyleManager.generate_combo_purple_style())
        # Signal akan dihubungkan oleh controller nanti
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
        
        # Inisialisasi view list pertama kali
        self.update_view_list()

    def update_view_list(self):
        """Memperbarui daftar view berdasarkan dropdown yang dipilih"""
        # Hapus semua widget yang ada di container
        while self.view_list_layout.count():
            item = self.view_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Dapatkan limit dari dropdown
        selected_limit = self.combo_limit.currentText()
        limit_count = self.limit_mapping.get(selected_limit, 9)
        
        # Filter view berdasarkan ID (ID <= limit)
        filtered_views = [view for view in self.available_views 
                         if view["id"] <= limit_count]
        
        # Tambahkan view yang sesuai dengan limit
        for view_data in filtered_views:
            view_item = self.create_view_item(view_data["name"])
            self.view_list_layout.addWidget(view_item)
        
        # Tambahkan placeholder jika jumlah view kurang dari limit
        views_count = len(filtered_views)
        if views_count < limit_count:
            for i in range(views_count + 1, limit_count + 1):
                view_item = self.create_view_item(f"   View {i}")
                self.view_list_layout.addWidget(view_item)

    def create_view_item(self, view_name):
        """Membuat widget item view dengan tampilan yang rapi"""
        # Container tiap view
        view_item = QWidget()
        view_item.setStyleSheet("""
                background-color : #007ACC;
                border-radius : 4px;
        """)
        view_item.setFixedHeight(38)  # Tinggi tetap untuk konsistensi
        view_layout = QHBoxLayout(view_item)
        view_layout.setContentsMargins(6, 4, 6, 4)  # Margin dalam
        view_layout.setSpacing(6)

        # Tombol utama (biru) - mengambil lebar yang tersisa
        btn_view = QPushButton(view_name)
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
        view_layout.addWidget(btn_view, 1)  # Stretch factor 1 untuk mengambil ruang

        # Container untuk tombol aksi (pause, up, down, settings)
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(4)

        # Tombol Pause (||)
        btn_pause = QPushButton("||")
        btn_pause.setFixedSize(24, 24)
        btn_pause.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            """
            QPushButton {
                border-radius: 3px;
                font-size: 10px;
                font-weight: bold;
            }
            """
        )
        btn_pause.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_pause)

        # Tombol Up Arrow
        btn_up = QPushButton()
        btn_up.setIcon(get_icon("up_"))
        btn_up.setFixedSize(24, 24)
        btn_up.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            """
            QPushButton {
                border-radius: 3px;
            }
            """
        )
        btn_up.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_up)

        # Tombol Down Arrow
        btn_down = QPushButton()
        btn_down.setIcon(get_icon("down"))
        btn_down.setFixedSize(24, 24)
        btn_down.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            """
            QPushButton {
                border-radius: 3px;
            }
            """
        )
        btn_down.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_down)

        # Tombol Settings (gear)
        btn_settings = QPushButton()
        btn_settings.setIcon(get_icon("settings"))
        btn_settings.setIconSize(QSize(14, 14))
        btn_settings.setFixedSize(24, 24)
        btn_settings.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            """
            QPushButton {
                border-radius: 3px;
            }
            """
        )
        btn_settings.setCursor(Qt.PointingHandCursor)
        button_layout.addWidget(btn_settings)

        # Tambahkan button container ke layout utama
        view_layout.addWidget(button_container)

        return view_item