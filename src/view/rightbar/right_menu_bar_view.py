from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import Qt, QSize
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager
# Tambahkan import lain jika diperlukan

# Fungsi global untuk membuat tombol sidebar
def create_sidebar_button(text: str) -> QPushButton:
    btn = QPushButton(text)
    btn.setFixedSize(24, 24)
    # btn.setStyleSheet(SIDEBAR_BUTTON_STYLE)
    return btn


class RightMenuBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        layout.setSpacing(10)

        self.btn_view = QPushButton()
        self.btn_view.setIcon(get_icon("view_list"))
        self.btn_view.setIconSize(QSize(12, 12))
        self.btn_view.setCheckable(True)
        self.btn_view.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        self.btn_view.setCheckable(True) 
        
        self.btn_anypoint = QPushButton()
        self.btn_anypoint.setIcon(get_icon("configuration"))
        self.btn_anypoint.setIconSize(QSize(12, 12))
        self.btn_anypoint.setCheckable(True)
        self.btn_anypoint.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        self.btn_anypoint.setCheckable(True)   
      
      
        self.btn_panorama_config = QPushButton()
        self.btn_panorama_config.setIcon(get_icon("panorama_config"))
        self.btn_panorama_config.setIconSize(QSize(12, 12))
        self.btn_panorama_config.setCheckable(True)
        self.btn_panorama_config.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        self.btn_panorama_config.setCheckable(True)   
        
        self.btn_transformation = QPushButton()
        self.btn_transformation.setIcon(get_icon("transformation"))
        self.btn_transformation.setIconSize(QSize(12, 12))
        self.btn_transformation.setCheckable(True)
        self.btn_transformation.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        self.btn_transformation.setCheckable(True)   
        
        
        self.btn_original_config = QPushButton()
        self.btn_original_config.setIcon(get_icon("original_config"))
        self.btn_original_config.setIconSize(QSize(12, 12))
        self.btn_original_config.setCheckable(True)
        self.btn_original_config.setStyleSheet(StyleManager.BUTTON_ICON_STYLE) 
        self.btn_original_config.setCheckable(True)   
        
         
        layout.addWidget(self.btn_view)
        layout.addWidget(self.btn_anypoint)
        layout.addWidget(self.btn_panorama_config)
        layout.addWidget(self.btn_transformation)
        layout.addWidget(self.btn_original_config)
        layout.addStretch()

        self.setFixedWidth(30)