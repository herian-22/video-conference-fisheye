import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QPushButton, QProgressBar, QWidget
from PySide6.QtCore import QTimer

class LoaderApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Loader Example")
        self.setGeometry(100, 100, 400, 200)

        # Layout dan widget utama
        self.central_widget = QWidget()
        self.layout = QVBoxLayout(self.central_widget)

        self.progress_bar = QProgressBar(self)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        self.start_button = QPushButton("Start Loading", self)
        self.start_button.clicked.connect(self.start_loading)

        self.layout.addWidget(self.progress_bar)
        self.layout.addWidget(self.start_button)

        self.setCentralWidget(self.central_widget)

        # Timer untuk simulasi proses loading
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_progress)

        self.progress_value = 0

    def start_loading(self):
        self.progress_value = 0
        self.progress_bar.setValue(0)
        self.timer.start(50)  # Update setiap 50ms

    def update_progress(self):
        self.progress_value += 1
        self.progress_bar.setValue(self.progress_value)
        if self.progress_value >= 100:
            self.timer.stop()
            self.start_button.setText("Done!")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    loader = LoaderApp()
    loader.show()
    sys.exit(app.exec())
