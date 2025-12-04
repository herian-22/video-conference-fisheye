import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QGroupBox, QGridLayout, QLineEdit, QFileDialog
)
from PySide6.QtCore import QSize, Signal
from src.models.config import get_icon
from src.view.components.confirmation_dialog_view import ConfirmationDialog
from src.view.components.history_item_layout_view import HistoryItemLayoutView
from src.view.components.style_view import StyleManager
import logging

logger = logging.getLogger(__name__)


class StartMenuView(QWidget):
    """Widget untuk start menu dengan form camera settings."""

    # Signal untuk dikirim ke controller
    start_camera_clicked = Signal(dict)

    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.selected_source = None

        # Widget storage for toggle visibility
        self.camera_widgets = []
        self.media_widgets = []
        self.camera_url_widgets = []

        self.main_layout = QVBoxLayout(self)
        self._setup_ui()

    def _setup_ui(self):
        """Setup user interface."""
        # Camera settings section
        camera_layout = QVBoxLayout()
        camera_layout.setSpacing(5)

        # Camera label
        camera_label = QLabel("Camera")
        camera_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)

        media_source = QGroupBox()
        media_source.setStyleSheet(StyleManager.SOURCE_MEDIA_BOX_STYLE)
        self.media_source_layout = QGridLayout(media_source)
        self.media_source_layout.setHorizontalSpacing(15)
        self.media_source_layout.setVerticalSpacing(10)
        self.media_source_layout.setColumnStretch(0, 1)
        self.media_source_layout.setColumnStretch(1, 2)

        # Labels
        media_source_label = QLabel("Media Source:")
        camera_param_label = QLabel("Camera Parameter:")

        self.media_source_combo = QComboBox()
        self.media_source_combo.setStyleSheet(StyleManager.COMBO_BOX_STYLE)
        self.media_source_combo.addItems(["Open Camera", "Load Media", "RTSP Stream"])
        self.media_source_combo.currentIndexChanged.connect(self.update_form)

        # Create forms for each mode
        self._create_camera_form()
        self._create_media_form()
        self._create_camera_url_form()

        self.camera_param_combo = QComboBox()
        self.camera_param_combo.addItems(["Default", "High Quality", "Low Latency"])

        # Add widgets to grid layout
        self.media_source_layout.addWidget(media_source_label, 0, 0)
        self.media_source_layout.addWidget(self.media_source_combo, 0, 1)
        self.media_source_layout.addWidget(camera_param_label, 2, 0)
        self.media_source_layout.addWidget(self.camera_param_combo, 2, 1)

        # Set minimum width for input column
        self.media_source_layout.setColumnMinimumWidth(1, 200)

        self.start_camera_btn = QPushButton("Start Camera")
        self.start_camera_btn.setStyleSheet(StyleManager.START_CAMERA_BUTTON_STYLE)
        self.start_camera_btn.clicked.connect(self._on_start_camera_clicked)
        # Add to camera layout
        camera_layout.addWidget(camera_label)
        camera_layout.addWidget(media_source)
        camera_layout.addWidget(self.start_camera_btn)

        # History section
        history_layout = QVBoxLayout()
        history_layout.setSpacing(5)

        history_label = QLabel("History")
        history_label.setStyleSheet(StyleManager.TEXT_LABEL_BOLD_STYLE)

        history_box = QGroupBox()
        history_box.setStyleSheet(StyleManager.HISTORY_BOX_STYLE)

        history_box_layout = QVBoxLayout(history_box)
        history_box_layout.setContentsMargins(8, 8, 8, 8)
        history_box_layout.setSpacing(6)

        # Example history items
        items = [
            ("Conference Room 1", "Camera: LRCP_ABCD_1"),
            ("Conference Room 2", "Camera: LRCP_ABCD_2"),
            ("Conference Room 3", "Camera: LRCP_ABCD_3"),
            ("Conference Room 4", "Camera: LRCP_ABCD_4"),
        ]

        for title, subtitle in items:
            history_list = HistoryItemLayoutView(title, subtitle)
            history_list.clicked.connect(
                lambda t=title: print("Clicked history:", t))
            history_box_layout.addWidget(history_list)

        # Add stretch at the bottom
        history_box_layout.addStretch()

        history_layout.addWidget(history_label)
        history_layout.addWidget(history_box)

        # Add sections to main layout
        self.main_layout.addLayout(camera_layout)
        self.main_layout.addSpacing(20)
        self.main_layout.addLayout(history_layout)
        self.main_layout.addStretch()
        self.update_form()
        self.update_camera_dropdown()

    def _on_start_camera_clicked(self):
        """Handler untuk tombol Start Camera."""
        # Collect settings from form
        settings = self.get_selected_values()

        # Emit signal dengan settings
        self.start_camera_clicked.emit(settings)

    def get_selected_values(self):
        """Ambil nilai yang dipilih dari form."""
        return {
            'media_source': self.media_source_combo.currentText(),
            'device': self.device_combo.currentText(),
            'camera_param': self.camera_param_combo.currentText()
        }

    def update_form(self):
        self.selected_source = self.media_source_combo.currentText()
        if self.selected_source == "Open Camera":
            self._show_camera_form()
        elif self.selected_source == "Load Media":
            self._show_media_form()
        elif self.selected_source == "RTSP Stream":
            self._show_camera_url_form()
        self.update_camera_dropdown()

    def _show_camera_form(self):
        for widget in self.camera_widgets:
            widget.setVisible(True)
        for widget in self.media_widgets:
            widget.setVisible(False)
        for widget in self.camera_url_widgets:
            widget.setVisible(False)

    def _show_media_form(self):
        for widget in self.media_widgets:
            widget.setVisible(True)
        for widget in self.camera_widgets:
            widget.setVisible(False)
        for widget in self.camera_url_widgets:
            widget.setVisible(False)

    def _show_camera_url_form(self):
        for widget in self.camera_url_widgets:
            widget.setVisible(True)
        for widget in self.camera_widgets:
            widget.setVisible(False)
        for widget in self.media_widgets:
            widget.setVisible(False)

    def _create_camera_form(self):
        """Form untuk mode 'Open Camera'."""
        self.device_label = QLabel("Device:")
        device_layout = QHBoxLayout()
        self.device_combo = QComboBox()
        self.device_combo.addItems(["Device 1", "Device 2", "Device 3"])

        self.device_refresh_btn = QPushButton()
        self.device_refresh_btn.setIcon(get_icon("refresh"))
        self.device_refresh_btn.setIconSize(QSize(18, 18))
        self.device_refresh_btn.setFixedSize(50, 28)
        self.device_refresh_btn.setStyleSheet(
            StyleManager.DEVICE_REFRESH_BUTTON_STYLE
        )
        device_layout.addWidget(self.device_combo)
        device_layout.addWidget(self.device_refresh_btn)
        self.camera_widgets.extend([self.device_label, self.device_combo, self.device_refresh_btn])
        self.media_source_layout.addWidget(self.device_label, 1, 0)
        self.media_source_layout.addLayout(device_layout, 1, 1)
        self.device_refresh_btn.clicked.connect(lambda: self.populate_camera_devices(refresh=True))
        self.populate_camera_devices(refresh=True, first_time=True)

    def _create_media_form(self):
        """Form untuk mode 'Load Media'."""
        self.media_label = QLabel("Media:")
        media_layout = QHBoxLayout()
        self.media_path_input = QLineEdit()
        self.media_path_input.setPlaceholderText("Select or enter file path...")

        self.open_file_btn = QPushButton("Browse...")
        self.open_file_btn.setFixedSize(80, 28)
        self.open_file_btn.setStyleSheet(
            StyleManager.DEVICE_REFRESH_BUTTON_STYLE
        )
        self.open_file_btn.clicked.connect(self.on_open_file_clicked)
        media_layout.addWidget(self.media_path_input)
        media_layout.addWidget(self.open_file_btn)
        self.media_widgets.extend([self.media_label, self.media_path_input, self.open_file_btn])
        self.media_source_layout.addWidget(self.media_label, 1, 0)
        self.media_source_layout.addLayout(media_layout, 1, 1)

    def _create_camera_url_form(self):
        """Form untuk mode 'RTSP Stream'."""
        self.camera_url_label = QLabel("URL:")
        url_layout = QHBoxLayout()
        self.camera_url_input = QLineEdit()
        self.camera_url_input.setPlaceholderText("rtsp://user:pass@ip:port/stream")
        url_layout.addWidget(self.camera_url_input)
        self.camera_url_widgets.extend([self.camera_url_label, self.camera_url_input])
        self.media_source_layout.addWidget(self.camera_url_label, 1, 0)
        self.media_source_layout.addLayout(url_layout, 1, 1)

    def populate_camera_devices(self, refresh=False, first_time=False):
        if refresh:
            try:
                self.controller.model.detect_cameras(force_refresh=True)
            except Exception as e:
                logger.exception("Detect cameras failed: %s", e)

        cameras = self.controller.get_available_cameras() or []
        self.device_combo.clear()
        if cameras:
            for index, name in cameras:
                self.device_combo.addItem(f"{name} (Index: {index})", index)
            if not first_time:
                ConfirmationDialog.success(self,  "Successfully populated camera list.")
        else:
            self.device_combo.addItem("No cameras detected", -1)

    def update_camera_dropdown(self):
        """Update the dropdown with camera names."""
        camera_names = self.controller.model.get_camera_names()
        if not camera_names:
            return
        if camera_names:
            self.camera_param_combo.clear()  # Clear existing items
            self.camera_param_combo.addItems(camera_names)
        else:
            self.camera_param_combo.addItem("No Parameters Found")

        if self.selected_source == "Load Media":
            media_cache = self.controller.model.cache_media_path
            media_param_cache = self.controller.model.current_media_parameters
            self.camera_param_combo.setCurrentText(media_param_cache)
            if not os.path.exists(media_cache):
                logger.warning(f"File media tidak ditemukan: {media_cache}, mengubah nilai menjadi ''.")
                self.media_path_input.setText("")
                self.controller.model.update_media_parameters_cache_from_json(params=media_param_cache,
                                                                              media="")
            else:
                self.media_path_input.setText(media_cache)
        elif self.selected_source == "Open Camera":
            cache_params = self.controller.model.current_camera_parameters[1]
            self.camera_param_combo.setCurrentText(cache_params)

    def on_open_file_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Media File",
            "",
            "Images & Videos (*.png *.jpg *.jpeg *.bmp *.gif *.mp4 *.avi *.mov *.mkv *.webm);"
        )
        if file_path:
            self.media_path_input.setText(file_path)