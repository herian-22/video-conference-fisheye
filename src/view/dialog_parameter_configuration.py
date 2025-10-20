from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QGridLayout, QLineEdit, QWidget, QSpacerItem, QSizePolicy, QComboBox
)
from PySide6.QtGui import QFont, QCloseEvent
from PySide6.QtCore import Qt
from src.models.config import get_icon
import logging

logger = logging.getLogger(__name__)


class ParameterConfigurationDialog(QDialog):
    def __init__(self, parent=None, list_parameters=None, selected_parameters=None, data_parameters=None):
        super().__init__(parent)
        self.parameters_field = {}
        self.data_parameters = data_parameters
        self.setWindowTitle("Camera Parameter Configuration")
        self.setWindowIcon(get_icon("moil"))
        self.setMinimumWidth(500)
        self.list_parameters = list_parameters
        self.selected_parameters = selected_parameters
        
        # Main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 15, 20, 15)
        self.main_layout.setSpacing(15)

        # Title
        self._add_title()

        # Add vertical spacer
        self.main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # Parameter dropdown
        self._add_parameter_dropdown()

        # Parameters grid
        self._add_parameters_grid()

        self.selected_parameter()

        # Add stretch before buttons
        self.main_layout.addStretch()

        # Add buttons
        self._add_buttons()

    def _add_title(self):
        title_label = QLabel("Camera Parameter Configuration")
        title_label.setFont(QFont("Poppins", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

    def _add_parameter_dropdown(self):
        # Horizontal layout for parameter selection
        param_layout = QHBoxLayout()
        
        param_label = QLabel("Parameters:")
        self.param_combo = QComboBox()
        self.param_combo.addItems(self.list_parameters)  # Example parameters
        self.param_combo.setFixedWidth(200)
        self.param_combo.currentIndexChanged.connect(lambda: self.on_parameter_change())

        param_layout.addWidget(param_label)
        param_layout.addWidget(self.param_combo)
        param_layout.addStretch()
        
        self.main_layout.addLayout(param_layout)

    def on_parameter_change(self):
        """This function will be called whenever the selected parameter changes in the combo box."""
        self.selected_parameters = self.param_combo.currentText()
        self.update_grid()  # Update the grid with new data based on the selected parameter

    def selected_parameter(self):
        self.param_combo.setCurrentText(self.selected_parameters)

    def update_grid(self):
        # Get the data for the selected parameter
        data = self.data_parameters.get(self.selected_parameters, {})

        # List of fields and their corresponding keys in the data
        fields = [
            ("camera_name", "cameraName"),
            ("image_width", "imageWidth"),
            ("camera_fov", "cameraFov"),
            ("image_height", "imageHeight"),
            ("sensor_width", "cameraSensorWidth"),
            ("parameter_0", "parameter0"),
            ("sensor_height", "cameraSensorHeight"),
            ("parameter_1", "parameter1"),
            ("center_x", "iCx"),
            ("parameter_2", "parameter2"),
            ("center_y", "iCy"),
            ("parameter_3", "parameter3"),
            ("ratio", "ratio"),
            ("parameter_4", "parameter4"),
            ("calibration_ratio", "calibrationRatio"),
            ("parameter_5", "parameter5")
        ]

        # Loop through each field and update the corresponding QLineEdit
        for field_key, data_key in fields:
            # Check if the key exists in the data, and set the placeholder text accordingly
            if data_key in data:
                self.parameters_field[field_key].setPlaceholderText(str(data[data_key]))
            else:
                # If the key doesn't exist, set the placeholder text to an empty string
                self.parameters_field[field_key].setPlaceholderText("")

    def _add_parameters_grid(self):
        # Create a container widget with grid layout
        container = QWidget()
        self.grid_layout = QGridLayout(container)
        self.grid_layout.setContentsMargins(10, 10, 10, 10)
        self.grid_layout.setHorizontalSpacing(15)
        self.grid_layout.setVerticalSpacing(10)
        data = self.data_parameters.get(self.selected_parameters, {})
        # Add parameter fields (8 rows, 2 columns)
        self._add_parameter_field(0, 0, "Camera Name", data.get("cameraName", ""))
        self._add_parameter_field(0, 1, "Image Width", data.get("imageWidth", ""))
        self._add_parameter_field(1, 0, "Camera FoV", data.get("cameraFov", ""))
        self._add_parameter_field(1, 1, "Image Height", data.get("imageHeight", ""))
        self._add_parameter_field(2, 0, "Sensor Width", data.get("cameraSensorWidth", ""))
        self._add_parameter_field(2, 1, "Parameter 0", data.get("parameter0", ""))
        self._add_parameter_field(3, 0, "Sensor Height", data.get("cameraSensorHeight", ""))
        self._add_parameter_field(3, 1, "Parameter 1", data.get("parameter1", ""))
        self._add_parameter_field(4, 0, "Center X", data.get("iCx", ""))
        self._add_parameter_field(4, 1, "Parameter 2", data.get("parameter2", ""))
        self._add_parameter_field(5, 0, "Center Y", data.get("iCy", ""))
        self._add_parameter_field(5, 1, "Parameter 3", data.get("parameter3", ""))
        self._add_parameter_field(6, 0, "Ratio", data.get("ratio", ""))
        self._add_parameter_field(6, 1, "Parameter 4", data.get("parameter4", ""))
        self._add_parameter_field(7, 0, "Calibration Ratio", data.get("calibrationRatio", ""))
        self._add_parameter_field(7, 1, "Parameter 5", data.get("parameter5", ""))

        # Add container to main layout
        self.main_layout.addWidget(container)

    def _add_parameter_field(self, row, col, label_text, value=""):
        label = QLabel(label_text + ":")
        label.setAlignment(Qt.AlignRight)
        
        line_edit = QLineEdit()
        value = str(value)
        line_edit.setReadOnly(True)
        line_edit.setPlaceholderText(value)
        line_edit.setStyleSheet("""
            QLineEdit {
                background-color: #2A3240;
                color: white;
                font-size: 12px;
                font-weight: normal;
                padding: 6px;
                border-radius: 5px;
                border: 1px solid #444;
            }
        """)
        formatted_label = label_text.lower().replace(" ", "_")
        self.parameters_field[formatted_label] = line_edit
        self.grid_layout.addWidget(label, row, col*2, Qt.AlignCenter)
        self.grid_layout.addWidget(line_edit, row, col*2+1, Qt.AlignCenter)

    def _add_buttons(self):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        button_layout.setAlignment(Qt.AlignRight)

        self.save_button = QPushButton("Apply")
        self.save_button.setFixedWidth(100)
        self.save_button.clicked.connect(self.on_apply_clicked)

        # self.cancel_button = QPushButton("Cancel")
        # self.cancel_button.setFixedWidth(100)
        # self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.save_button)
        # button_layout.addWidget(self.cancel_button)

        self.main_layout.addLayout(button_layout)

    def get_data_parameters(self):
        return self.selected_parameters

    def on_apply_clicked(self):
        # Here you would implement the save functionality
        logger.info("Saving parameter configuration")
        self.accept()

    def closeEvent(self, event: QCloseEvent):
        self.reject()
        event.accept()