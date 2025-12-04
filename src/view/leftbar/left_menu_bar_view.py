from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
import os
from src.view.components.style_view import StyleManager
# Tambahkan import lain jika diperlukan

class LeftMenuBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(24)
        self.btn_camera = QPushButton()
        self.btn_camera.setIcon(get_icon("camera"))
        self.btn_camera.setIconSize(QSize(12, 12))
        self.btn_camera.setCheckable(True)
        self.btn_camera.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        
        
        self.btn_modes = QPushButton()
        self.btn_modes.setIcon(get_icon("modes"))
        self.btn_modes.setIconSize(QSize(12, 12))
        self.btn_modes.setCheckable(True)
        self.btn_modes.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        
        
        self.btn_camera_orientation = QPushButton()
        self.btn_camera_orientation.setIcon(get_icon("camera_orientation"))
        self.btn_camera_orientation.setIconSize(QSize(12, 12))
        self.btn_camera_orientation.setCheckable(True)
        self.btn_camera_orientation.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
      
      
        self.btn_recorded = QPushButton()
        self.btn_recorded.setIcon(get_icon("recorded"))
        self.btn_recorded.setIconSize(QSize(12, 12))
        self.btn_recorded.setCheckable(True)
        self.btn_recorded.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        
        self.btn_cache = QPushButton()
        self.btn_cache.setIcon(get_icon("cache"))
        self.btn_cache.setIconSize(QSize(12, 12))
        self.btn_cache.setCheckable(True)
        self.btn_cache.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        
        
        
        self.btn_documentation = QPushButton()
        self.btn_documentation.setIcon(get_icon("documentation"))
        self.btn_documentation.setIconSize(QSize(12, 12))
        self.btn_documentation.setCheckable(True)
        self.btn_documentation.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        
        self.btn_about = QPushButton()
        self.btn_about.setIcon(get_icon("info"))
        self.btn_about.setIconSize(QSize(12, 12))
        self.btn_about.setCheckable(True)
        self.btn_about.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 



        layout.addWidget(self.btn_camera)
        layout.addWidget(self.btn_modes)
        layout.addWidget(self.btn_camera_orientation)
        layout.addWidget(self.btn_recorded)
        layout.addWidget(self.btn_cache)
        layout.addStretch()
        layout.addWidget(self.btn_documentation)
        layout.addWidget(self.btn_about)
  

        self.setFixedWidth(30)