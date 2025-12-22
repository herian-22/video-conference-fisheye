from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QFrame, QHBoxLayout, QWidget, QLabel, QPushButton, QMessageBox
from src.view.components.confirmation_dialog_view import ConfirmationDialog
from src.view.components.dialog_close import ask_exit_action

class CustomTitleBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setFixedHeight(40)

        self.setFrameStyle(QFrame.NoFrame)
        self.setStyleSheet("""
            CustomTitleBar {
                background-color: white;
                border-bottom: 1px solid #cccccc;
            }
        """)

        # Pastikan properti ini diatur
        self.setAttribute(Qt.WA_StyledBackground, True)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(10, 0, 10, 0)
        main_layout.setSpacing(8)

        # Container untuk tombol kiri
        left_container = QWidget()
        left_layout = QHBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.btn_close = self.create_window_button("#FF5F57")
        self.btn_minimize = self.create_window_button("#FEBC2E")
        self.btn_maximize = self.create_window_button("#2EC748")

        left_layout.addWidget(self.btn_close)
        left_layout.addWidget(self.btn_minimize)
        left_layout.addWidget(self.btn_maximize)
        left_layout.addStretch()

        # Container untuk judul
        title_container = QFrame()
        title_container.setStyleSheet("background: white;")
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)

        self.title_label = QLabel("Moil Meet")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("""
            color: #333333; 
            font-weight: bold;
            font-size: 14px;
        """)
        title_layout.addWidget(self.title_label)

        # Tambahkan ke main layout
        main_layout.addWidget(left_container)
        main_layout.addWidget(title_container, 1)  # Faktor 1 agar mengisi ruang
        main_layout.addStretch()

        # Connect signals
        # self.btn_close.clicked.connect(self.parent.close)
        self.btn_close.clicked.connect(self.handle_close_request)
        self.btn_minimize.clicked.connect(self.parent.showMinimized)
        self.btn_maximize.clicked.connect(self.toggle_maximize)

    def create_window_button(self, color):
        btn = QPushButton()
        btn.setFixedSize(16, 16)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border-radius: 8px;
                color: white;
                font-size: 10px;
                font-weight: bold;
                padding: 0;
                margin: 0;
            }}
            QPushButton:hover {{
                opacity: 0.9;
            }}
        """)
        return btn

    def toggle_maximize(self):
        if self.parent.isMaximized():
            self.parent.showNormal()
        else:
            self.parent.showMaximized()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            # Simpan posisi relatif mouse terhadap window
            self.drag_position = event.globalPosition().toPoint() - self.parent.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.dragging and event.buttons() & Qt.LeftButton:
            # Gunakan global position untuk memindahkan window
            self.parent.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self.dragging = False
            event.accept()

    def handle_close_request(self):
        action = ConfirmationDialog.ask_exit_action(parent=self.parent)
        if action == "exit":
            self.parent.close()
        elif action == "export":
            self.perform_export_and_close()
        # "cancel" → do nothing