import os
import datetime
import sys

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFormLayout, QFrame
from PySide6.QtCore import Qt
from config import get_icon
from styles import StyleManager
import subprocess
import logging
logger = logging.getLogger(__name__)

class CameraInformationDialogEachView(QDialog):
    def __init__(self, worker, index_view, parent=None):
        super().__init__(parent)
        self.worker = worker

        self.setWindowTitle("View Information")
        self.setWindowIcon(get_icon("information.svg"))
        self.setStyleSheet("background-color: #222831; color: white;")
        self.setMinimumSize(900, 400)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        title_label = QLabel("View Information")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Use a QFrame for the background and border of the info section
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #2A3240;
                border-radius: 8px;
            }
        """)

        # QFormLayout for perfectly aligned label-value pairs
        form_layout = QFormLayout(info_frame)
        form_layout.setContentsMargins(15, 15, 15, 15)
        form_layout.setSpacing(10)
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        form_layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form_layout.setLabelAlignment(Qt.AlignLeft)

        if index_view < 0:
            type = ("Type", self.worker.views_config[0]["type"])
            args1 = ("Alpha Max", self.worker.views_config[0]["args"][0])
            args2 = ("Alpha", self.worker.views_config[0]["args"][1])
            args3 = ("Beta", self.worker.views_config[0]["args"][2])
            croptop = ("Crop Top", self.worker.views_config[0]["crop_value"][0])
            cropbtm = ("Crop Bottom", self.worker.views_config[0]["crop_value"][1])
            cropright = ("Crop Right", self.worker.views_config[0]["crop_value"][2])
            cropleft = ("Crop Left", self.worker.views_config[0]["crop_value"][3])
            vertical_flip = ("Vertical Flip", self.worker.views_config[0]["vertical_flip"])
            horizontal_flip = ("Horizontal Flip", self.worker.views_config[0]["horizontal_flip"])
            pause = ("Pause View", self.worker.views_config[0]["pause_view"])
            left_column_data = [
                type, args1, args2, args3, pause
            ]
            right_column_data = [
                croptop, cropbtm, cropright, cropleft, vertical_flip, horizontal_flip
            ]
        elif index_view >= 0:
            type = ("Type", self.worker.views_config[index_view]["type"])
            args1 = ("Alpha ", self.worker.views_config[index_view]["args"][0])
            args2 = ("Beta", self.worker.views_config[index_view]["args"][1])
            args3 = ("Zoom", self.worker.views_config[index_view]["args"][2])
            croptop = ("Crop Top", self.worker.views_config[index_view]["crop_value"][0])
            cropbtm = ("Crop Bottom", self.worker.views_config[index_view]["crop_value"][1])
            cropright = ("Crop Right", self.worker.views_config[index_view]["crop_value"][2])
            cropleft = ("Crop Left", self.worker.views_config[index_view]["crop_value"][3])

            label_text = self.worker.views_config[index_view]["label"][0]
            if label_text is None or label_text == "" or label_text == " ":
                label = ("Label", f"View {index_view}")
            else:
                label = ("Label", self.worker.views_config[index_view]["label"][0])

            label_size = ("Label Size", self.worker.views_config[index_view]["label"][1])
            label_position = ("Label Position", self.worker.views_config[index_view]["label"][2])
            rotation_angle = ("Rotation Angle", self.worker.views_config[index_view]["rotation_angle"])
            vertical_flip = ("Vertical Flip", self.worker.views_config[index_view]["vertical_flip"])
            horizontal_flip = ("Horizontal Flip", self.worker.views_config[index_view]["horizontal_flip"])
            pause = ("Pause View", self.worker.views_config[index_view]["pause_view"])
            lock_ai = ("Lock AI Tracking", self.worker.views_config[index_view]["lock_ai_tracking"])
            show_ori = ("Show Original Fisheye", self.worker.views_config[index_view]["show_original_fisheye"])

            selected_points = self.worker.views_config[index_view].get("selected_point_transformation", [])
            if selected_points:
                top_left = ("Transform Top Left Point", selected_points[0] if len(selected_points) > 0 else 0)
                top_right = ("Transform Top Right Point", selected_points[1] if len(selected_points) > 1 else 0)
                btm_left = ("Transform Bottom Left Point", selected_points[2] if len(selected_points) > 2 else 0)
                btm_right = ("Transform Bottom Right Point", selected_points[3] if len(selected_points) > 3 else 0)

                left_column_data = [
                    type, label, label_size, label_position,
                    args1, args2, args3, show_ori, vertical_flip,
                    horizontal_flip,
                ]
                right_column_data = [
                    croptop, cropbtm, cropright,
                    cropleft, top_left, top_right, btm_left, btm_right,
                    rotation_angle, pause, lock_ai
                ]
            else:
                transform = ("Perspective Transformation", "Not Used")
                left_column_data = [
                    type, label, label_size, label_position,
                    args1, args2, args3, vertical_flip,
                    horizontal_flip,
                ]
                right_column_data = [
                    show_ori, croptop, cropbtm, cropright,
                    cropleft, transform,
                    rotation_angle, pause, lock_ai
                ]

        # Create two columns
        left_layout = QVBoxLayout()
        right_layout = QVBoxLayout()

        # Add left column data
        for label_text, value_text in left_column_data:
            row_layout = QHBoxLayout()  # Horizontal layout for each row

            label = QLabel(f"{label_text}:")
            label.setStyleSheet("font-size: 14px; font-weight: bold; color: #DDDDDD;")
            row_layout.addWidget(label)

            value = QLabel(str(value_text))
            value.setStyleSheet("font-size: 14px; color: white;")
            value.setWordWrap(True)  # Allows text to wrap if it's too long
            row_layout.addWidget(value)

            left_layout.addLayout(row_layout)  # Add to left layout

        # Add right column data
        for label_text, value_text in right_column_data:
            row_layout = QHBoxLayout()  # Horizontal layout for each row

            label = QLabel(f"{label_text}:")
            label.setStyleSheet("font-size: 14px; font-weight: bold; color: #DDDDDD;")
            row_layout.addWidget(label)

            value = QLabel(str(value_text))
            value.setStyleSheet("font-size: 14px; color: white;")
            value.setWordWrap(True)  # Allows text to wrap if it's too long
            row_layout.addWidget(value)

            right_layout.addLayout(row_layout)  # Add to right layout

        # Combine both columns in a horizontal layout
        columns_layout = QHBoxLayout()
        columns_layout.addLayout(left_layout)
        columns_layout.addLayout(right_layout)

        form_layout.addRow(columns_layout)  # Add the combined columns layout to the form

        main_layout.addWidget(info_frame)
        main_layout.addStretch()  # Add stretch to push button to the bottom

        # Close Button
        button_layout = QHBoxLayout()
        close_button = QPushButton("Close")
        close_button.setStyleSheet("""
            QPushButton {
                background-color: #8A0000;
                color: white;
                font-size: 16px;
                font-weight: normal;
                padding: 9px 18px;  
                border-radius: 5px;
                border: none;
            }
            QPushButton:hover {
                background-color: #FF4C4C;
            }
            QPushButton:pressed {
                background-color: #CC0000;
            }
        """)
        close_button.setCursor(Qt.PointingHandCursor)
        close_button.setObjectName("CloseButton")
        close_button.clicked.connect(self.accept)

        button_layout.addStretch()
        button_layout.addWidget(close_button)
        main_layout.addLayout(button_layout)

    def closeEvent(self, event: QCloseEvent):
        """Handle event ketika dialog ditutup dengan tombol close window."""
        # Panggil reject() agar dialog berakhir dengan status ditolak (cancel)
        self.reject()
        event.accept()