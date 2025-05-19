from PySide6.QtWidgets import QApplication
from app import MainWindow
from dark_theme import apply_dark_theme
from controller.logging_config import setup_logging

if __name__ == "__main__":
    setup_logging()
    app = QApplication([])
    apply_dark_theme(app)
    window = MainWindow()
    # event handler for close event
    window.closeEvent = lambda event: app.quit()
    window.show()
    app.exec()
