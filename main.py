import os
from PySide6.QtWidgets import QApplication
from app import MainWindow
#from dark_theme import apply_dark_theme
from styles import apply_theme
from controller.logging_config import setup_logging

if __name__ == "__main__":

    scale_factor = os.environ.get("QT_SCALE_FACTOR", "1")

    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "0"
    os.environ["QT_SCALE_FACTOR"] = scale_factor
    os.environ["QT_LOGGING_RULES"] = "*.info=false;*.warning=false"

    setup_logging()
    app = QApplication([])
    apply_theme(app)
    window = MainWindow()
    # event handler for close event
    window.closeEvent = lambda event: app.quit()
    window.show()
    app.exec()
