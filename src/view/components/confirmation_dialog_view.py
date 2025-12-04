# src/view/utils/confirmation_dialog.py

from PySide6.QtWidgets import QMessageBox, QWidget


# Stylesheet umum supaya semua dialog konsisten
_QMESSAGEBOX_STYLESHEET = """
                                QMessageBox {
                                    background-color: #222831;
                                    color: white;
                                }
                                
                                /* Tombol umum */
                                QMessageBox QPushButton {
                                    min-width: 80px;
                                    padding: 6px 12px;
                                    border-radius: 4px;
                                    border: 1px solid #444;
                                }
                                
                                /* Tombol OK / Yes */
                                QMessageBox QPushButton[text="OK"],
                                QMessageBox QPushButton[text="&OK"],
                                QMessageBox QPushButton[text="Yes"],
                                QMessageBox QPushButton[text="&Yes"] {
                                    background-color: #00473E;
                                    color: white;
                                }
                                QMessageBox QPushButton[text="OK"]:hover,
                                QMessageBox QPushButton[text="&OK"]:hover,
                                QMessageBox QPushButton[text="Yes"]:hover,
                                QMessageBox QPushButton[text="&Yes"]:hover {
                                    background-color: #008E76;
                                }
                                QMessageBox QPushButton[text="OK"]:pressed,
                                QMessageBox QPushButton[text="&OK"]:pressed,
                                QMessageBox QPushButton[text="Yes"]:pressed,
                                QMessageBox QPushButton[text="&Yes"]:pressed {
                                    background-color: #00735C;
                                }
                                
                                /* Tombol No / Cancel */
                                QMessageBox QPushButton[text="No"],
                                QMessageBox QPushButton[text="&No"],
                                QMessageBox QPushButton[text="Cancel"],
                                QMessageBox QPushButton[text="&Cancel"] {
                                    background-color: #393E46;
                                    color: white;
                                }
                                QMessageBox QPushButton[text="No"]:hover,
                                QMessageBox QPushButton[text="&No"]:hover,
                                QMessageBox QPushButton[text="Cancel"]:hover,
                                QMessageBox QPushButton[text="&Cancel"]:hover {
                                    background-color: #4C515A;
                                }
                                QMessageBox QPushButton[text="No"]:pressed,
                                QMessageBox QPushButton[text="&No"]:pressed,
                                QMessageBox QPushButton[text="Cancel"]:pressed,
                                QMessageBox QPushButton[text="&Cancel"]:pressed {
                                    background-color: #2E333B;
                                }
                                """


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
        box.setStyleSheet(_QMESSAGEBOX_STYLESHEET)
        box.exec()

    @staticmethod
    def error(parent: QWidget, message: str, title: str = "Error") -> None:
        """Tampilkan pesan error dengan tombol OK."""
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Critical)
        box.setWindowTitle(title)
        box.setText(message)
        box.setStandardButtons(QMessageBox.Ok)
        box.setStyleSheet(_QMESSAGEBOX_STYLESHEET)
        box.exec()

    @staticmethod
    def warning(parent: QWidget, message: str, title: str = "Warning") -> None:
        """Tampilkan pesan warning dengan tombol OK."""
        box = QMessageBox(parent)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle(title)
        box.setText(message)
        box.setStandardButtons(QMessageBox.Ok)
        box.setStyleSheet(_QMESSAGEBOX_STYLESHEET)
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
        box.setStyleSheet(_QMESSAGEBOX_STYLESHEET)

        result = box.exec()
        return result == QMessageBox.Yes
