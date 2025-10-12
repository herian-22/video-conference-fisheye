import atexit
import signal
import sys
import os
import traceback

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

def safe_close(main_window, app, reason="Unknown"):
    """
    Safely close the MainController and application even if crash/interruption happens.
    """
    try:
        if hasattr(main_window, "win") and hasattr(main_window.win, "closeEvent"):
            # Panggil closeEvent dengan event dummy
            from PySide6.QtGui import QCloseEvent
            event = QCloseEvent()
            main_window.win.closeEvent(event)
    except Exception:
        traceback.print_exc()

    try:
        if app:
            app.quit()
    except Exception:
        pass


# ---------- 🔧 SIGNAL HANDLERS ----------
def handle_signal(signum, frame):
    safe_close(window, app, reason=f"Signal {signum}")
    sys.exit(0)


def handle_exception(exc_type, exc_value, exc_traceback):
    traceback.print_exception(exc_type, exc_value, exc_traceback)
    safe_close(window, app, reason="Unhandled Exception")
    sys.exit(1)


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

    # Daftarkan cleanup otomatis (atexit, signal, dan sys.excepthook)
    atexit.register(lambda: safe_close(window, app, reason="Normal exit"))
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)
    sys.excepthook = handle_exception  # Tangkap error yang tidak tertangani

    try:
        app.exec()
    except KeyboardInterrupt:
        safe_close(window, app, reason="KeyboardInterrupt")
    except Exception:
        traceback.print_exc()
        safe_close(window, app, reason="Crash/Error")
    finally:
        print("[INFO] Application exited cleanly.")