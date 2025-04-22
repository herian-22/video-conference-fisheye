from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                              QDoubleSpinBox, QSpinBox, QPushButton, QWidget, QGridLayout)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap 
from view.dialog_camera_settings import ClickableLabel

class PanoramaConfiguration(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("PANORAMA CONFIGURATION")
        self.setFixedSize(700, 600)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 15, 20, 20)  # Add margins around the main layout
        main_layout.setSpacing(15)  # Increased spacing between elements
        
        # Title label
        title_label = QLabel("PANORAMA CONFIGURATION")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            font-size: 18px; 
            font-weight: bold; 
            margin-bottom: 10px;
            padding-top: 10px;
        """)
        main_layout.addWidget(title_label)
        main_layout.addSpacing(5)  # Add extra space after title

        pixmap = QPixmap("assets/syue_7.png")
        if pixmap.isNull():
            print("Error: Image not found or could not be loaded.")

        image_label = ClickableLabel()
        image_label.setPixmap(pixmap.scaled(400, 400,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation))
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setStyleSheet("margin-bottom: 15px;")
        main_layout.addWidget(image_label)
        
        # Alpha Max section
        alpha_max_layout = QHBoxLayout()
        alpha_max_layout.setSpacing(10)  # Space between label and spinbox
        alpha_max_layout.addWidget(QLabel("Alpha Max:"))
        self.alphamax_spin = QDoubleSpinBox()
        self.alphamax_spin.setRange(0.0, 360.0)
        self.alphamax_spin.setSingleStep(0.5)
        alpha_max_layout.addWidget(self.alphamax_spin)
        alpha_max_layout.addStretch()
        main_layout.addLayout(alpha_max_layout)
        main_layout.addSpacing(10)  # Space before grid
        
        # Configuration grid layout - 3 columns x 2 rows
        grid_layout = QGridLayout()
        # grid_layout.setHorizontalSpacing(15)  # Increased horizontal spacing
        grid_layout.setVerticalSpacing(15)    # Increased vertical spacing
        grid_layout.setContentsMargins(10, 10, 10, 10)  # Margins inside grid
        
        # First row
        grid_layout.addWidget(QLabel("Alpha:"), 0, 0)
        self.alpha_spin = QDoubleSpinBox()
        self.alpha_spin.setRange(0.0, 1000.0)
        self.alpha_spin.setSingleStep(0.5)
        grid_layout.addWidget(self.alpha_spin, 0, 1)
        
        grid_layout.addWidget(QLabel("Crop Top:"), 0, 2)
        self.crop_top_spin = QDoubleSpinBox()
        self.crop_top_spin.setRange(0.0, 1000.0)
        self.crop_top_spin.setSingleStep(0.5)
        grid_layout.addWidget(self.crop_top_spin, 0, 3)
        
        grid_layout.addWidget(QLabel("Crop Right:"), 0, 4)
        self.crop_right_spin = QDoubleSpinBox()
        self.crop_right_spin.setRange(0.0, 1000.0)
        self.crop_right_spin.setSingleStep(0.5)
        grid_layout.addWidget(self.crop_right_spin, 0, 5)
        
        # Second row
        grid_layout.addWidget(QLabel("Beta:"), 1, 0)
        self.beta_spin = QDoubleSpinBox()
        self.beta_spin.setRange(0.0, 1000.0)
        self.beta_spin.setSingleStep(0.5)
        grid_layout.addWidget(self.beta_spin, 1, 1)
        
        grid_layout.addWidget(QLabel("Crop Btm:"), 1, 2)
        self.crop_btm_spin = QDoubleSpinBox()
        self.crop_btm_spin.setRange(0.0, 1000.0)
        self.crop_btm_spin.setSingleStep(0.5)
        grid_layout.addWidget(self.crop_btm_spin, 1, 3)
        
        grid_layout.addWidget(QLabel("Crop Left:"), 1, 4)
        self.crop_left_spin = QDoubleSpinBox()
        self.crop_left_spin.setRange(0.0, 1000.0)
        self.crop_left_spin.setSingleStep(0.5)
        grid_layout.addWidget(self.crop_left_spin, 1, 5)
        
        main_layout.addLayout(grid_layout)
        main_layout.addStretch()  # Push everything up
        
        # Button layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)  # Space between buttons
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
                padding: 6px;
                min-width: 100px; 
                min-height: 20px;
                font-size: 12px;
            }
            QPushButton {
                background-color: #00BFA5;
                color: white;
                border-radius: 5px;
                padding: 8px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QLabel {
                font-size: 13px;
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
            'right': self.right_spin.value(),
            'alphamax': self.alphamax_spin.value()
        }