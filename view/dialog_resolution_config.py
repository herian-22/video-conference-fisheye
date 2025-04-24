from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, 
                             QRadioButton, QButtonGroup, 
                             QDialogButtonBox)

class ResolutionConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Panorama Resolution Configuration")
        self.setFixedSize(300, 220)
        self.selected_resolution = None
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Title label
        title_label = QLabel("Select Panorama Resolution")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Resolution options
        self.resolutions = [
            ("1280 x 720 (HD)", "1280x720"),
            ("1920 x 1080 (Full HD)", "1920x1080"),
            ("2560 x 1440 (QHD)", "2560x1440"),
            ("3840 x 2160 (4K UHD)", "3840x2160")
        ]
        
        self.button_group = QButtonGroup()
        
        for i, (text, res) in enumerate(self.resolutions):
            radio = QRadioButton(text)
            self.button_group.addButton(radio, i)
            layout.addWidget(radio)
        
        # Set default selection (Full HD)
        self.button_group.button(1).setChecked(True)
        
        # Dialog buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def get_selected_resolution(self):
        if self.exec_() == QDialog.Accepted:
            selected_id = self.button_group.checkedId()
            if selected_id != -1:
                return self.resolutions[selected_id][1]
        return None