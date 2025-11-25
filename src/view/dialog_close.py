# close_dialog.py

from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QKeyEvent

from src.models.styles import StyleManager


class ExitConfirmationDialog(QDialog):
    """Modal dialog untuk konfirmasi penutupan aplikasi dengan 3 opsi."""

    def __init__(self, parent=None, has_media=True):
        super().__init__(parent)
        self.setWindowTitle("Application Exit Confirmation")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.CustomizeWindowHint |
            Qt.WindowType.Dialog
        )
        self.setModal(True)
        self.setFixedSize(400, 200)

        # Jadikan latar belakang dialog transparan agar styling kontainer terlihat
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.result_action = None  # 'auto', 'export', 'cancel'

        self._setup_ui(has_media)

    def _setup_ui(self, has_media):
        # Kontainer utama dengan border dan radius
        container = QWidget()
        container.setStyleSheet("""
            QWidget {
                background-color: #222831;  /* Sesuaikan warna latar */
                border-radius: 12px;
                border: 2px solid #444;
            }
        """)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        label = QLabel("Are you sure you want to close the application?")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        label.setStyleSheet("color: white; font-size: 14px; border: none")  # Sesuaikan teks agar terlihat
        layout.addWidget(label)

        self.btn_auto = QPushButton("Exit")
        self.btn_export = QPushButton("Export Before Exit")
        self.btn_no = QPushButton("Cancel")

        # Styling tombol
        self.btn_auto.setStyleSheet("""
                                    QPushButton {
                                    background-color: #00473E; 
                                    color: white; 
                                    font-size: 16px;
                                    padding: 6px 10px; 
                                    border-radius: 5px;
                                    border: none; 
                                    }
                                    QPushButton:hover{
                                    background-color: #008E76;
                                    }""" + StyleManager.TOOLTIP_STYLE)
        self.btn_export.setStyleSheet("""
                                    QPushButton {
                                    background-color: #00473E; 
                                    color: white; 
                                    font-size: 16px;
                                    padding: 6px 10px; 
                                    border-radius: 5px;
                                    border: none; 
                                    }
                                    QPushButton:hover{
                                    background-color: #008E76;
                                    }""" + StyleManager.TOOLTIP_STYLE)
        self.btn_no.setStyleSheet("""
                                    QPushButton {
                                    background-color: #8A0000; 
                                    color: white; 
                                    font-size: 16px;
                                    padding: 6px 10px; 
                                    border-radius: 5px;
                                    border: none; 
                                    }
                                    QPushButton:hover{
                                    background-color: #FF4C4C;
                                    }""" + StyleManager.TOOLTIP_STYLE)

        # Tooltips
        self.btn_auto.setToolTip("""
            <b>Auto Save and Exit</b>
            <ul style="margin: 5px; padding-left: 15px;">
            <li>Automatically save cache to default location</li>
            <li>All current settings will be preserved</li>
            <li>Quick exit without additional prompts</li>
            <li>Data will be available on next startup</li>
            </ul>
        """)

        self.btn_export.setToolTip("""
            <b>Export Cache and Exit</b>
            <ul style="margin: 5px; padding-left: 15px;">
            <li>Choose custom location to save your cache data</li>
            <li>Select file format and naming convention</li>
            <li>Backup your work to specific folder</li>
            <li>Ideal for sharing or archiving</li>
            </ul>
        """)

        self.btn_no.setToolTip("Return to application")

        # Cursor
        cursor = QCursor(Qt.CursorShape.PointingHandCursor)
        for btn in (self.btn_auto, self.btn_export, self.btn_no):
            btn.setCursor(cursor)

        if not has_media:
            self.btn_export.hide()

        # Layout tombol
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.addWidget(self.btn_auto)
        btn_layout.addWidget(self.btn_export)
        btn_layout.addWidget(self.btn_no)
        layout.addLayout(btn_layout)

        # Atur layout utama dialog
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(container)
        self.setLayout(main_layout)

        # Koneksi
        self.btn_auto.clicked.connect(self._on_auto)
        self.btn_export.clicked.connect(self._on_export)
        self.btn_no.clicked.connect(self._on_cancel)

    def keyPressEvent(self, event: QKeyEvent):
        """Mencegah penutupan dialog dengan tombol Esc."""
        if event.key() == Qt.Key.Key_Escape:
            return
        super().keyPressEvent(event)

    def _on_auto(self):
        self.result_action = "auto"
        self.accept()

    def _on_export(self):
        self.result_action = "export"
        self.accept()

    def _on_cancel(self):
        self.result_action = "cancel"
        self.reject()

    @classmethod
    def get_action(cls, parent=None, has_media=True):
        dialog = cls(parent=parent, has_media=has_media)
        dialog.exec()
        return dialog.result_action