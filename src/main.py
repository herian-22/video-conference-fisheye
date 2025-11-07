from __future__ import annotations

import atexit
import signal
import datetime
import getpass
import platform
import sys
import os
import logging
import threading
import warnings
import socket
from contextlib import closing
import traceback  # 🟢 CHANGE: for building readable tracebacks
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtWidgets import QApplication, QMessageBox  # 🟢 CHANGE: add QMessageBox
from PySide6.QtCore import qInstallMessageHandler, QtMsgType, QTimer  # 🟢 CHANGE: add QTimer
from src.view.main_window_2 import UiMainWindow
from src.controller.main_controller import MainController
from src.controller.logging_config import setup_logging
from src.models.config_cache_model import ConfigCacheModel
from src.models.cache_model import CacheModel, get_cache_dir
from src.models.styles import apply_theme
from src.models.FirebaseModel import ensure_db
from src.view import resources_rc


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

def has_internet(timeout: float = 3.0) -> bool:
    """
    Mengembalikan True jika koneksi internet tersedia.
    Coba konek ke endpoint yang relevan untuk Firestore, lalu fallback ke 8.8.8.8:53.
    """
    targets = [
        ("firestore.googleapis.com", 443),  # langsung ke host Firestore
        ("8.8.8.8", 53),                    # fallback DNS Google
    ]
    for host, port in targets:
        try:
            with closing(socket.create_connection((host, port), timeout=timeout)):
                return True
        except OSError:
            continue
    return False

def log_error_to_firestore(title: str, text: str, details: str | None = None):
    """
    Mencatat log error ke Firestore collection 'video conference app'.
    """
    if not has_internet():
        sys.stderr.write("[FIRESTORE-SKIP] Tidak ada koneksi internet; melewatkan logging ke Firestore.\n")
        return False
    try:
        db = ensure_db()

        # Kumpulkan data untuk log
        log_data = {
            # 'tanggal' sesuai permintaan Anda, menggunakan UTC untuk konsistensi
            'tanggal': datetime.datetime.now(datetime.timezone.utc),
            'user': getpass.getuser(),

            # Info OS dasar
            'os_platform': platform.platform(),  # Nama OS yang lebih lengkap
            'os_system': platform.system(),  # e.g., 'Windows', 'Linux', 'Darwin'
            'os_release': platform.release(),  # e.g., '10', '5.4.0-77-generic'
            'os_version': platform.version(),  # Versi OS spesifik

            # Info Arsitektur & Python
            'machine_arch': platform.machine(),  # e.g., 'x86_64'
            'python_version': sys.version,  # Versi Python yang sedang berjalan

            # Info error
            'title': title,
            'text': text,
        }

        # Tambahkan 'details' ke 'text' jika ada
        if details:
            log_data['details'] = details

        # Tulis ke Firestore. 'add' akan membuat dokumen dengan ID unik.
        db.collection("video conference app").add(log_data)

        # version_type ("protyype" or "release") bisa ditambahkan di log_data jika diperlukan.

    except Exception as e:
        # Jika logging gagal, jangan sampai membuat aplikasi utama crash.
        # Cetak error dari proses logging ini ke stderr.
        sys.stderr.write(f"[FIRESTORE-LOG-FAIL] Gagal mencatat error: {e}\n")
        sys.stderr.write(f"[FIRESTORE-LOG-FAIL] Data: {title} - {text}\n")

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


# ---------- 🧰 ERROR DIALOG HELPER ----------
def _show_error_dialog(title: str, text: str, details: str | None = None):
    """
    Tampilkan QMessageBox.Critical secara thread-safe.
    Jika belum ada QApplication, fallback ke stderr.
    """
    log_error_to_firestore(title, text, details)

    app = QApplication.instance()

    def _do():
        try:
            box = QMessageBox()
            box.setIcon(QMessageBox.Critical)
            box.setWindowTitle(title)
            main_text = text.strip() or "Terjadi kesalahan yang tidak diketahui."
            if len(main_text) > 2000:
                main_text = main_text[-2000:]
            box.setText(main_text)
            if details:
                box.setDetailedText(details)
            box.exec()
        except Exception:
            try:
                sys.stderr.write(f"[ERROR-DIALOG-FAIL] {title}: {text}\n")
            except Exception:
                pass

    if app is None:
        try:
            sys.stderr.write(f"{title}: {text}\n")
            if details:
                sys.stderr.write(details + "\n")
        except Exception:
            pass
    else:
        QTimer.singleShot(0, _do)


