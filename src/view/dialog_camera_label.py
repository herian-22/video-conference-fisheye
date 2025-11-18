# views/dialog_camera_label.py
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QComboBox, QSpinBox, QPushButton
)
from src.models.config import get_icon
from src.models.styles import StyleManager


class DialogCameraLabel(QDialog):
    def __init__(self, parent=None, initial_values=None):
        super().__init__(parent)
        self.setWindowTitle("Camera Label Settings")
        self.setWindowIcon(get_icon("label"))
        self.setMinimumWidth(300)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint)

        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)

        # === Label Name ===
        label_name_layout = QHBoxLayout()
        label_name_label = QLabel("Label Name:")
        self.label_name_edit = QLineEdit()
        self.label_name_edit.setMaxLength(13)
        self.label_name_edit.textChanged.connect(self._on_label_text_changed)
        self.label_name_edit.setStyleSheet("""
            QLineEdit {
                background: #2A3240;
                color: white;
                font-size: 14px;
                padding: 7px;
                border-radius: 5px;
                border: 1px solid white;
            }
            QLineEdit:focus {
                border: 1px solid #8B8B8B;
            }
        """)
        label_name_layout.addWidget(label_name_label)
        label_name_layout.addWidget(self.label_name_edit)

        # === Font Size ===
        font_size_layout = QHBoxLayout()
        font_size_label = QLabel("Font Size:")
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 20)
        self.font_size_spin.setStyleSheet(StyleManager.generate_spinbox_style())
        font_size_layout.addWidget(font_size_label)
        font_size_layout.addWidget(self.font_size_spin)

        # === Position ===
        position_layout = QHBoxLayout()
        position_label = QLabel("Position:")
        self.position_combo = QComboBox()
        self.position_combo.addItems([
            "Center",
            "Top",
            "Top Right", 
            "Top Left",
            "Bottom",
            "Bottom Left", 
            "Bottom Right"
        ])
        self.position_combo.setStyleSheet("""
            QComboBox {
                background: #2A3240;
                color: white;
                font-size: 14px;
                padding: 7px;
                border-radius: 5px;
                border: 1px solid white;
            }
            QComboBox:focus {
                border: 1px solid #8B8B8B;
            }
        """)
        position_layout.addWidget(position_label)
        position_layout.addWidget(self.position_combo)

        # === Buttons ===
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.addStretch()

        self.ok_button = QPushButton("OK")
        self.ok_button.setFixedWidth(100)
        self.ok_button.setStyleSheet(StyleManager.OK_BUTTON_STYLE)
        self.ok_button.clicked.connect(self.accept)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(100)
        self.cancel_button.setStyleSheet(StyleManager.CLOSE_BUTTON_STYLE)
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        # === Assemble Layout ===
        main_layout.addLayout(label_name_layout)
        main_layout.addLayout(font_size_layout)
        main_layout.addLayout(position_layout)
        main_layout.addStretch()  # Push buttons to bottom
        main_layout.addLayout(button_layout)

        # Set initial values if provided
        if initial_values:
            self.set_values(initial_values)

    def _on_label_text_changed(self):
        """Convert input to uppercase automatically."""
        cursor_pos = self.label_name_edit.cursorPosition()
        text = self.label_name_edit.text().upper()
        self.label_name_edit.setText(text)
        self.label_name_edit.setCursorPosition(cursor_pos)

    def get_values(self):
        return {
            "label": self.label_name_edit.text(),
            "font_size": self.font_size_spin.value(),
            "position": self.position_combo.currentText()
        }

    def set_values(self, values):
        if values:
            self.label_name_edit.setText(values.get("label", ""))
            self.font_size_spin.setValue(values.get("font_size", 12))
            position = values.get("position", "Center")
            index = self.position_combo.findText(position)
            if index >= 0:
                self.position_combo.setCurrentIndex(index)