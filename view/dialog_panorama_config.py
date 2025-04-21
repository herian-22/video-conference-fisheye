from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                              QDoubleSpinBox, QSpinBox, QPushButton, QWidget)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap 

class PanoramaConfiguration(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PANORAMA CONFIGURATION")
        self.setFixedSize(400, 300)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        
        # Title label
        title_label = QLabel("PANORAMA CONFIGURATION")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 20px;")
        main_layout.addWidget(title_label)

        # image label
        image_label = QLabel()
        image_pixmap = QPixmap('/mnt/data/b0c492c2-a484-44d6-a40d-31f6ba231374.png')
        image_label.setPixmap(image_pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio))
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(image_label)
        
        # Configuration grid layout
        grid_layout = QHBoxLayout()
        grid_layout.setSpacing(20)
        
        # Left column
        left_column = QVBoxLayout()
        left_column.setSpacing(10)
        
        left_column.addWidget(QLabel("ALPHA:"))
        self.alpha_spin = QDoubleSpinBox()
        self.alpha_spin.setRange(0.0, 360.0)
        self.alpha_spin.setSingleStep(0.5)
        left_column.addWidget(self.alpha_spin)
        
        left_column.addWidget(QLabel("TOP:"))
        self.top_spin = QSpinBox()
        self.top_spin.setRange(0, 1000)
        left_column.addWidget(self.top_spin)
        
        left_column.addWidget(QLabel("LEFT:"))
        self.left_spin = QSpinBox()
        self.left_spin.setRange(0, 1000)
        left_column.addWidget(self.left_spin)
        
        # Right column
        right_column = QVBoxLayout()
        right_column.setSpacing(10)
        
        right_column.addWidget(QLabel("BETA:"))
        self.beta_spin = QDoubleSpinBox()
        self.beta_spin.setRange(0.0, 360.0)
        self.beta_spin.setSingleStep(0.5)
        right_column.addWidget(self.beta_spin)
        
        right_column.addWidget(QLabel("BTM:"))
        self.btm_spin = QSpinBox()
        self.btm_spin.setRange(0, 1000)
        right_column.addWidget(self.btm_spin)
        
        right_column.addWidget(QLabel("RIGHT:"))
        self.right_spin = QSpinBox()
        self.right_spin.setRange(0, 1000)
        right_column.addWidget(self.right_spin)
        
        grid_layout.addLayout(left_column)
        grid_layout.addLayout(right_column)
        main_layout.addLayout(grid_layout)
        
        # Button layout
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # OK button
        self.ok_button = QPushButton("OK")
        self.ok_button.setFixedWidth(100)
        self.ok_button.clicked.connect(self.accept)
        button_layout.addWidget(self.ok_button)
        
        # Cancel button
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(100)
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)
        
        main_layout.addLayout(button_layout)
        
        self.setStyleSheet("""
            QSpinBox, QDoubleSpinBox {
                background-color: white;
                color: black;
                border-radius: 4px;
                padding: 2px;
            }
            QPushButton {
                background-color: #00BFA5;
                color: white;
                border-radius: 5px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
        """)

    def get_values(self):
        """Return the current values from the spin boxes"""
        return {
            'alpha': self.alpha_spin.value(),
            'top': self.top_spin.value(),
            'left': self.left_spin.value(),
            'beta': self.beta_spin.value(),
            'btm': self.btm_spin.value(),
            'right': self.right_spin.value()
        }