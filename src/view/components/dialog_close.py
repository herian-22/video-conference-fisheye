# dialog_close.py

from PySide6.QtWidgets import QMessageBox, QPushButton, QWidget
from PySide6.QtCore import Qt
from src.view.components.style_view import StyleManager


def ask_exit_action(parent: QWidget, has_media: bool = True) -> str:
    """
    Tampilkan dialog konfirmasi keluar menggunakan QMessageBox dengan tombol kustom.
    Returns:
        "exit", "export", atau "cancel"
    """
    msg_box = QMessageBox(parent)
    msg_box.setMaximumHeight(500)
    msg_box.setWindowTitle("Confirm Exit")
    msg_box.setText("Are you sure you want to close the application?")
    msg_box.setIcon(QMessageBox.Question)
    msg_box.setModal(True)

    # Buat tombol kustom
    btn_exit = QPushButton("Exit")
    btn_export = QPushButton("Export Before Exit")
    btn_cancel = QPushButton("Cancel")

    # Styling tombol
    btn_exit.setStyleSheet(StyleManager.BUTTON_PRIMARY_STYLE + StyleManager.BUTTON_NORMAL_STYLE)
    btn_export.setStyleSheet(StyleManager.BUTTON_PRIMARY_STYLE + StyleManager.BUTTON_NORMAL_STYLE)
    btn_cancel.setStyleSheet(StyleManager.BUTTON_VARIANT_DANGER_STYLE + StyleManager.BUTTON_NORMAL_STYLE)

    # Tooltips
    btn_exit.setToolTip("""
        <b>Auto Save and Exit</b>
        <ul style="margin: 5px; padding-left: 15px;">
        <li>Automatically save cache to default location</li>
        <li>All current settings will be preserved</li>
        <li>Quick exit without additional prompts</li>
        <li>Data will be available on next startup</li>
        </ul>
    """)
    btn_export.setToolTip("""
        <b>Export Cache and Exit</b>
        <ul style="margin: 5px; padding-left: 15px;">
        <li>Choose custom location to save your cache data</li>
        <li>Select file format and naming convention</li>
        <li>Backup your work to specific folder</li>
        <li>Ideal for sharing or archiving</li>
        </ul>
    """)
    btn_cancel.setToolTip("Return to application")

    # Tambahkan tombol
    msg_box.addButton(btn_exit, QMessageBox.AcceptRole)
    msg_box.addButton(btn_export, QMessageBox.AcceptRole)
    msg_box.addButton(btn_cancel, QMessageBox.RejectRole)

    # Sembunyikan tombol export jika tidak ada media
    if not has_media:
        btn_export.hide()

    # Tampilkan
    msg_box.exec()

    clicked = msg_box.clickedButton()
    if clicked == btn_exit:
        return "exit"
    elif clicked == btn_export:
        return "export"
    else:
        return "cancel"


# Jika Anda masih ingin menyimpan kelas ExitConfirmationDialog, biarkan di bawah
# Tapi Anda bisa hapus kelas tersebut jika tidak digunakan lagi