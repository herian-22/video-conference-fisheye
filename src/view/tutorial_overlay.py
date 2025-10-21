# tutorial_overlay.py

from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QGraphicsOpacityEffect
from PySide6.QtCore import Qt

class TutorialOverlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(parent.size())
        self.setStyleSheet("background: rgba(0, 0, 0, 0.7);")

        layout = QVBoxLayout(self)
        self.tutorial_label = QLabel("Welcome to the Fisheye Video Conference System! Let's go through the tutorial.")
        self.tutorial_label.setStyleSheet("color: white; font-size: 20px;")
        layout.addWidget(self.tutorial_label)

        self.next_button = QPushButton("Next")
        self.next_button.setStyleSheet("font-size: 18px; padding: 10px 20px; background-color: #4CAF50; color: white;")
        layout.addWidget(self.next_button)

        self.next_button.clicked.connect(self.next_step)

        self.steps = [
            {"text": "Click on 'START CAMERA' to begin video streaming.", "highlight_widget": parent.btn_start_camera},
            {"text": "Click on 'PAUSE CAMERA' to pause the video.", "highlight_widget": parent.btn_pause_camera},
            {"text": "Use the 'Record' button to start recording.", "highlight_widget": parent.btn_start_record},
            {"text": "Click on 'Discussion Mode' for a multi-participant view.", "highlight_widget": parent.btn_discussion_mode}
        ]

        self.current_step = 0
        self.show_step(self.current_step)

    def show_step(self, step_idx):
        if hasattr(self, 'highlight_effect') and self.highlight_effect:
            self.highlight_effect.setEnabled(False)
        
        step = self.steps[step_idx]
        widget_to_highlight = step["highlight_widget"]
        
        if widget_to_highlight:
            self.highlight(widget_to_highlight)
        
        self.tutorial_label.setText(step["text"])

    def highlight(self, widget):
        effect = QGraphicsOpacityEffect(widget)
        effect.setOpacity(0.3)
        widget.setGraphicsEffect(effect)
        self.highlight_effect = effect

    def next_step(self):
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            self.show_step(self.current_step)
        else:
            self.close()
