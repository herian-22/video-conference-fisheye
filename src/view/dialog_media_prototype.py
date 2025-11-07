import json
import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QGridLayout, QComboBox, QLineEdit, QWidget, QFileDialog, QSpacerItem,
    QSizePolicy, QMessageBox, QToolButton
)
from PySide6.QtGui import QFont, QCloseEvent
from PySide6.QtCore import Qt, QSize, QTimer
from src.models.config import get_icon
from src.models.styles import StyleManager
from src.view.dialog_parameter_configuration import ParameterConfigurationDialog
import logging

logger = logging.getLogger(__name__)
from src.models.config import resource_path
from src.models.cache_model import get_cache_dir


class MediaSourceDialogPrototype(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.selected_device_index = None
        self.selected_camera_name = None
        self.selected_camera_parameter = None
        self.out_path = resource_path("models/util/camera_parameters_prototype.json")
        self.data = None
        self.controller = controller
        self.setWindowTitle("Select Media Source")
        self.setWindowIcon(get_icon("moil"))
        self.setFixedSize(600, 300)

        # Variables to store data
        self.selected_source = None
        self.camera_device_index = None
        self.media_path = None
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
        source_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.source_selector = QComboBox()
        self.source_selector.addItems(["Open Camera", "Load Media"])
        # self.source_selector.addItems(["Open Camera", "Load Media"])
        self.source_selector.currentIndexChanged.connect(self.update_form)
        self.source_selector.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.source_selector.setFixedWidth(315)

        source_hbox = QHBoxLayout()
        source_hbox.addWidget(source_label)
        source_hbox.addWidget(self.source_selector)
        self.main_layout.addLayout(source_hbox)

        # Add vertical spacer
        self.main_layout.addSpacerItem(QSpacerItem(10, 15, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # Container for dynamic form
        self.form_container = QWidget()
        self.form_layout = QGridLayout()
        self.form_layout.setContentsMargins(0, 0, 0, 0)
        self.form_layout.setHorizontalSpacing(15)
        self.form_layout.setVerticalSpacing(15)
        self.form_container.setLayout(self.form_layout)
        self.main_layout.addWidget(self.form_container)

        # Widget storage for toggle visibility
        self.camera_widgets = []
        self.media_widgets = []

        # Create forms for each mode
        self._create_camera_form()
        self._create_media_form()

        # Parameter section
        self.param_label = QLabel("Camera Parameter:")
        self.param_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.param_combo = QComboBox()
        self.param_combo.setFixedWidth(200)
        self.param_combo.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        self.config_button = QPushButton("Configure")
        self.config_button.setToolTip("Configure Camera Parameters")
        self.config_button.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.config_button.setFixedWidth(100)
        self.config_button.clicked.connect(self.on_config_clicked)

        param_hbox = QHBoxLayout()
        param_hbox.addWidget(self.param_label)
        param_hbox.addStretch()
        param_hbox.addWidget(self.param_combo)
        param_hbox.addWidget(self.config_button)
        param_hbox.setSpacing(15)

        self.main_layout.addLayout(param_hbox)

        # Initialize view

        # Add stretch before buttons
        self.main_layout.addStretch()

        # Add buttons
        self._add_buttons()

        # self.check_json_first_time()
        self.update_form()
        self.update_camera_dropdown()

    def errorMessage(self, reason):
        # tampilkan error dulu
        err_box = QMessageBox(self)
        err_box.setIcon(QMessageBox.Critical)
        err_box.setWindowTitle("Error")
        err_box.setText(reason)

        # Terapkan style
        err_box.setStyleSheet("""
                            QMessageBox {
                                background-color: #222831;
                                color: white;
                                font-family: Arial;
                                min-width: 900px;
                                min-height: 900px;
                            }

                            QMessageBox QPushButton {
                                min-width: 80px;
                                padding: 5px 10px;
                                border-radius: 4px;
                                border: 1px solid #444;
                            }

                            QMessageBox QPushButton[text="Yes"],
                            QMessageBox QPushButton[text="&Yes"] {
                                background-color: #00473E; 
                                color: white; 
                                font-size: 14px;
                                padding: 4px 8px; 
                                border-radius: 5px;
                                border: none;  
                            }
                            QMessageBox QPushButton[text="Yes"]:hover,
                            QMessageBox QPushButton[text="&Yes"]:hover {
                                background-color: #008E76;
                            }

                            QMessageBox QPushButton[text="No"],
                            QMessageBox QPushButton[text="&No"] {
                                background-color: #8A0000; 
                                color: white; 
                                font-size: 14px;
                                padding: 4px 8px; 
                                border-radius: 5px;
                                border: none;  
                            }
                            QMessageBox QPushButton[text="No"]:hover,
                            QMessageBox QPushButton[text="&No"]:hover {
                                background-color: #FF4C4C;
                            }

                            QMessageBox QPushButton[text="OK"],
                            QMessageBox QPushButton[text="&OK"] {
                                background-color: #00473E;
                                color: white;
                            }
                            QMessageBox QPushButton[text="OK"]:hover,
                            QMessageBox QPushButton[text="&OK"]:hover {
                                background-color: #008E76;
                            }
                            QMessageBox QPushButton[text="OK"]:pressed,
                            QMessageBox QPushButton[text="&OK"]:pressed {
                                background-color: #00735C;
                            }
                        """)

        err_box.exec()
        # lanjut ke blok else (buka dialog manual)

    def successMessage(self, message: str, title: str = "Success"):
        # tampilkan success
        ok_box = QMessageBox(self)
        ok_box.setIcon(QMessageBox.Information)  # tidak ada ikon 'Success', pakai Information
        ok_box.setWindowTitle(title)
        ok_box.setText(message)
        ok_box.setStandardButtons(QMessageBox.Ok)

        # Terapkan style (disamakan dengan errorMessage)
        ok_box.setStyleSheet("""
            QMessageBox {
                background-color: #222831;
                color: white;
                font-family: Arial;
                min-width: 900px;
                min-height: 900px;
            }

            QMessageBox QPushButton {
                min-width: 80px;
                padding: 6px 12px;
                border-radius: 4px;
                border: 1px solid #444;
            }

            QMessageBox QPushButton[text="OK"],
            QMessageBox QPushButton[text="&OK"] {
                background-color: #00473E;
                color: white;
            }
            QMessageBox QPushButton[text="OK"]:hover,
            QMessageBox QPushButton[text="&OK"]:hover {
                background-color: #008E76;
            }
            QMessageBox QPushButton[text="OK"]:pressed,
            QMessageBox QPushButton[text="&OK"]:pressed {
                background-color: #00735C;
            }
        """)

        ok_box.exec()

    def check_json_first_time(self):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = os.path.join(get_cache_dir(), "cache")
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            self.controller.model.load_parameters_from_json()
            self.controller.model.load_camera_parameters_cache_from_json()
            self.param_combo.clear()
            self.update_camera_dropdown()

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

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
        # self.ok_button.setStyleSheet(StyleManager.OK_BUTTON_STYLE)
        self.ok_button.clicked.connect(self.on_ok_clicked)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(100)
        self.cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #8A0000; 
                color: white; 
                font-size: 14px;
                padding: 4px 8px; 
                border-radius: 5px;
                border: none;
            }QPushButton:hover {
                background-color: #FF4C4C;
            } """)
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
        self.update_camera_dropdown()

    def _show_media_form(self):
        for widget in self.media_widgets:
            widget.setVisible(True)
        for widget in self.camera_widgets:
            widget.setVisible(False)
        self.update_camera_dropdown()

    def _create_camera_form(self):
        self.device_id_label = QLabel("Device:")
        self.device_id_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.device_id_label.setFixedWidth(120)

        self.device_id_combo = QComboBox()
        self.device_id_combo.setFixedWidth(270)
        self.device_id_combo.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        self.refresh_button = QPushButton()
        self.refresh_button.setIcon(get_icon("refresh"))
        self.refresh_button.setStyleSheet(StyleManager.TOOLTIP_STYLE)
        self.refresh_button.setIconSize(QSize(16, 16))
        self.refresh_button.setToolTip("Refresh device list")
        self.refresh_button.setMinimumSize(25, 25)
        self.refresh_button.clicked.connect(lambda: self.populate_camera_devices(refresh=True))

        device_id_layout = QHBoxLayout()
        device_id_layout.addWidget(self.device_id_label)
        device_id_layout.addStretch()
        device_id_layout.addWidget(self.device_id_combo)
        device_id_layout.addWidget(self.refresh_button)
        device_id_layout.setSpacing(15)

        self.form_layout.addLayout(device_id_layout, 0, 0)
        self.camera_widgets.extend([self.device_id_label, self.device_id_combo, self.refresh_button])
        self.populate_camera_devices(refresh=True, first_time=True)

    def populate_camera_devices(self, refresh=False, first_time=False):
        if refresh:
            try:
                self.controller.model.detect_cameras(force_refresh=True)
            except Exception as e:
                logger.exception("Detect cameras failed: %s", e)

        cameras = self.controller.get_available_cameras() or []
        self.device_id_combo.clear()
        if cameras:
            for index, name in cameras:
                self.device_id_combo.addItem(f"{name} (Index: {index})", index)
            if not first_time:
                self.successMessage("Successfully populated camera list.")
        else:
            self.device_id_combo.addItem("No cameras detected", -1)

    def update_camera_dropdown(self):
        """Update the dropdown with camera names."""
        camera_names = self.controller.model.get_camera_names()
        if not camera_names:
            return
        if camera_names:
            self.param_combo.clear()  # Clear existing items
            self.param_combo.addItems(camera_names)
        else:
            self.param_combo.addItem("No Parameters Found")

        if self.selected_source == "Load Media":
            media_cache = self.controller.model.cache_media_path
            media_param_cache = self.controller.model.current_media_parameters
            self.param_combo.setCurrentText(media_param_cache)
            if not os.path.exists(media_cache):
                logger.warning(f"File media tidak ditemukan: {media_cache}, mengubah nilai menjadi ''.")
                self.media_path_input.setText("")  # Mengubah nilai menjadi string kosong jika file tidak ditemukan
                self.controller.model.update_media_parameters_cache_from_json(params=media_param_cache,
                                                                              media="")
            else:
                self.media_path_input.setText(media_cache)
        elif self.selected_source == "Open Camera":
            cache_params = self.controller.model.current_camera_parameters[1]
            self.param_combo.setCurrentText(cache_params)

    def _create_media_form(self):
        # Media Path
        self.media_path_label = QLabel("File Path:")
        self.media_path_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.media_path_input = QLineEdit()
        self.media_path_input.setPlaceholderText("Select or enter file path...")
        self.media_path_input.setStyleSheet("""
            QLineEdit {
                background-color: #2A3240;
                color: white;
                font-size: 12px;
                padding: 5px;
                border-radius: 5px;
                border: 1px solid #444;
            }
        """)
        self.media_path_input.setFixedWidth(200)
        self.media_path_input.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        self.open_file_button = QPushButton("Browse...")
        self.open_file_button.setFixedWidth(100)
        self.open_file_button.clicked.connect(self.on_open_file_clicked)

        media_path_layout = QHBoxLayout()
        media_path_layout.addWidget(self.media_path_label)
        media_path_layout.addStretch()
        media_path_layout.addWidget(self.media_path_input)
        media_path_layout.addWidget(self.open_file_button)

        self.form_layout.addLayout(media_path_layout, 0, 0)
        self.media_widgets.extend([self.media_path_label, self.media_path_input, self.open_file_button])

    def on_open_file_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Media File",
            "",
            "Images & Videos (*.png *.jpg *.jpeg *.bmp *.gif *.mp4 *.avi *.mov *.mkv *.webm);"
        )
        if file_path:
            self.media_path_input.setText(file_path)

    def on_config_clicked(self):
        get_selected_param = self.param_combo.currentText()
        parameters = self.controller.model.camera_parameters
        data = self.controller.model.data
        dialog = ParameterConfigurationDialog(self, parameters, get_selected_param, data)
        if dialog.exec() == QDialog.Accepted:
            self.param_combo.setCurrentText(dialog.get_data_parameters())
            logger.info("Parameter configuration saved")
        else:
            logger.info("Parameter configuration cancelled")

    def on_ok_clicked(self):
        if self.param_combo.currentText() == "":
            return self.errorMessage("Camera Parameter cannot be empty")

        if self.selected_source == "Open Camera":
            self.camera_device_index = self.device_id_combo.currentData()
            self.selected_camera_parameter = self.param_combo.currentText()
            if self.camera_device_index is not None and self.camera_device_index != -1:
                self.selected_device_index = self.camera_device_index
                self.selected_camera_name = self.device_id_combo.currentText()
                self.controller.model.update_camera_parameters_cache_from_json(self.selected_device_index,
                                                                               self.selected_camera_parameter)
            else:
                self.errorMessage("No valid camera selected.")
                logger.error("No valid camera selected.")
                return
        elif self.selected_source == "Load Media":
            self.media_path = self.media_path_input.text().strip()
            self.selected_camera_parameter = self.param_combo.currentText()
            self.controller.model.update_media_parameters_cache_from_json(self.selected_camera_parameter,
                                                                          self.media_path)
            if not self.media_path:
                self.errorMessage("Media path cannot be empty.")
                logger.error("Media path cannot be empty.")
                return

        self.accept()

    def get_selected_values(self):
        if self.selected_source == "Open Camera":
            return {
                "parameter": self.param_combo.currentText(),
                "source": "camera",
                "media_path": self.camera_device_index
            }
        elif self.selected_source == "Load Media":
            return {
                "parameter": self.param_combo.currentText(),
                "source": "media",
                "media_path": self.media_path,
            }

    def get_selected_name(self):
        """Mengambil nilai perangkat yang dipilih."""
        return {"device_name": self.selected_camera_name}

    def closeEvent(self, event: QCloseEvent):
        self.reject()
        event.accept()

