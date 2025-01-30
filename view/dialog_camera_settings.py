import json
import os

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QDoubleSpinBox, QPushButton, QGridLayout, QSpacerItem, QSizePolicy, QDialog
)
from PySide6.QtCore import Qt


class CameraSettingsForm(QDialog):
    def __init__(self, parent=None, index=None, worker=None):
        super().__init__(parent)
        self.worker = worker  # Simpan worker
        self.index = index  # Simpan index dari DeviceCard

        self.setStyleSheet("background-color: #ffffff;")

        # Layout utama
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)

        # Judul
        title_label = QLabel("Camera Settings")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; text-align: center;")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Layout untuk tampilan video
        video_layout = QHBoxLayout()
        video_layout.setSpacing(40)  # Atur jarak antar video

        # Anypoint View
        anypoint_layout = QVBoxLayout()
        anypoint_layout.setSpacing(5)

        anypoint_label = QLabel("anypoint view")
        anypoint_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        anypoint_label.setAlignment(Qt.AlignCenter)

        anypoint_video = QLabel("Anypoint View Placeholder")
        anypoint_video.setStyleSheet("background-color: #d3d3d3; border: 1px solid #000;")
        anypoint_video.setFixedSize(300, 200)
        anypoint_video.setAlignment(Qt.AlignCenter)

        anypoint_layout.addWidget(anypoint_label)
        anypoint_layout.addWidget(anypoint_video)
        video_layout.addLayout(anypoint_layout)

        # Original View
        original_layout = QVBoxLayout()
        original_layout.setSpacing(5)

        original_label = QLabel("original view")
        original_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        original_label.setAlignment(Qt.AlignCenter)

        original_video = QLabel("Original View Placeholder")
        original_video.setStyleSheet("background-color: #d3d3d3; border: 1px solid #000;")
        original_video.setFixedSize(300, 200)
        original_video.setAlignment(Qt.AlignCenter)

        original_layout.addWidget(original_label)
        original_layout.addWidget(original_video)
        video_layout.addLayout(original_layout)

        # Tambahkan layout video ke layout utama
        main_layout.addLayout(video_layout)

        # Layout bawah (kontrol dan navigasi)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(20)

        # Kontrol Parameter
        control_layout = QVBoxLayout()
        control_layout.setSpacing(5)

        # Alpha
        alpha_layout = QHBoxLayout()
        alpha_layout.setSpacing(5)  # Kurangi jarak antar elemen
        alpha_label = QLabel("alpha:")
        alpha_label.setStyleSheet("font-size: 12px; padding: 2px; margin: 0px; color: #00BFA5; font-weight: 600;")
        alpha_label.setMaximumWidth(50)
        alpha_input = QDoubleSpinBox()
        alpha_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        alpha_input.setFixedWidth(90)
        alpha_input.setDecimals(2)  # Atur jumlah angka desimal
        alpha_input.setRange(-100.0, 100.0)  # Rentang nilai
        alpha_input.setSingleStep(0.1)  # Langkah kenaikan/penurunan
        alpha_input.setStyleSheet("""
                                    QDoubleSpinBox {
                                        color: #00BFA5;           /* Warna font biru */
                                        font-size: 12px;
                                        background-color: #f0f0f0; /* Warna latar belakang */
                                        border: 1px solid #ccc;    /* Warna border */
                                        border-radius: 4px;        /* Border melengkung */
                                    }
                                """)
        alpha_layout.addWidget(alpha_label)
        alpha_layout.addWidget(alpha_input)
        control_layout.addLayout(alpha_layout)

        # Beta
        beta_layout = QHBoxLayout()
        beta_layout.setSpacing(5)
        beta_label = QLabel("beta:")
        beta_label.setStyleSheet("font-size: 12px; padding: 2px; margin: 0px; color: #00BFA5; font-weight: 600;")
        beta_label.setMaximumWidth(50)
        beta_input = QDoubleSpinBox()
        alpha_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        beta_input.setFixedWidth(90)
        beta_input.setDecimals(2)
        beta_input.setRange(-100.0, 100.0)
        beta_input.setSingleStep(0.1)
        beta_layout.addWidget(beta_label)
        beta_layout.addWidget(beta_input)
        beta_input.setStyleSheet("""
                                    QDoubleSpinBox {
                                        color: #00BFA5;           /* Warna font biru */
                                        font-size: 12px;
                                        background-color: #f0f0f0; /* Warna latar belakang */
                                        border: 1px solid #ccc;    /* Warna border */
                                        border-radius: 4px;        /* Border melengkung */
                                    }
                                """)
        control_layout.addLayout(beta_layout)

        # Zoom
        zoom_layout = QHBoxLayout()
        zoom_layout.setSpacing(5)
        zoom_label = QLabel("zoom:")
        zoom_label.setStyleSheet("font-size: 12px; padding: 2px; margin: 0px; color: #00BFA5; font-weight: 600;")
        zoom_label.setMaximumWidth(50)
        zoom_input = QDoubleSpinBox()
        alpha_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        zoom_input.setFixedWidth(90)
        zoom_input.setDecimals(2)
        zoom_input.setRange(0.0, 10.0)
        zoom_input.setSingleStep(0.1)
        zoom_layout.addWidget(zoom_label)
        zoom_layout.addWidget(zoom_input)
        zoom_input.setStyleSheet("""
                                    QDoubleSpinBox {
                                        color: #00BFA5;           /* Warna font biru */
                                        font-size: 12px;
                                        background-color: #f0f0f0; /* Warna latar belakang */
                                        border: 1px solid #ccc;    /* Warna border */
                                        border-radius: 4px;        /* Border melengkung */
                                    }
                                """)
        control_layout.addLayout(zoom_layout)

        bottom_layout.addLayout(control_layout)

        # Navigasi
        nav_layout = QGridLayout()
        nav_layout.setHorizontalSpacing(2)
        nav_layout.setVerticalSpacing(2)
        up_button = QPushButton("↑")
        up_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")
        down_button = QPushButton("↓")
        down_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")
        left_button = QPushButton("←")
        left_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")
        right_button = QPushButton("→")
        right_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")
        center_button = QPushButton("⏺")
        center_button.setStyleSheet(
            "background-color: #00BFA5; color: white; font-size: 16px; padding: 10px; border-radius: 4px;")

        for button in [up_button, down_button, left_button, right_button, center_button]:
            button.setFixedSize(35, 35)

        center_button.setObjectName("center_button")
        center_button.clicked.connect(self.onclick_anypoint_navigator)
        up_button.setObjectName("up_button")
        up_button.clicked.connect(self.onclick_anypoint_navigator)
        down_button.setObjectName("down_button")
        down_button.clicked.connect(self.onclick_anypoint_navigator)
        left_button.setObjectName("left_button")
        left_button.clicked.connect(self.onclick_anypoint_navigator)
        right_button.setObjectName("right_button")
        right_button.clicked.connect(self.onclick_anypoint_navigator)

        nav_layout.addWidget(up_button, 0, 1)
        nav_layout.addWidget(left_button, 1, 0)
        nav_layout.addWidget(center_button, 1, 1)
        nav_layout.addWidget(right_button, 1, 2)
        nav_layout.addWidget(down_button, 2, 1)

        bottom_layout.addLayout(nav_layout)

        # Tambahkan spacer di kanan bawah
        bottom_layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))

        # Tambahkan layout bawah ke layout utama
        main_layout.addLayout(bottom_layout)

    def onclick_anypoint_navigator(self):
        sender_button = self.sender()  # Ambil tombol yang memicu event
        if sender_button:
            button_name = sender_button.objectName()  # Dapatkan nama objek
            alpha, beta = self.get_alpha_beta_for_radio_mode(button_name)  # Ambil nilai alpha & beta
            # Perbarui JSON dan generate ulang map hanya untuk indeks tersebut
            self.worker.update_json_and_generate_map(self.index, alpha, beta)



    def get_alpha_beta_for_radio_mode(self, button_name):
        """
        Get alpha and beta angles for Anypoint View in radio mode.

        This method returns the alpha and beta angles based on the button name in radio mode of Anypoint View.

        Arg:
            button_name (str): The name of the button clicked in radio mode.

        Return:
            tuple: A tuple containing the alpha and beta angles.
        """
        alpha, beta = 0, 0
        if button_name == "up_button":
            alpha = 90
        elif button_name == "down_button":
            alpha = 90
            beta = 180
        elif button_name == "center_button":
            beta = 0
        elif button_name == "left_button":
            alpha = 90
            beta = -90
        elif button_name == "right_button":
            alpha = 90
            beta = 90
        return alpha, beta
