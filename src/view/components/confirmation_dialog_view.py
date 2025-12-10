# src/view/utils/confirmation_dialog.py

from PySide6.QtWidgets import QMessageBox, QWidget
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

        result = box.exec()
        return result == QMessageBox.Yes
