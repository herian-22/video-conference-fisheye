import os
import subprocess
from src.view.components.style_view import StyleManager
from PySide6.QtWidgets import QLineEdit, QPushButton, QLabel, QDialog, QFormLayout
from PySide6.QtCore import Qt
from src.models.components.camera_model import CameraModel
from src.models.cache_model import CacheModel

from PySide6.QtWidgets import QApplication, QWidget, QWidget, QHBoxLayout, QStyle


class RootPasswordView(QDialog):
    def __init__(self, parent=None):
        if not QApplication.instance():
            os.environ["QT_QPA_PLATFORM"] = "xcb"
            self._app = QApplication([])
        else:
            self._app = None
        super().__init__(parent)

        self.setWindowTitle("Administrator Access Required")
        self.resize(450, 100)
        # Set window flags to ensure it stays on top and is modal
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Dialog |
            Qt.WindowType.CustomizeWindowHint |
            Qt.WindowType.WindowTitleHint |
            Qt.WindowType.WindowCloseButtonHint
        )
        pal = self.palette()
        fg = pal.windowText().color().name()
        border = pal.mid().color().name()
        hi = pal.highlight().color().name()

        self.setStyleSheet(f"""
            QDialog {{
                border-radius: 8px;
            }}
            QLabel#Header {{
                font-size: 14px;
                font-weight: 600;
                color: black;
            }}
            QLabel#Subtle {{
                color: {fg}AA;
                font-size: 12px;
            }}
            QLabel#Error {{
                color: #D14343;
                font-size: 12px;
                padding-top: 4px;
            }}
            QLabel#Caps {{
                color: #B26E00;
                font-size: 12px;
                padding-top: 2px;
            }}
            QLineEdit {{
                border: 1px solid black;
                border-radius: 6px;
                padding: 8px 10px;
                selection-background-color: {hi};
                color: black; 
            }}
            QLineEdit:focus {{
                border: 2px solid {hi};
            }}
            QPushButton {{
                border-radius: 6px;
                padding: 8px 14px;
            }}
            QPushButton:default {{
                font-weight: 600;
            }}
            QDialogButtonBox {{
                padding-top: 8px;
            }}
            QWidget#HeaderBox {{
                border-radius: 8px;
                padding: 10px;
            }}
        """)
        # Make it application modal to force focus
        self.setModal(True)

        # Layout for the input form
        self.layout = QFormLayout()

        # Label to provide instructions to the user
        header_box = QWidget(objectName="HeaderBox")
        header_lay = QHBoxLayout(header_box)
        header_lay.setContentsMargins(10, 10, 10, 10)
        header_lay.setSpacing(12)

        icon_lbl = QLabel()
        info_icon = self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxInformation)
        icon_lbl.setPixmap(info_icon.pixmap(28, 28))

        header_text = QLabel(
            "This action needs administrator privileges.\n"
            "Enter your Linux password to continue."
        )
        header_text.setObjectName("Header")
        header_text.setWordWrap(True)

        header_lay.addWidget(icon_lbl, 0, Qt.AlignmentFlag.AlignTop)
        header_lay.addWidget(header_text, 1)
        self.layout.addRow(header_box)

        self.result_label = QLabel("")
        self.result_label.setStyleSheet("color: red;")# Label to display the status
        self.layout.addRow(self.result_label)
        
        # Input for the password (QLineEdit with echoMode Password)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.layout.addRow(self.password_input)

        # Button to submit the password
        self.submit_button = QPushButton("Submit")
        self.submit_button.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE)
        self.submit_button.clicked.connect(self.submit_password)
        self.layout.addRow(self.submit_button)

        self.password_input.textEdited.connect(lambda _: self.result_label.setText(""))
        # Set the layout and display the dialog
        self.setLayout(self.layout)
        self.password_validated = False

        # Ensure dialog appears in front of all windows
        self.setWindowModality(Qt.ApplicationModal)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, False)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFocus()
        self.raise_()
        self.activateWindow()
        self.password_input.setFocus()

    def showEvent(self, event):
        super().showEvent(event)
        print("[DEBUG] RootPasswordDialog shown")

        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self.raise_)

        self.activateWindow()
        self.setFocus()
        self.password_input.setFocus()

    def exec(self):
        """Override exec to ensure proper positioning"""
        self.activateWindow()
        self.raise_()
        return super().exec()

    def open(self):
        """Override open to ensure proper positioning"""
        self.activateWindow()
        self.raise_()
        super().open()

    def submit_password(self):
        """Validate the entered password to run the sudo command"""
        password = self.password_input.text()
        if self.validate_password(password):
            self.result_label.setText("Password accepted! Running command with sudo...")
            self.accept()  # Close the dialog
            CacheModel.update_cache(password_linux=password)
            self.setup_v4l2loopback(password)
        else:
            self.result_label.setText("Incorrect password. Please try again.")
            self.password_input.clear()
            self.password_input.setFocus()

    def validate_password(self, password):
        """Validate the password using sudo"""
        try:
            # Use subprocess to run the sudo command with the password
            result = subprocess.run(
                ['sudo', '-S', 'echo', 'Password accepted'],
                input=f'{password}\n',
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # If the command runs successfully without error, the password is valid
            if result.returncode == 0:
                self.password_validated = True
                return True
            else:
                return False
        except Exception as e:
            print(f"Password validation error: {e}")
            return False

    def setup_v4l2loopback(self, password):
        """Set up v4l2loopback with root access"""
        try:
            result = subprocess.run(
                ["sudo", "modprobe", "-r", "v4l2loopback"],
                check=True,
                input=f"{password}\n",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            print("[INFO] Unload v4l2loopback:")
            print("stdout:", result.stdout.strip())
            print("stderr:", result.stderr.strip())
        except subprocess.CalledProcessError as e:
            print("[WARN] Failed to unload v4l2loopback (maybe not loaded).")
            print("stderr:", e.stderr.strip())

        # Reload the module with parameters
        result = subprocess.run(
            [
                "sudo", "modprobe", "v4l2loopback",
                "devices=1", "video_nr=0",
                'card_label="Moil Virtual Camera"', "exclusive_caps=1"
            ],
            check=True,
            input=f"{password}\n",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print("[INFO] Load v4l2loopback:")
        print("stdout:", result.stdout.strip())
        print("stderr:", result.stderr.strip())