import logging
from PySide6.QtGui import QShortcut, QKeySequence
logger = logging.getLogger(__name__)

def setup_shortcuts(window):
    """
    window: instance dari QMainWindow, misalnya MainController
    """

    shortcuts = []
    # Shortcut → pause_all
    sc_pause_all = QShortcut(QKeySequence("Space"), window)
    sc_pause_all.activated.connect(window.camera_controller.toggle_pause_resume)

    # Shortcut → open any mode
    sc_original_mode = QShortcut(QKeySequence("O"), window)
    sc_original_mode.activated.connect(lambda: window.set_view_mode(None))

    sc_discus_mode = QShortcut(QKeySequence("D"), window)
    sc_discus_mode.activated.connect(lambda: window.set_view_mode("discussion_mode"))

    sc_remove_panorama = QShortcut(QKeySequence("P"), window)
    sc_remove_panorama.activated.connect(
        lambda: window.set_panorama_show() if window.worker.view_mode == "discussion_mode" else None
    )

    for i in range(1, 10):  # 1..9
        sc_view = QShortcut(QKeySequence(str(i)), window)
        sc_view.activated.connect(lambda checked=False, num=i: handle_number_shortcut(window, num))
        shortcuts.append(sc_view)

    for i in range(1, 10):
        key_seq = QKeySequence(f"Ctrl+{i}")
        sc_view_settings = QShortcut(key_seq, window)
        sc_view_settings.activated.connect(lambda checked=False, num=i: handle_number_settings_shortcut(window, num))
        shortcuts.append(sc_view_settings)

    sc_global_mode = QShortcut(QKeySequence("G"), window)
    sc_global_mode.activated.connect(lambda: window.set_view_mode("global_mode"))

    sc_record = QShortcut(QKeySequence("R"), window)
    sc_record.activated.connect(window.record_video)

    sc_patrol_mode = QShortcut(QKeySequence("Alt+P"), window)
    sc_patrol_mode.activated.connect(lambda: window.set_view_mode("patrol_mode"))

    # Shortcut → camera orientation
    sc_frontside = QShortcut(QKeySequence("Ctrl+F"), window)
    sc_frontside.activated.connect(lambda: window.set_active_orientation_button("front"))

    sc_upside = QShortcut(QKeySequence("Ctrl+U"), window)
    sc_upside.activated.connect(lambda: window.set_active_orientation_button("upside"))

    sc_downside = QShortcut(QKeySequence("Ctrl+D"), window)
    sc_downside.activated.connect(lambda: window.set_active_orientation_button("downside"))

    sc_panorama = QShortcut(QKeySequence("Ctrl+P"), window)
    sc_panorama.activated.connect(window.show_panorama_config)

    # Shortcut → show_camera_information
    sc_camera_info = QShortcut(QKeySequence("Ctrl+I"), window)
    sc_camera_info.activated.connect(window.show_camera_information)

    # Shortcut → show_toggle_config
    sc_config = QShortcut(QKeySequence("Ctrl+C"), window)
    sc_config.activated.connect(window.toggle_device_list)

    # Shortcut → view_label
    sc_view_label = QShortcut(QKeySequence("Ctrl+V"), window)
    sc_view_label.activated.connect(window.toggle_identify_camera)

    sc_record_list = QShortcut(QKeySequence("Ctrl+R"), window)
    sc_record_list.activated.connect(window.show_video_list)

    return

def handle_number_shortcut(window, num):
    """
    Dipanggil saat tombol angka 1-9 ditekan.
    """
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
    """
    Dipanggil saat tombol Ctrl+1-9 ditekan.
    """
    limit = 9
    num = num - 1  # karena kamu ingin indeks mulai dari 0

    # Cek kondisi
    if 0 <= num <= limit:
        if hasattr(window, "worker"):
            window.show_camera_setting_action(num)
    else:
        logger.info(f"Ignored key {num}: di luar batas (limit={limit})")

