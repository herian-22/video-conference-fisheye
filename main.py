from PySide6.QtWidgets import QApplication
from app import MainWindow
from dark_theme import apply_dark_theme

if __name__ == "__main__":
    app = QApplication([])
    apply_dark_theme(app)
    window = MainWindow()
    window.show()
    app.exec()
