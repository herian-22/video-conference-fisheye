from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QGroupBox, QScrollArea
)
from PySide6.QtCore import Qt
from src.view.components.style_view import StyleManager


class AboutPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("aboutPanel")

        # Layout utama
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(12)

        # ===== SECTION 1: About Title dan Tombol =====
        # Label About
        title_label = QLabel("About")
        title_label.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title_label)

        # Baris tombol
        button_row = QHBoxLayout()
        button_row.setSpacing(8)
        button_row.setContentsMargins(0, 0, 0, 0)

        self.btn_download = QPushButton("Download latest Version")
        self.btn_download.setStyleSheet(
            StyleManager.BUTTON_NORMAL_STYLE + 
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        # self.btn_download.setMinimumWidth(160)
        button_row.addWidget(self.btn_download)

        self.btn_archive = QPushButton("Order Archive")
        self.btn_archive.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + 
            StyleManager.BUTTON_BASE_NORMAL_STYLE
        )
        # self.btn_archive.setMinimumWidth(160)
        button_row.addWidget(self.btn_archive)

        main_layout.addLayout(button_row)

        # ===== SECTION 2: Camera Information =====
        camera_group = QGroupBox()
        camera_group.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)

        camera_layout = QVBoxLayout(camera_group)
        camera_layout.setSpacing(8)
        camera_layout.setContentsMargins(12, 24, 12, 12)

        info_items = [
            ("Camera Model", "USB2.0 Camera RGB (Index: 0)"),
            ("Camera Parameters", "wsx_7730_3"),
            ("Camera Fov", "220"),
            ("Resolution", "2592 X 1944"),
            ("Open Time", "2026-11-17 09:24:28"),
            ("User", "User"),
            ("Version", "v1.0.0 (Last Updated: 01/01/2026)")
        ]

        for label_text, value_text in info_items:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(8)

            label = QLabel(f"{label_text}:")
            label.setStyleSheet("color: #aaa; font-size: 12px; font-weight: bold;")
            row_layout.addWidget(label)

            value = QLabel(value_text)
            value.setStyleSheet("color: white; font-size: 12px;")
            row_layout.addWidget(value)

            row_layout.addStretch()
            camera_layout.addLayout(row_layout)

        main_layout.addWidget(camera_group)

        shortcut_label = QLabel("Shortcuts")
        shortcut_label.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(shortcut_label)

        # ===== SECTION 3: Keyboard Shortcuts =====
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.NoFrame)
        scroll_area.setStyleSheet("background: transparent;")
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)

        # Group Box untuk shortcuts
        shortcut_group = QGroupBox()
        shortcut_group.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)

        shortcut_layout = QVBoxLayout(shortcut_group)
        shortcut_layout.setSpacing(8)
        shortcut_layout.setContentsMargins(12, 24, 12, 12)

        shortcuts = [
            ("Space", "Pause / Resume Video"),
            ("O", "Original Mode"),
            ("D", "Discussion Mode"),
            ("G", "Global Mode"),
            ("R", "Start / Stop Recording"),
            ("P", "Show / Hide Panorama (in Discussion Mode)"),
            ("1 - 9", "Switch to Presentation View"),
            ("Ctrl + 1-9", "Open Anypoint Settings for View"),
            ("Ctrl + F/U/D", "Set Camera Orientation (Front/Up/Down)"),
            ("Ctrl + P", "Open Panorama Config"),
            ("Ctrl + I", "Open this About/Info Panel"),
            ("Ctrl + C", "Open Camera Config"),
            ("Ctrl + V", "Show / Hide View Labels"),
            ("Ctrl + R", "Open Recorded Videos List"),
            ("Ctrl + Up/Down", "Swap Panorama Layout (in Discussion Mode)"),
            ("F1 - F11", "Open Menu Panels"),
        ]

        for keys, description in shortcuts:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(8)

            # Container untuk tombol shortcut agar bisa dipisah-pisah
            keys_container = QWidget()
            keys_container.setFixedWidth(140)  # Lebar fix agar deskripsi tetap rata
            keys_layout = QHBoxLayout(keys_container)
            keys_layout.setContentsMargins(0, 0, 0, 0)
            keys_layout.setSpacing(6)
            keys_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            # Pisahkan string berdasarkan '+' (misal "Ctrl + P" jadi "Ctrl" dan "P")
            parts = keys.split('+')
            for i, key_part in enumerate(parts):
                lbl = QLabel(key_part.strip())
                lbl.setStyleSheet("""
                    background-color: rgba(255, 255, 255, 0.15);
                    border: 1px solid rgba(255, 255, 255, 0.2);
                    color: white;
                    font-size: 11px;
                    font-weight: bold;
                    padding: 3px 8px;
                    border-radius: 6px;
                """)
                keys_layout.addWidget(lbl)
                
                if i < len(parts) - 1:
                    plus_lbl = QLabel("+")
                    plus_lbl.setStyleSheet("color: #aaa; font-weight: bold; font-size: 12px;")
                    keys_layout.addWidget(plus_lbl)

            row_layout.addWidget(keys_container)

            desc_label = QLabel(description)
            desc_label.setStyleSheet("color: white; font-size: 12px;")
            desc_label.setWordWrap(True)
            row_layout.addWidget(desc_label)

            shortcut_layout.addLayout(row_layout)

        scroll_layout.addWidget(shortcut_group)
        scroll_area.setWidget(scroll_content)

        main_layout.addWidget(scroll_area)
        self.setMinimumWidth(340)