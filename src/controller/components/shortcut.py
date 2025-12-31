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
            # worker = getattr(window, "worker", None)
            worker = getattr(window.model, "virtual_camera_model", None)
            if worker and worker.isRunning():
                return func(*args, **kwargs)
            else:
                logger.info(f"Ignored shortcut '{action_name}': worker not running")
                return None
        return wrapper

    shortcuts = []

    # Shortcut → pause_all
    sc_pause_all = QShortcut(QKeySequence("Space"), window)
    sc_pause_all.activated.connect(run_if_worker_running("Space", window.pause_resume_main_frame))
    shortcuts.append(sc_pause_all)

    # Shortcut → open any mode
    sc_original_mode = QShortcut(QKeySequence("O"), window)
    sc_original_mode.activated.connect(run_if_worker_running("O", lambda: window.model.set_mode("original_mode")))
    shortcuts.append(sc_original_mode)

    sc_discus_mode = QShortcut(QKeySequence("D"), window)
    sc_discus_mode.activated.connect(run_if_worker_running("D", lambda: window.model.set_mode("discussion_mode")))
    shortcuts.append(sc_discus_mode)

    # P → remove panorama (hanya jika discussion_mode)
    sc_remove_panorama = QShortcut(QKeySequence("P"), window)

    def toggle_panorama():
        worker = window.model.virtual_camera_model
        if worker.view_mode == "discussion_mode":
            window.model.set_panorama_show()
            window.ui.modes_view_menu_controller.set_panorama_show(worker.set_panorama_show)

    sc_remove_panorama.activated.connect(run_if_worker_running(
        "P",
        toggle_panorama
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
    sc_global_mode.activated.connect(run_if_worker_running("G", lambda: window.model.set_mode("global_mode")))
    shortcuts.append(sc_global_mode)

    sc_record = QShortcut(QKeySequence("R"), window)

    def toggle_record():
        worker = window.model.virtual_camera_model
        current_status = worker.record_status
        new_status = "stop" if current_status == "record" else "record"
        window.model.set_record_status(new_status)
        window.set_record_timer(new_status)
        if hasattr(window.ui, "record_view_menu_controller"):
             window.ui.record_view_menu_controller.set_status_recording(new_status)

    sc_record.activated.connect(run_if_worker_running("R", toggle_record))
    shortcuts.append(sc_record)

    sc_patrol_mode = QShortcut(QKeySequence("Alt+P"), window)
    sc_patrol_mode.activated.connect(run_if_worker_running("Alt+P", lambda: window.model.set_mode("patrol_mode")))
    shortcuts.append(sc_patrol_mode)

    # Camera orientation
    sc_frontside = QShortcut(QKeySequence("Ctrl+F"), window)
    sc_frontside.activated.connect(run_if_worker_running("Ctrl+F", lambda: window.on_change_camera_orientation("FRONT")))
    shortcuts.append(sc_frontside)

    sc_upside = QShortcut(QKeySequence("Ctrl+U"), window)
    sc_upside.activated.connect(run_if_worker_running("Ctrl+U", lambda: window.on_change_camera_orientation("UP")))
    shortcuts.append(sc_upside)

    sc_downside = QShortcut(QKeySequence("Ctrl+D"), window)
    sc_downside.activated.connect(run_if_worker_running("Ctrl+D", lambda: window.on_change_camera_orientation("DOWN")))
    shortcuts.append(sc_downside)

    sc_panorama = QShortcut(QKeySequence("Ctrl+P"), window)
    sc_panorama.activated.connect(run_if_worker_running("Ctrl+P", lambda: window._on_menu_clicked("btn_panorama_config", "right")))
    shortcuts.append(sc_panorama)

    # Info & Config
    sc_camera_info = QShortcut(QKeySequence("Ctrl+I"), window)
    sc_camera_info.activated.connect(run_if_worker_running("Ctrl+I", lambda: window._on_menu_clicked("btn_about", "left")))
    shortcuts.append(sc_camera_info)

    sc_config = QShortcut(QKeySequence("Ctrl+C"), window)
    sc_config.activated.connect(run_if_worker_running("Ctrl+C", lambda: window._on_menu_clicked("btn_camera", "left")))
    shortcuts.append(sc_config)

    sc_view_label = QShortcut(QKeySequence("Ctrl+V"), window)

    def toggle_label():
        worker = window.model.virtual_camera_model
        window.model.set_view_label_show()
        window.ui.modes_view_menu_controller.set_show_view_label(worker.set_identify_show)

    sc_view_label.activated.connect(run_if_worker_running("Ctrl+V", toggle_label))
    shortcuts.append(sc_view_label)

    sc_record_list = QShortcut(QKeySequence("Ctrl+R"), window)
    sc_record_list.activated.connect(run_if_worker_running("Ctrl+R", lambda: window._on_menu_clicked("btn_recorded", "left")))
    shortcuts.append(sc_record_list)

    # Layout swap
    sc_swap_panorama_up = QShortcut(QKeySequence("Ctrl+Up"), window)
    sc_swap_panorama_up.activated.connect(run_if_worker_running("Ctrl+Up", lambda: swap_layout_up(window)))
    shortcuts.append(sc_swap_panorama_up)

    sc_swap_panorama_down = QShortcut(QKeySequence("Ctrl+Down"), window)
    sc_swap_panorama_down.activated.connect(run_if_worker_running("Ctrl+Down", lambda: swap_layout_down(window)))
    shortcuts.append(sc_swap_panorama_down)

    # Menu Shortcuts F1-F11 (Except Documentation)
    menu_shortcuts = [
        ("F1", "btn_camera", "left"),
        ("F2", "btn_modes", "left"),
        ("F3", "btn_camera_orientation", "left"),
        ("F4", "btn_recorded", "left"),
        ("F5", "btn_cache", "left"),
        ("F6", "btn_about", "left"),
        ("F7", "btn_view", "right"),
        ("F8", "btn_anypoint", "right"),
        ("F9", "btn_panorama_config", "right"),
        ("F10", "btn_transformation", "right"),
        ("F11", "btn_original_config", "right"),
    ]

    for key, btn_name, side in menu_shortcuts:
        sc = QShortcut(QKeySequence(key), window)
        sc.activated.connect(run_if_worker_running(key, lambda b=btn_name, s=side: window._on_menu_clicked(b, s)))
        shortcuts.append(sc)

    return shortcuts


def handle_number_shortcut(window, num):
    limit = 9
    num = num - 1

    # Cek kondisi
    if 0 <= num <= limit:
        worker = getattr(window.model, "virtual_camera_model", None)
        if worker:
            window.model.set_default_view_presentation(num)
            window.model.set_mode("presentation_mode")
    else:
        logger.info(f"Ignored key {num}: out of index (limit_anypoint_show={limit})")

def handle_number_settings_shortcut(window, num):
    limit = 9
    num = num - 1  # karena kamu ingin indeks mulai dari 0

    # Cek kondisi
    if 0 <= num <= limit:
        window.open_anypoint_config()
    else:
        logger.info(f"Ignored key {num}: di luar batas (limit={limit})")

def swap_layout_up(window):
    worker = getattr(window.model, "virtual_camera_model", None)
    if not worker or not worker.isRunning():
        logger.info("Worker is not running. Start the worker before changing the mode.")
        return

    if worker.view_mode == "discussion_mode":
        if worker.anypoint_on_top:
            window.model.set_switch_panorama()
            window.ui.modes_view_menu_controller.set_switch_panorama(worker.anypoint_on_top)

def swap_layout_down(window):
    worker = getattr(window.model, "virtual_camera_model", None)
    if not worker or not worker.isRunning():
        logger.info("Worker is not running. Start the worker before changing the mode.")
        return

    if worker.view_mode == "discussion_mode":
        if not worker.anypoint_on_top:
            window.model.set_switch_panorama()
            window.ui.modes_view_menu_controller.set_switch_panorama(worker.anypoint_on_top)