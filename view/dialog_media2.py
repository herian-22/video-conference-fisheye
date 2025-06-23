import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QGridLayout, QComboBox, QLineEdit, QWidget, QFileDialog, QSpacerItem,
    QSizePolicy
)
from PySide6.QtGui import QFont, QCloseEvent
from PySide6.QtCore import Qt
from config import get_icon
from view.dialog_parameter_configuration import ParameterConfigurationDialog
import logging

logger = logging.getLogger(__name__)


class MediaSourceDialog2(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.setWindowTitle("Select Media Source")
        self.setWindowIcon(get_icon("moil"))

        # Variables to store data
        self.selected_source = None
        self.camera_device_index = None
        self.media_path = ""
        self.parameter = None

        # Main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(30, 25, 30, 25)
        self.main_layout.setSpacing(15)

        # Title
        self._add_title()

        # Add vertical spacer for better title separation
        self.main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # Dropdown "Select Media"
        source_label = QLabel("Media Source:")
        source_label.setAlignment(Qt.AlignLeft)

        self.source_selector = QComboBox()
        self.source_selector.addItems(["Open Camera", "Load Media"])
        self.source_selector.currentIndexChanged.connect(self.update_form)
        self.source_selector.setFixedWidth(250)

        source_hbox = QHBoxLayout()
        source_hbox.addWidget(source_label)
        source_hbox.addSpacerItem(QSpacerItem(20, 0, QSizePolicy.Fixed, QSizePolicy.Minimum))
        source_hbox.addWidget(self.source_selector)
        source_hbox.addStretch()
        self.main_layout.addLayout(source_hbox)

        # Add vertical spacer
        self.main_layout.addSpacerItem(QSpacerItem(10, 15, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # Container for dynamic form
        self.form_container = QWidget()
        self.form_layout = QGridLayout()
        self.form_layout.setContentsMargins(10, 10, 10, 10)
        self.form_layout.setHorizontalSpacing(10)
        self.form_layout.setVerticalSpacing(10)
        self.form_container.setLayout(self.form_layout)
        self.main_layout.addWidget(self.form_container)

        # Parameter section (top of form)
        self.param_label = QLabel("Camera Parameter:")
        self.param_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        self.param_combo = QComboBox()
        self.param_combo.addItems(["Default", "Custom"])
        
        self.config_button = QPushButton("Configure")
        self.config_button.setFixedWidth(100)
        self.config_button.clicked.connect(self.on_config_clicked)

        param_hbox = QHBoxLayout()
        param_hbox.addWidget(self.param_combo)
        param_hbox.addSpacerItem(QSpacerItem(10, 0, QSizePolicy.Fixed, QSizePolicy.Minimum))
        param_hbox.addWidget(self.config_button)
        param_hbox.setSpacing(10)

        self.form_layout.addWidget(self.param_label, 0, 0)
        self.form_layout.addLayout(param_hbox, 0, 1)

        # Widget storage for toggle visibility
        self.camera_widgets = []
        self.media_widgets = []

        # Create forms for each mode
        self._create_camera_form(row_start=1)
        self._create_media_form(row_start=1)

        # Initialize view
        self.update_form()

        # Add stretch before buttons
        self.main_layout.addStretch()

        # Add buttons
        self._add_buttons()

    def _add_title(self):
        title_label = QLabel("Media Source Selection")
        title_label.setFont(QFont("Poppins", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

    def _add_buttons(self):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        button_layout.setAlignment(Qt.AlignRight)

        self.ok_button = QPushButton("OK")
        self.ok_button.setFixedWidth(100)
        self.ok_button.clicked.connect(self.on_ok_clicked)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(100)
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        self.main_layout.addLayout(button_layout)

    def update_form(self):
        self.selected_source = self.source_selector.currentText()
        if self.selected_source == "Open Camera":
            self._show_camera_form()
        elif self.selected_source == "Load Media":
            self._show_media_form()

    def _show_camera_form(self):
        for widget in self.camera_widgets:
            widget.setVisible(True)
        for widget in self.media_widgets:
            widget.setVisible(False)

    def _show_media_form(self):
        for widget in self.media_widgets:
            widget.setVisible(True)
        for widget in self.camera_widgets:
            widget.setVisible(False)
            
    def _create_camera_form(self, row_start=1):
        row = row_start

        # Type Cam - with added spacing
        self.type_cam_label = QLabel("Camera Type:")
        self.type_cam_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        self.type_cam_combo = QComboBox()
        self.type_cam_combo.addItems(["USB", "CSI", "IP"])
        
        # Add vertical spacer above camera type
        self.form_layout.addItem(QSpacerItem(10, 10, QSizePolicy.Minimum, QSizePolicy.Fixed), row, 0, 1, 2)
        row += 1
        
        self.form_layout.addWidget(self.type_cam_label, row, 0)
        self.form_layout.addWidget(self.type_cam_combo, row, 1)
        self.camera_widgets.extend([self.type_cam_label, self.type_cam_combo])
        
        # Add vertical spacer below camera type
        self.form_layout.addItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed), row+1, 0, 1, 2)
        row += 2

        # Device ID (rest remains the same)
        self.device_id_label = QLabel("Device:")
        self.device_id_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        self.device_id_combo = QComboBox()
        
        self.refresh_button = QPushButton()
        self.refresh_button.setIcon(get_icon("refresh"))
        self.refresh_button.setToolTip("Refresh device list")
        self.refresh_button.setFixedSize(30, 30)
        self.refresh_button.clicked.connect(lambda: self.populate_camera_devices(refresh=True))

        device_id_layout = QHBoxLayout()
        device_id_layout.addWidget(self.device_id_combo)
        device_id_layout.addSpacerItem(QSpacerItem(10, 0, QSizePolicy.Fixed, QSizePolicy.Minimum))
        device_id_layout.addWidget(self.refresh_button)
        device_id_layout.setSpacing(5)

        self.form_layout.addWidget(self.device_id_label, row, 0)
        self.form_layout.addLayout(device_id_layout, row, 1)
        self.camera_widgets.extend([self.device_id_label, self.device_id_combo, self.refresh_button])

        # Populate camera devices
        self.populate_camera_devices()

    def populate_camera_devices(self, refresh=False):
        if refresh:
            self.controller.model.detect_cameras(force_refresh=True)
        cameras = self.controller.get_available_cameras()
        self.device_id_combo.clear()
        if cameras:
            for index, name in cameras:
                self.device_id_combo.addItem(f"{name} (Index: {index})", index)
        else:
            self.device_id_combo.addItem("No cameras detected", -1)

    def _create_media_form(self, row_start=1):
        row = row_start

        # Media Path
        self.media_path_label = QLabel("File Path:")
        self.media_path_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        self.media_path_input = QLineEdit()
        self.media_path_input.setPlaceholderText("Select or enter file path...")
        self.media_path_input.setStyleSheet("""
            QLineEdit {
                background-color: #2A3240;
                color: white;
                font-size: 12px;
                padding: 6px;
                border-radius: 5px;
                border: 1px solid #444;
            }
        """)
        
        self.open_file_button = QPushButton("Browse...")
        self.open_file_button.setFixedWidth(100)
        self.open_file_button.clicked.connect(self.on_open_file_clicked)

        media_path_layout = QHBoxLayout()
        media_path_layout.addWidget(self.media_path_input)
        media_path_layout.addSpacerItem(QSpacerItem(10, 0, QSizePolicy.Fixed, QSizePolicy.Minimum))
        media_path_layout.addWidget(self.open_file_button)
        media_path_layout.setSpacing(5)

        self.form_layout.addWidget(self.media_path_label, row, 0)
        self.form_layout.addLayout(media_path_layout, row, 1)
        self.media_widgets.extend([self.media_path_label, self.media_path_input, self.open_file_button])

    def on_open_file_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Media File", 
            "", 
            "Media Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)"
        )
        if file_path:
            self.media_path_input.setText(file_path)

    def on_config_clicked(self):
        dialog = ParameterConfigurationDialog(self)
        if dialog.exec() == QDialog.Accepted:
            logger.info("Parameter configuration saved")
        else:
            logger.info("Parameter configuration cancelled")

    def on_ok_clicked(self):
        if self.selected_source == "Open Camera":
            self.camera_device_index = self.device_id_combo.currentData()
            if self.camera_device_index is None or self.camera_device_index == -1:
                logger.error("No valid camera selected.")
                return
        elif self.selected_source == "Load Media":
            self.media_path = self.media_path_input.text().strip()
            if not self.media_path:
                logger.error("Media path cannot be empty.")
                return

        self.accept()

    def get_selected_values(self):
        base_data = {
            "parameter": self.param_combo.currentText()
        }

        if self.selected_source == "Open Camera":
            return {
                **base_data,
                "source": "camera",
                "device_index": self.camera_device_index,
                "camera_type": self.type_cam_combo.currentText()
            }
        elif self.selected_source == "Load Media":
            return {
                **base_data,
                "source": "media",
                "media_path": self.media_path,
            }

    def closeEvent(self, event: QCloseEvent):
        self.reject()
        event.accept()