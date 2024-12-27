# -*- coding: utf-8 -*-
import os
from PySide6.QtCore import QCoreApplication, QMetaObject, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout, QLabel, QSpacerItem,
    QSizePolicy, QWidget, QStatusBar, QCheckBox
)
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtMultimedia import QMediaPlayer
from config import get_icon




class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1980, 1080)
        
        # Set Window Icon
        MainWindow.setWindowIcon(get_icon("logo"))

        # Central Widget
        self.centralwidget = QWidget(MainWindow)
        self.main_layout = QVBoxLayout(self.centralwidget)
        self.main_layout.setContentsMargins(10, 10, 10, 10)

        # Top Horizontal Layout (Buttons + Checkboxes)
        self.horizontalLayout = QHBoxLayout()
        font = QFont("Poppins", 12)

        # Buttons
        self.pushButton = QPushButton("OPEN")
        self.pushButton.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton)

        self.pushButton_2 = QPushButton("MIRROR")
        self.pushButton_2.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton_2)

        self.pushButton_3 = QPushButton("START")
        self.pushButton_3.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton_3)

        # Spacer
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.horizontalLayout.addItem(self.horizontalSpacer)

        # Checkboxes for AI Used
        self.checkbox_1 = QCheckBox("Object Detection")
        self.checkbox_1.setFont(font)
        self.horizontalLayout.addWidget(self.checkbox_1)

        self.checkbox_2 = QCheckBox("Pose Estimation")
        self.checkbox_2.setFont(font)
        self.horizontalLayout.addWidget(self.checkbox_2)

        self.checkbox_3 = QCheckBox("Face Recognition")
        self.checkbox_3.setFont(font)
        self.horizontalLayout.addWidget(self.checkbox_3)

        # Add the horizontal layout to the main layout
        self.main_layout.addLayout(self.horizontalLayout)

        # Video Section
        self.video_widget = QWidget()
        self.video_layout = QVBoxLayout(self.video_widget)
        self.video_display = QVideoWidget(self.video_widget)
        self.image_label = QLabel("No media selected", self.video_widget)
        self.image_label.setAlignment(Qt.AlignCenter)

        self.video_layout.addWidget(self.video_display)
        self.video_layout.addWidget(self.image_label)

        self.main_layout.addWidget(self.video_widget)

        # Set central widget and status bar
        MainWindow.setCentralWidget(self.centralwidget)
        self.statusbar = QStatusBar(MainWindow)
        MainWindow.setStatusBar(self.statusbar)
        
        # koneksi
        self.retranslateUi(MainWindow)
        QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", "Fisheye Video Conference System"))
