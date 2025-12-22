# src/view/utils/confirmation_dialog.py

from PySide6.QtWidgets import QMessageBox, QWidget, QInputDialog, QPushButton
from src.view.components.style_view import StyleManager


class ConfirmationDialog:
    """Helper static class untuk menampilkan dialog konfirmasi dan pesan."""

    @staticmethod
    def success(parent: QWidget, message: str, title: str = "Success") -> None:
        """Tampilkan pesan sukses dengan tombol OK."""
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Information)    # tidak ada ikon 'Success', pakai Information
        box.setWindowTitle(title)
        box.setText(message)
        box.setStandardButtons(QMessageBox.Ok)
        box.setStyleSheet(StyleManager.QMESSAGEBOX_STYLESHEET)
        box.exec()

    @staticmethod
    def error(parent: QWidget, message: str, title: str = "Error") -> None:
        """Tampilkan pesan error dengan tombol OK."""
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Critical)
        box.setWindowTitle(title)
        box.setText(message)
        box.setStandardButtons(QMessageBox.Ok)
        box.setStyleSheet(StyleManager.QMESSAGEBOX_STYLESHEET)
        box.exec()

    @staticmethod
    def warning(parent: QWidget, message: str, title: str = "Warning") -> None:
        """Tampilkan pesan warning dengan tombol OK."""
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(title)
        box.setText(message)
        box.setStandardButtons(QMessageBox.Ok)
        box.setStyleSheet(StyleManager.QMESSAGEBOX_STYLESHEET)
        box.exec()

    @staticmethod
    def ask_yes_no(parent: QWidget, message: str, title: str = "Confirmation") -> bool:
        """
        Tampilkan dialog konfirmasi Yes/No.
        Return:
            True  -> user pilih Yes
            False -> user pilih No atau close dialog
        """
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Question)
        box.setWindowTitle(title)
        box.setText(message)
        box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        box.setDefaultButton(QMessageBox.No)
        box.setStyleSheet(StyleManager.QMESSAGEBOX_STYLESHEET)

        if box.exec() == QMessageBox.Yes:
            return True
        else:
            return False

    @staticmethod
    def ask_input(parent: QWidget, prompt: str, title: str = "Input") -> str:
        """
        Tampilkan dialog input teks kepada pengguna.
        Return:
            String yang diinput oleh pengguna, atau string kosong jika dibatalkan.
        """
        text, ok = QInputDialog.getText(parent, title, prompt)

        if ok:
            return text
        else:
            return ""  # Jika pengguna membatalkan

    @staticmethod
    def ask_exit_action(parent: QWidget, has_media: bool = True) -> str:
        return ConfirmationDialog.ask_exit_action_ui(parent=parent, has_media=has_media)

    @staticmethod
    def ask_exit_action_ui(parent: QWidget, has_media: bool = True) -> str:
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
        msg_box.setStyleSheet(StyleManager.QMESSAGEBOX_STYLESHEET)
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