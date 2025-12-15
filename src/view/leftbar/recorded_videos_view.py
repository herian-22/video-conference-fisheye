from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox,
    QFrame, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import QSize, Qt
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class RecordedVideosPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("recordPanel")
        self.setFixedWidth(500)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(8)

        # === Title: Recorded Videos ===
        title = QLabel("Recorded Videos")
        title.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title)
        main_layout.addSpacing(4)

        # === Stop Record Button ===
        self.btn_recorded_videos = QPushButton("   Stop Record")
        self.btn_recorded_videos.setIcon(get_icon("record"))
        self.btn_recorded_videos.setIconSize(QSize(16, 16))
        self.btn_recorded_videos.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_DANGER_STYLE
        )
        main_layout.addWidget(self.btn_recorded_videos)
        main_layout.addSpacing(8)

        # === Video List Title ===
        title_video_list = QLabel("Recorded Video List")
        title_video_list.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        main_layout.addWidget(title_video_list)

        # === Sort + Refresh Controls ===
        control_layout = QHBoxLayout()
        control_layout.setSpacing(10)
        control_layout.setContentsMargins(0, 0, 0, 0)

        self.combo_sort = QComboBox()
        self.combo_sort.addItems(["Sort: Newest First", "Sort: Oldest First"])
        self.combo_sort.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        control_layout.addWidget(self.combo_sort)

        self.btn_refresh = QPushButton()
        self.btn_refresh.setFixedWidth(30)
        self.btn_refresh.setIcon(get_icon("refresh"))
        self.btn_refresh.setIconSize(QSize(16, 16))
        self.btn_refresh.setStyleSheet(
            StyleManager.DEVICE_REFRESH_BUTTON_STYLE)
        control_layout.addWidget(self.btn_refresh)

        main_layout.addLayout(control_layout)
        main_layout.addSpacing(12)

        # =============== ITEM VIDEO STATIS (Langsung di main_layout) ===============
        # Container item
        item_widget = QWidget()
        item_widget.setStyleSheet("""
            background-color : #333333;
        """)
        item_layout = QVBoxLayout(item_widget)
        item_layout.setContentsMargins(8, 8, 8, 8)
        item_layout.setSpacing(12)

        # Thumbnail placeholder
        thumbnail = QLabel()
        thumbnail.setFixedSize(270, 170)
        thumbnail.setStyleSheet(
            "background-color: #555; border: 1px solid #555;")
        thumbnail.setAlignment(Qt.AlignCenter)
        thumbnail.setText("🖼️")
        item_layout.addWidget(thumbnail,0, Qt.AlignCenter)

        # Info: filename, size, date
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        filename_label = QLabel("Recorded_2025-11-26_09-59-47")
        filename_label.setStyleSheet(
            "font-weight: bold; color: white; font-size: 13px;")
        info_layout.addWidget(filename_label)

        size_label = QLabel("Size: 62.0 MB")
        size_label.setStyleSheet("color: #aaa; font-size: 12px;")
        info_layout.addWidget(size_label)

        date_label = QLabel("Recorded: Nov 26, 2025")
        date_label.setStyleSheet("color: #aaa; font-size: 12px;")
        info_layout.addWidget(date_label)

        item_layout.addLayout(info_layout)

        # Spacer agar tombol tetap di kanan
        item_layout.addSpacerItem(QSpacerItem(
            0, 0, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # Tombol aksi
        btn_pin = QPushButton()
        btn_pin.setIcon(get_icon("pin"))
        btn_pin.setIconSize(QSize(16, 16))
        btn_pin.setFixedSize(30, 30)
        btn_pin.setStyleSheet(StyleManager.BUTTON_VARIANT_SUCCESS_STYLE)

        btn_delete = QPushButton()
        btn_delete.setIcon(get_icon("delete"))
        btn_delete.setIconSize(QSize(16, 16))
        btn_delete.setFixedSize(30, 30)
        btn_delete.setStyleSheet(StyleManager.BUTTON_VARIANT_DANGER_STYLE)

        btn_play = QPushButton(" Play")
        btn_play.setIcon(get_icon("start"))
        btn_play.setIconSize(QSize(16, 16))
        btn_play.setFixedHeight(30)
        btn_play.setStyleSheet(
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE +
            "padding-left: 8px; padding-right: 8px;"
        )

        action_layout = QHBoxLayout()
        action_layout.setSpacing(4)
        action_layout.addWidget(btn_pin)
        action_layout.addWidget(btn_delete)
        action_layout.addWidget(btn_play)

        item_layout.addLayout(action_layout)

        # Tambahkan item langsung ke main layout (BUKAN ke scroll area)
        main_layout.addWidget(item_widget)

        main_layout.addStretch()
        self.setFixedWidth(235)
