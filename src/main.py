import atexit
import signal
import sys
import os
import logging
import threading
import warnings
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import qInstallMessageHandler, QtMsgType
from src.view.main_window_2 import UiMainWindow
from src.controller.main_controller import MainController
from src.controller.logging_config import setup_logging
from src.models.config_cache_model import ConfigCacheModel
from src.models.cache_model import CacheModel, get_cache_dir
from src.models.styles import apply_theme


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
            from PySide6.QtGui import QCloseEvent
            event = QCloseEvent()
            main_window.win.closeEvent(event)
    except Exception:
        logging.getLogger(__name__).exception("Error during safe_close()")
    try:
        if app:
            app.quit()
    except Exception:
        pass


# ---------- 🔧 GLOBAL LOGGING BRIDGE ----------
def _install_global_error_logging():
    """Kumpulkan semua error dari Python & Qt ke logger, tanpa mematikan app."""
    logger = logging.getLogger("app")

    # 1) Python: main-thread unhandled exceptions
    def _excepthook(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            # biarkan signal handler yang urus (atau abaikan)
            logger.info("KeyboardInterrupt diterima")
            return
        logger.error("Unhandled exception", exc_info=(exc_type, exc_value, exc_traceback))

    sys.excepthook = _excepthook

    # 2) Python: thread exceptions (Python >=3.8)
    def _thread_excepthook(args: threading.ExceptHookArgs):
        logger.error("Unhandled exception in thread %s", args.thread.name, exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    if hasattr(threading, "excepthook"):
        threading.excepthook = _thread_excepthook

    # 3) Python: unraisable (mis. __del__, callbacks C)
    def _unraisablehook(unraisable):
        logger.error("Unraisable exception: %s", unraisable.err_msg or "", exc_info=(unraisable.exc_type, unraisable.exc_value, unraisable.exc_traceback))

    sys.unraisablehook = _unraisablehook

    # 4) Warnings -> logger
    logging.captureWarnings(True)
    warnings.simplefilter("default")

    # 5) Qt messages -> logger
    def _qt_message_handler(mode, context, message):
        if mode == QtMsgType.QtDebugMsg:
            logger.debug("[Qt] %s", message)
        elif mode == QtMsgType.QtInfoMsg:
            logger.info("[Qt] %s", message)
        elif mode == QtMsgType.QtWarningMsg:
            logger.warning("[Qt] %s", message)
        elif mode in (QtMsgType.QtCriticalMsg, QtMsgType.QtFatalMsg):
            logger.error("[Qt] %s", message)
    qInstallMessageHandler(_qt_message_handler)


# ---------- 🔧 SIGNAL HANDLERS ----------
def handle_signal(signum, frame):
    logging.getLogger("app").info("Signal %s received (ignored to keep the app running))", signum)


# 🗒️: handle_exception TIDAK dipakai lagi karena kita override sys.excepthook
def handle_exception(exc_type, exc_value, exc_traceback):
    pass  # 🔴 CHANGE: unused


if __name__ == "__main__":
    # --- Cache & scaling
    cache_model = CacheModel()
    cache_dir = os.path.join(get_cache_dir(), "cache/views_config.json")
    cache_model.check_cache_validity(cache_path=cache_dir)
    scale_factor = ConfigCacheModel().get_scale_environment()

    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "0"
    os.environ["QT_SCALE_FACTOR"] = str(scale_factor)
    os.environ["QT_LOGGING_RULES"] = "*.info=false;*.warning=false"

    # --- Logging
    setup_logging()
    _install_global_error_logging()  # 🟢 CHANGE: install all global hooks

    # --- App
    app = QApplication([])
    apply_theme(app)
    window = MainWindow()

    # --- Cleanup hooks
    atexit.register(lambda: safe_close(window, app, reason="Normal exit"))
    signal.signal(signal.SIGINT, handle_signal)   # 🟢 CHANGE: does not close automatically
    signal.signal(signal.SIGTERM, handle_signal)  # 🟢 CHANGE: does not close automatically

    # Event loop
    try:
        app.exec()
    except KeyboardInterrupt:
        logging.getLogger("app").info("KeyboardInterrupt during event loop (ignored)")
        # 🟢 CHANGE: does not close automatically
    except Exception:
        logging.getLogger("app").exception("Exception leaks outside app.exec() (loops are kept intact if possible))")
        # 🟢 CHANGE: does not close automatically