# ---------- 🔧 GLOBAL LOGGING BRIDGE ----------
def _install_global_error_logging():
    """Kumpulkan semua error dari Python & Qt ke logger, TANPA mematikan app, dan tampilkan QMessageBox."""
    logger = logging.getLogger("app")

    # 1) Python: main-thread unhandled exceptions
    def _excepthook(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            logger.info("KeyboardInterrupt diterima")
            return
        tb = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        logger.error("Unhandled exception", exc_info=(exc_type, exc_value, exc_traceback))
        _show_error_dialog("Unhandled Exception", str(exc_value), details=tb)  # 🟢 CHANGE

    sys.excepthook = _excepthook

    # 2) Python: thread exceptions (Python >=3.8)
    def _thread_excepthook(args: threading.ExceptHookArgs):
        tb = "".join(traceback.format_exception(args.exc_type, args.exc_value, args.exc_traceback))
        logger.error("Unhandled exception in thread %s", args.thread.name,
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))
        _show_error_dialog(f"Unhandled Exception in Thread '{args.thread.name}'",
                           str(args.exc_value), details=tb)  # 🟢 CHANGE

    if hasattr(threading, "excepthook"):
        threading.excepthook = _thread_excepthook

    # 3) Python: unraisable (mis. __del__, callbacks C)
    def _unraisablehook(unraisable):
        tb = "".join(traceback.format_exception(unraisable.exc_type, unraisable.exc_value, unraisable.exc_traceback))
        logger.error("Unraisable exception: %s", unraisable.err_msg or "",
                     exc_info=(unraisable.exc_type, unraisable.exc_value, unraisable.exc_traceback))
        _show_error_dialog("Unraisable Exception",
                           unraisable.err_msg or str(unraisable.exc_value) or "Unraisable exception",  # 🟢 CHANGE
                           details=tb)

    sys.unraisablehook = _unraisablehook

    # 4) Warnings -> logger (tidak munculkan dialog)
    logging.captureWarnings(True)
    warnings.simplefilter("default")

    # 5) Qt messages -> logger (+ dialog untuk Critical/Fatal)
    def _qt_message_handler(mode, context, message):
        if mode == QtMsgType.QtDebugMsg:
            logger.debug("[Qt] %s", message)
        elif mode == QtMsgType.QtInfoMsg:
            logger.info("[Qt] %s", message)
        elif mode == QtMsgType.QtWarningMsg:
            logger.warning("[Qt] %s", message)
        elif mode in (QtMsgType.QtCriticalMsg, QtMsgType.QtFatalMsg):
            logger.error("[Qt] %s", message)
            _show_error_dialog("Qt Error", message)  # 🟢 CHANGE: tampilkan dialog untuk error Qt

    qInstallMessageHandler(_qt_message_handler)


# ---------- 🔧 SIGNAL HANDLERS ----------
def handle_signal(signum, frame):
    logging.getLogger("app").info("Signal %s received (ignored to keep the app running))", signum)


# 🗒️: handle_exception TIDAK dipakai lagi karena kita override sys.excepthook
def handle_exception(exc_type, exc_value, exc_traceback):
    pass  # 🔴 CHANGE: unused


if __name__ == "__main__":
    # --- Cache & scaling
    setup_logging()
    cache_model = CacheModel()
    cache_dir = os.path.join(get_cache_dir(), "cache/views_config.json")
    cache_model.check_cache_validity(cache_path=cache_dir)
    scale_factor = ConfigCacheModel().get_scale_environment()

    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "0"
    os.environ["QT_SCALE_FACTOR"] = str(scale_factor)
    os.environ["QT_LOGGING_RULES"] = "*.info=false;*.warning=false"

    # --- Logging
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
    except Exception as e:
        # 🟢 CHANGE: tampilkan dialog saat ada exception yang lolos dari event loop
        tb = traceback.format_exc()
        logging.getLogger("app").exception("Exception leaks outside app.exec() (loops are kept intact if possible))")
        _show_error_dialog("Exception Outside app.exec()", str(e), details=tb)
        # 🟢 CHANGE: does not close automatically
