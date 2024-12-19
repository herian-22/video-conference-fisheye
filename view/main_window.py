# -*- coding: utf-8 -*-

from PySide6.QtCore import (QCoreApplication, QMetaObject, Qt)
from PySide6.QtGui import (QFont)
from PySide6.QtWidgets import (QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout,
                                QLabel, QSpacerItem, QSizePolicy, QWidget, QStatusBar)
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtMultimedia import QMediaPlayer


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.setEnabled(True)
        MainWindow.resize(1980, 1080)

        # Central Widget
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")

        # Main Layout (Vertical Layout for the entire window)
        self.main_layout = QVBoxLayout(self.centralwidget)
        self.main_layout.setContentsMargins(10, 10, 10, 10)

        # Top Horizontal Layout (Buttons)
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(30)

        font = QFont()
        font.setFamilies([u"Poppins"])
        font.setPointSize(12)

        self.pushButton = QPushButton("OPEN")
        self.pushButton.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton)

        self.pushButton_2 = QPushButton("MIRROR")
        self.pushButton_2.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton_2)

        self.pushButton_3 = QPushButton("START")
        self.pushButton_3.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton_3)

        # Spacer to push buttons to the left
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButton_5 = QPushButton("ABOUT")
        self.pushButton_5.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton_5)

        self.pushButton_4 = QPushButton("THEME")
        self.pushButton_4.setFont(font)
        self.horizontalLayout.addWidget(self.pushButton_4)

        # Add the horizontal layout to the main layout
        self.main_layout.addLayout(self.horizontalLayout)

        # Center Content (Horizontal Layout for video and widgets)
        self.center_layout = QHBoxLayout()

        # Left Video Section
        self.video_layout = QVBoxLayout()

        # Media Container
        self.video_widget = QWidget()
        self.video_widget.setObjectName(u"video_widget")
        self.video_layout.addWidget(self.video_widget)

        # Media Player and Image Label Setup
        self.video_widget_layout = QVBoxLayout(self.video_widget)
        self.media_player = QMediaPlayer()
        self.video_display = QVideoWidget(self.video_widget)
        self.image_label = QLabel("No media selected", self.video_widget)
        self.image_label.setAlignment(Qt.AlignCenter)

        # Add Widgets to Media Layout
        self.video_widget_layout.addWidget(self.video_display)
        self.video_widget_layout.addWidget(self.image_label)
        self.video_display.hide()  # Initially hide video widget

        # Add media player output
        self.media_player.setVideoOutput(self.video_display)

        self.center_layout.addLayout(self.video_layout)

        # Right Content Layout
        self.right_layout = QVBoxLayout()
        self.right_layout.setSpacing(20)

        # Spacer to push content to the bottom
        self.right_layout.addStretch()

        # Add center layout to main layout
        self.main_layout.addLayout(self.center_layout)


        # Set the central widget and layout
        MainWindow.setCentralWidget(self.centralwidget)

        # Status Bar
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
    # retranslateUi
