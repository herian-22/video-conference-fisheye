import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from src.view.main_window_2 import UiMainWindow
from src.controller.main_controller import MainController
from src.controller.logging_config import setup_logging
from src.models.config_cache_model import ConfigCacheModel
from src.models.cache_model import CacheModel, get_cache_dir
from styles import apply_theme


class MainWindow:
    """
      Represents the main window of the application.

      Initializes the application by creating an instance of the Model class,
      an instance of the Ui_MainWindow class, and an instance of the Controller
      class with the Ui_MainWindow and Model instances. The window is then shown.
      """
    def __init__(self):
        """
        Initializes the application by creating an instance of the Model class,
        an instance of the Ui_MainWindow class, and an instance of the Controller
        class with the Ui_MainWindow and Model instances. The window is then shown.
        """
        ui_main_window = UiMainWindow()
        self.win = MainController(ui_main_window)
        self.win.show()

if __name__ == "__main__":
    cache_model = CacheModel()
    cache_dir = os.path.join(get_cache_dir(), "cache/views_config.json")
    cache_model.check_cache_validity(cache_path=cache_dir)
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
    window = MainWindow()

    # Event handler for close event
    window.closeEvent = lambda event: app.quit()

    # Start the application event loop
    app.exec()
