import logging
from PySide6.QtGui import QShortcut, QKeySequence

logger = logging.getLogger(__name__)

def setup_shortcuts(window):
    """
    window: instance dari QMainWindow, misalnya MainController
    """

    def run_if_worker_running(action_name, func):
        """Wrapper: hanya jalankan func kalau worker aktif"""
        def wrapper(*args, **kwargs):
            worker = getattr(window, "worker", None)
            if worker and worker.isRunning():
                return func(*args, **kwargs)
            else:
                logger.info(f"Ignored shortcut '{action_name}': worker not running")
                return None
        return wrapper

    shortcuts = []

    # Shortcut → pause_all
    sc_pause_all = QShortcut(QKeySequence("Space"), window)
    sc_pause_all.activated.connect(run_if_worker_running("Space", window.camera_controller.toggle_pause_resume))
    shortcuts.append(sc_pause_all)

    # Shortcut → open any mode
    sc_original_mode = QShortcut(QKeySequence("O"), window)
    sc_original_mode.activated.connect(run_if_worker_running("O", lambda: window.set_view_mode(None)))
    shortcuts.append(sc_original_mode)

    sc_discus_mode = QShortcut(QKeySequence("D"), window)
    sc_discus_mode.activated.connect(run_if_worker_running("D", lambda: window.set_view_mode("discussion_mode")))
    shortcuts.append(sc_discus_mode)

    # P → remove panorama (hanya jika discussion_mode)
    sc_remove_panorama = QShortcut(QKeySequence("P"), window)
    sc_remove_panorama.activated.connect(run_if_worker_running(
        "P",
        lambda: window.set_panorama_show() if window.worker.view_mode == "discussion_mode" else None
    ))
    shortcuts.append(sc_remove_panorama)

    # 1..9 → view presentation
    for i in range(1, 10):
        sc_view = QShortcut(QKeySequence(str(i)), window)
        sc_view.activated.connect(run_if_worker_running(f"{i}", lambda num=i: handle_number_shortcut(window, num)))
        shortcuts.append(sc_view)

    # Ctrl+1..9 → view settings
    for i in range(1, 10):
        key_seq = QKeySequence(f"Ctrl+{i}")
        sc_view_settings = QShortcut(key_seq, window)
        sc_view_settings.activated.connect(run_if_worker_running(f"Ctrl+{i}", lambda num=i: handle_number_settings_shortcut(window, num)))
        shortcuts.append(sc_view_settings)

    # Mode Shortcuts
    sc_global_mode = QShortcut(QKeySequence("G"), window)
    sc_global_mode.activated.connect(run_if_worker_running("G", lambda: window.set_view_mode("global_mode")))
    shortcuts.append(sc_global_mode)

    sc_record = QShortcut(QKeySequence("R"), window)
    sc_record.activated.connect(run_if_worker_running("R", window.record_video))
    shortcuts.append(sc_record)

    sc_patrol_mode = QShortcut(QKeySequence("Alt+P"), window)
    sc_patrol_mode.activated.connect(run_if_worker_running("Alt+P", lambda: window.set_view_mode("patrol_mode")))
    shortcuts.append(sc_patrol_mode)

    # Camera orientation
    sc_frontside = QShortcut(QKeySequence("Ctrl+F"), window)
    sc_frontside.activated.connect(run_if_worker_running("Ctrl+F", lambda: window.set_active_orientation_button("front")))
    shortcuts.append(sc_frontside)

    sc_upside = QShortcut(QKeySequence("Ctrl+U"), window)
    sc_upside.activated.connect(run_if_worker_running("Ctrl+U", lambda: window.set_active_orientation_button("upside")))
    shortcuts.append(sc_upside)

    sc_downside = QShortcut(QKeySequence("Ctrl+D"), window)
    sc_downside.activated.connect(run_if_worker_running("Ctrl+D", lambda: window.set_active_orientation_button("downside")))
    shortcuts.append(sc_downside)

    sc_panorama = QShortcut(QKeySequence("Ctrl+P"), window)
    sc_panorama.activated.connect(run_if_worker_running("Ctrl+P", window.show_panorama_config))
    shortcuts.append(sc_panorama)

    # Info & Config
    sc_camera_info = QShortcut(QKeySequence("Ctrl+I"), window)
    sc_camera_info.activated.connect(run_if_worker_running("Ctrl+I", window.show_camera_information))
    shortcuts.append(sc_camera_info)

    sc_config = QShortcut(QKeySequence("Ctrl+C"), window)
    sc_config.activated.connect(run_if_worker_running("Ctrl+C", window.toggle_device_list))
    shortcuts.append(sc_config)

    sc_view_label = QShortcut(QKeySequence("Ctrl+V"), window)
    sc_view_label.activated.connect(run_if_worker_running("Ctrl+V", window.toggle_identify_camera))
    shortcuts.append(sc_view_label)

    sc_record_list = QShortcut(QKeySequence("Ctrl+R"), window)
    sc_record_list.activated.connect(run_if_worker_running("Ctrl+R", window.show_video_list))
    shortcuts.append(sc_record_list)

    # Layout swap
    sc_swap_panorama_up = QShortcut(QKeySequence("Ctrl+Up"), window)
    sc_swap_panorama_up.activated.connect(run_if_worker_running("Ctrl+Up", lambda: swap_layout_up(window) if window.worker.view_mode == "discussion_mode" else None))
    shortcuts.append(sc_swap_panorama_up)

    sc_swap_panorama_down = QShortcut(QKeySequence("Ctrl+Down"), window)
    sc_swap_panorama_down.activated.connect(run_if_worker_running("Ctrl+Down", lambda: swap_layout_down(window) if window.worker.view_mode == "discussion_mode" else None))
    shortcuts.append(sc_swap_panorama_down)

    return shortcuts


def handle_number_shortcut(window, num):
    limit = 9
    num = num - 1

    # Cek kondisi
    if 0 <= num <= limit:
        if hasattr(window, "worker") and hasattr(window.worker, "change_default_view_presentation"):
            window.worker.change_default_view_presentation(num)
        if hasattr(window, "set_view_mode"):
            window.set_view_mode("presentation_mode")
    else:
        logger.info(f"Ignored key {num}: out of index (limit_anypoint_show={limit})")

def handle_number_settings_shortcut(window, num):
    limit = 9
    num = num - 1  # karena kamu ingin indeks mulai dari 0

    # Cek kondisi
    if 0 <= num <= limit:
        if hasattr(window, "worker"):
            window.show_camera_setting_action(num)
    else:
        logger.info(f"Ignored key {num}: di luar batas (limit={limit})")

def swap_layout_up(window):
    if not hasattr(window, 'worker') or not window.worker.isRunning():
        logger.info("Worker is not running. Start the worker before changing the mode.")
        return

    window.ui.swapable_button.setText("Swap Panorama to Anypoint")
    window.worker.change_anypoint_on_top(False)
    window.check_anypoint_on_top()

def swap_layout_down(window):
    if not hasattr(window, 'worker') or not window.worker.isRunning():
        logger.info("Worker is not running. Start the worker before changing the mode.")
        return

    window.ui.swapable_button.setText("Swap Anypoint to Panorama")
    window.worker.change_anypoint_on_top(True)
    window.check_anypoint_on_top()

