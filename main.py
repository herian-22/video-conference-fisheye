import os

from PySide6.QtWidgets import QApplication
from view.main_window_2 import Ui_MainWindow2
from controller.logging_config import setup_logging
from models.config_cache_model import ConfigCacheModel
from styles import apply_theme


if __name__ == "__main__":
    scale_factor = ConfigCacheModel().get_scale_environment()

    # Set environment variables for scaling and DPI settings
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"  # Disable Qt's automatic high DPI scaling
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "0"  # Disable automatic screen scaling
    os.environ["QT_SCALE_FACTOR"] = str(scale_factor)  # Set the scale factor
    os.environ["QT_LOGGING_RULES"] = "*.info=false;*.warning=false"  # Configure logging levels

    # Set up logging
    setup_logging()

    # Initialize the application
    app = QApplication([])

    # Apply theme to the application
    apply_theme(app)

    # Create the main window
    window = Ui_MainWindow2()

    # Event handler for close event
    window.closeEvent = lambda event: app.quit()

    # Show the window
    window.show()

    # Start the application event loop
    app.exec()
