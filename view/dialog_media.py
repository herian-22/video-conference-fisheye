from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton, QWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


from PySide6.QtWidgets import QFileDialog

class MediaSourceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Media Source")
        self.setFixedSize(600, 300)

        # Tambahkan atribut untuk menyimpan path file yang dipilih
        self.selected_file_path = None

        # Main Layout
        self.main_layout = QVBoxLayout()

        # Title
        title_label = QLabel("SELECT MEDIA SOURCE")
        title_font = QFont("Poppins", 16, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

        # Source Selection
        source_layout = QHBoxLayout()
        source_label = QLabel("Source")
        self.source_combo = QComboBox()
        self.source_combo.addItems(["Camera", "Media"])
        self.source_combo.currentIndexChanged.connect(self.update_layout)
        source_layout.addWidget(source_label)
        source_layout.addWidget(self.source_combo)

        # Forms for Camera and Media
        self.camera_form = self.create_camera_form()
        self.media_form = self.create_media_form()

        # Add forms to the main layout
        self.main_layout.addLayout(source_layout)
        self.main_layout.addWidget(self.camera_form)
        self.main_layout.addWidget(self.media_form)

        # Buttons
        button_layout = QHBoxLayout()
        self.cancel_button = QPushButton("Cancel")
        self.ok_button = QPushButton("Ok")
        self.ok_button.clicked.connect(self.accept)  # Tombol Ok akan menerima dialog
        self.cancel_button.clicked.connect(self.reject)  # Tombol Cancel menutup dialog
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.ok_button)
        self.main_layout.addLayout(button_layout)

        # Set Main Layout
        self.setLayout(self.main_layout)

        # Initialize Layout
        self.update_layout()

    def create_camera_form(self):
        """Create the form for Camera."""
        form_widget = QVBoxLayout()

        # ID Input
        id_layout = QHBoxLayout()
        id_label = QLabel("Id")
        id_input = QLineEdit()
        id_layout.addWidget(id_label)
        id_layout.addWidget(id_input)
        form_widget.addLayout(id_layout)

        # Parameter Selection
        parameter_layout = QHBoxLayout()
        parameter_label = QLabel("Select Parameter")
        parameter_combo = QComboBox()
        parameter_combo.addItems(["Default", "Custom"])
        self.config_button_camera = QPushButton("Config")  # Definisikan tombol untuk Camera
        parameter_layout.addWidget(parameter_label)
        parameter_layout.addWidget(parameter_combo)
        parameter_layout.addWidget(self.config_button_camera)
        form_widget.addLayout(parameter_layout)

        container = QWidget()
        container.setLayout(form_widget)
        return container

    def create_media_form(self):
        """Create the form for Media."""
        form_widget = QVBoxLayout()

        # Media Path Input
        media_path_layout = QHBoxLayout()
        media_label = QLabel("Media Path")
        self.media_input = QLineEdit()  # Media Input untuk path file
        self.select_file_button = QPushButton("Select File")
        self.select_file_button.clicked.connect(self.select_file)
        media_path_layout.addWidget(media_label)
        media_path_layout.addWidget(self.media_input)
        media_path_layout.addWidget(self.select_file_button)
        form_widget.addLayout(media_path_layout)

        # Parameter Selection
        parameter_layout = QHBoxLayout()
        parameter_label = QLabel("Select Parameter")
        parameter_combo = QComboBox()
        parameter_combo.addItems(["Default", "Custom"])
        self.config_button_media = QPushButton("Config")  # Definisikan tombol untuk Media
        parameter_layout.addWidget(parameter_label)
        parameter_layout.addWidget(parameter_combo)
        parameter_layout.addWidget(self.config_button_media)
        form_widget.addLayout(parameter_layout)

        container = QWidget()
        container.setLayout(form_widget)
        return container

    def select_file(self):
        """Handle file selection."""
        file_dialog = QFileDialog(self)
        file_dialog.setFileMode(QFileDialog.ExistingFile)
        file_dialog.setNameFilter("Media Files (*.mp4 *.avi *.mkv *.png *.jpg);;All Files (*)")
        if file_dialog.exec():
            self.selected_file_path = file_dialog.selectedFiles()[0]
            self.media_input.setText(self.selected_file_path)

    def get_selected_file_path(self):
        """Return the selected file path."""
        return self.selected_file_path

    def update_layout(self):
        """Show/Hide forms based on the selected source."""
        if self.source_combo.currentText() == "Camera":
            self.camera_form.setVisible(True)
            self.media_form.setVisible(False)
        elif self.source_combo.currentText() == "Media":
            self.camera_form.setVisible(False)
            self.media_form.setVisible(True)
