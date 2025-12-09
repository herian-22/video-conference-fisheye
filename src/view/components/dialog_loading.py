from PySide6.QtGui import QFont
from PySide6.QtWidgets import QDialog, QProgressBar
from PySide6.QtCore import Qt
from src.view.components.style_view import StyleManager
from PySide6.QtWidgets import QVBoxLayout, QLabel, QHBoxLayout


class LoadingDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Loading, please wait...")
        self.setWindowFlags( Qt.FramelessWindowHint | Qt.WindowCloseButtonHint | Qt.CustomizeWindowHint )
        self.setFixedSize(350, 130)
        self.setModal(True)
        self.setStyleSheet(StyleManager.LOADER_STYLE)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Label dengan id untuk styling
        self.label = QLabel("Loading, please wait...")
        self.label.setObjectName("titleLabel")
        self.label.setStyleSheet('''
            QLabel#titleLabel {
            background-color: transparent;
            }
        ''')
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignCenter)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        # Layout horizontal untuk GIF dan label samping
        top_layout = QHBoxLayout()
        top_layout.addWidget(self.label, 1)

        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.progress_bar)

        self.setGeometry(
            self.screen().availableGeometry().center().x() - self.width() // 2,
            self.screen().availableGeometry().center().y() - self.height() // 2,
            self.width(),
            self.height()
        )

    def update_progress(self, val):
        self.progress_bar.setValue(val)