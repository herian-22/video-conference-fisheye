import json
import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QGridLayout, QComboBox, QLineEdit, QWidget, QFileDialog, QSpacerItem,
    QSizePolicy, QMessageBox, QToolButton
)
from PySide6.QtGui import QFont, QCloseEvent
from PySide6.QtCore import Qt, QSize, QTimer
from src.models.config import get_icon
from src.view.dialog_parameter_configuration import ParameterConfigurationDialog
import logging

logger = logging.getLogger(__name__)
import firebase_admin
from firebase_admin import credentials, initialize_app, firestore
from src.models.config import resource_path
from src.models.cache_model import get_cache_dir

class MediaSourceDialog2(QDialog):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self._checking_token = None
        self.selected_device_index = None
        self.selected_camera_name = None
        self.selected_camera_parameter = None
        self.out_path = resource_path("models/util/camera_parameters.json")
        self.data = None
        self.controller = controller
        self.setWindowTitle("Select Media Source")
        self.setWindowIcon(get_icon("moil"))
        self.setFixedSize(600, 300)  

        # Variables to store data
        self.selected_source = None
        self.camera_device_index = None
        self.media_path = None
        self.parameter = None

        # Main layout
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(30, 25, 30, 25)
        self.main_layout.setSpacing(15)

        # Title
        self._add_title()

        # Add vertical spacer for better title separation
        self.main_layout.addSpacerItem(QSpacerItem(20, 10, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # Dropdown "Select Media"
        source_label = QLabel("Media Source:")
        source_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.source_selector = QComboBox()
        self.source_selector.addItems(["Open Camera", "Load Media", "Camera URL"])
        self.source_selector.currentIndexChanged.connect(self.update_form)
        self.source_selector.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.source_selector.setFixedWidth(315)

        source_hbox = QHBoxLayout()
        source_hbox.addWidget(source_label)
        source_hbox.addWidget(self.source_selector)
        self.main_layout.addLayout(source_hbox)

        # Add vertical spacer
        self.main_layout.addSpacerItem(QSpacerItem(10, 15, QSizePolicy.Minimum, QSizePolicy.Fixed))

        # Container for dynamic form
        self.form_container = QWidget()
        self.form_layout = QGridLayout()
        self.form_layout.setContentsMargins(0, 0, 0, 0)
        self.form_layout.setHorizontalSpacing(15)
        self.form_layout.setVerticalSpacing(15)
        self.form_container.setLayout(self.form_layout)
        self.main_layout.addWidget(self.form_container)

        # Widget storage for toggle visibility
        self.camera_widgets = []
        self.media_widgets = []
        self.camera_url_widgets = []

        # Create forms for each mode
        self._create_camera_form()
        self._create_media_form()
        self._create_camera_url_form()

        #  Token Section
        # Label & input
        self.token_label = QLabel("Token:")
        self.token_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("Enter your token here...")
        self.token_input.setStyleSheet("""
            QLineEdit {
                background-color: #2A3240;
                color: white;
                font-size: 12px;
                padding: 6px;
                border-radius: 5px;
                border: 1px solid #444;
            }
        """)
        self.token_input.setFixedWidth(200)

        self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
        _E_PASSWORD = QLineEdit.EchoMode.Password
        _E_NORMAL = QLineEdit.EchoMode.Normal
        _TRAIL = QLineEdit.ActionPosition.TrailingPosition

        # Kasih ruang di kanan agar teks tidak nabrak ikon
        self.token_input.setTextMargins(0, 0, 5, 0)

        # Tambahkan action di sisi kanan (ikon "show" saat masih tersensor)
        self._eye_btn = QToolButton(self.token_input)
        self._eye_btn.setCursor(Qt.PointingHandCursor)
        self._eye_btn.setStyleSheet("QToolButton { border: none; padding: 0px; }")
        self._eye_btn.setIcon(get_icon("invisible"))  # ikon saat token disembunyikan
        self._eye_btn.setToolTip("Show token")
        self._eye_btn.setAutoRaise(True)  # cegah gaya toolbar ber-background
        self._eye_btn.setFocusPolicy(Qt.NoFocus)  # hilangkan ring fokus

        # Semua state transparan (normal/hover/pressed/checked/disabled)
        self._eye_btn.setStyleSheet("""
            QToolButton {
                background: transparent;
                border: none;
                padding: 0px;
            }
            QToolButton:hover   { background: transparent; }
            QToolButton:pressed { background: transparent; }
            QToolButton:checked { background: transparent; }
            QToolButton:!enabled{ background: transparent; }
        """)

        def _place_eye_btn():
            h = self.token_input.height()
            # Atur ukuran ikon (pilih salah satu):
            # a) Fixed size:
            s = 16  # px — ubah ke 18/20 kalau mau lebih besar
            # b) Atau responsif mengikuti tinggi input:
            # s = max(16, int(h * 0.60))

            self._eye_btn.setIconSize(QSize(s, s))
            self._eye_btn.resize(s, s)

            pad = 6  # jarak dari tepi kanan
            self._eye_btn.move(self.token_input.rect().right() - pad - s,
                               (h - s) // 2)
            # beri margin kanan agar teks tidak menabrak ikon
            self.token_input.setTextMargins(0, 0, s + pad + 2, 0)

        # tempatkan setelah layout siap
        QTimer.singleShot(0, _place_eye_btn)

        # reposisi saat ukuran berubah (kalau width/height dinamis)
        _old_resize = self.token_input.resizeEvent

        def _resize(evt):
            if _old_resize:
                _old_resize(evt)
            _place_eye_btn()

        self.token_input.resizeEvent = _resize

        def _toggle_token_visibility():
            if self.token_input.echoMode() == _E_PASSWORD:
                self.token_input.setEchoMode(_E_NORMAL)
                self._eye_btn.setIcon(get_icon("visible"))
                self._eye_btn.setToolTip("Hide token")
            else:
                self.token_input.setEchoMode(_E_PASSWORD)
                self._eye_btn.setIcon(get_icon("invisible"))
                self._eye_btn.setToolTip("Show token")

        self._eye_btn.clicked.connect(_toggle_token_visibility)

        # Tombol Check tetap seperti semula
        self.check_token_button = QPushButton("Check")
        self.check_token_button.setFixedWidth(100)
        self.check_token_button.clicked.connect(lambda: self.on_check_token_clicked())

        # Layout
        token_hbox = QHBoxLayout()
        token_hbox.addWidget(self.token_label)
        token_hbox.addStretch()
        token_hbox.addWidget(self.token_input)
        token_hbox.addWidget(self.check_token_button)

        token_hbox.setSpacing(15)
        self.main_layout.addLayout(token_hbox)


        # Parameter section
        self.param_label = QLabel("Camera Parameter:")
        self.param_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.param_combo = QComboBox()
        self.param_combo.setFixedWidth(200)
        self.param_combo.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
        self.config_button = QPushButton("Configure")
        self.config_button.setFixedWidth(100)
        self.config_button.clicked.connect(self.on_config_clicked)

        param_hbox = QHBoxLayout()
        param_hbox.addWidget(self.param_label)
        param_hbox.addStretch()
        param_hbox.addWidget(self.param_combo)
        param_hbox.addWidget(self.config_button)
        param_hbox.setSpacing(15)

        self.main_layout.addLayout(param_hbox)

        # Initialize view

        # Add stretch before buttons
        self.main_layout.addStretch()

        # Add buttons
        self._add_buttons()

        self.check_token_first_time()
        self.update_form()
        # self.update_camera_dropdown()

    def errorMessage(self, reason):
        # tampilkan error dulu
        err_box = QMessageBox(self)
        err_box.setIcon(QMessageBox.Critical)
        err_box.setWindowTitle("Error")
        err_box.setText(reason)

        # Terapkan style
        err_box.setStyleSheet("""
                            QMessageBox {
                                background-color: #222831;
                                color: white;
                                font-family: Arial;
                                min-width: 900px;
                                min-height: 900px;
                            }

                            QMessageBox QPushButton {
                                min-width: 80px;
                                padding: 5px 10px;
                                border-radius: 4px;
                                border: 1px solid #444;
                            }

                            QMessageBox QPushButton[text="Yes"],
                            QMessageBox QPushButton[text="&Yes"] {
                                background-color: #00473E; 
                                color: white; 
                                font-size: 14px;
                                padding: 4px 8px; 
                                border-radius: 5px;
                                border: none;  
                            }
                            QMessageBox QPushButton[text="Yes"]:hover,
                            QMessageBox QPushButton[text="&Yes"]:hover {
                                background-color: #008E76;
                            }

                            QMessageBox QPushButton[text="No"],
                            QMessageBox QPushButton[text="&No"] {
                                background-color: #8A0000; 
                                color: white; 
                                font-size: 14px;
                                padding: 4px 8px; 
                                border-radius: 5px;
                                border: none;  
                            }
                            QMessageBox QPushButton[text="No"]:hover,
                            QMessageBox QPushButton[text="&No"]:hover {
                                background-color: #FF4C4C;
                            }

                            QMessageBox QPushButton[text="OK"],
                            QMessageBox QPushButton[text="&OK"] {
                                background-color: #00473E;
                                color: white;
                            }
                            QMessageBox QPushButton[text="OK"]:hover,
                            QMessageBox QPushButton[text="&OK"]:hover {
                                background-color: #008E76;
                            }
                            QMessageBox QPushButton[text="OK"]:pressed,
                            QMessageBox QPushButton[text="&OK"]:pressed {
                                background-color: #00735C;
                            }
                        """)

        err_box.exec()
        # lanjut ke blok else (buka dialog manual)

    def successMessage(self, message: str, title: str = "Success"):
        # tampilkan success
        ok_box = QMessageBox(self)
        ok_box.setIcon(QMessageBox.Information)  # tidak ada ikon 'Success', pakai Information
        ok_box.setWindowTitle(title)
        ok_box.setText(message)
        ok_box.setStandardButtons(QMessageBox.Ok)

        # Terapkan style (disamakan dengan errorMessage)
        ok_box.setStyleSheet("""
            QMessageBox {
                background-color: #222831;
                color: white;
                font-family: Arial;
                min-width: 900px;
                min-height: 900px;
            }

            QMessageBox QPushButton {
                min-width: 80px;
                padding: 6px 12px;
                border-radius: 4px;
                border: 1px solid #444;
            }

            QMessageBox QPushButton[text="OK"],
            QMessageBox QPushButton[text="&OK"] {
                background-color: #00473E;
                color: white;
            }
            QMessageBox QPushButton[text="OK"]:hover,
            QMessageBox QPushButton[text="&OK"]:hover {
                background-color: #008E76;
            }
            QMessageBox QPushButton[text="OK"]:pressed,
            QMessageBox QPushButton[text="&OK"]:pressed {
                background-color: #00735C;
            }
        """)

        ok_box.exec()  # di PySide6 bisa pakai ok_box.exec()

    def ensure_db(self):
        """Inisialisasi Firebase Admin hanya sekali, kembalikan db client."""
        try:
            app = firebase_admin.get_app()
        except ValueError:
            _PRIVATE_TOKEN = {
                "type": "service_account",
                "project_id": "moil-parameters",
                "private_key_id": "d046c9d2c814fadc39518a01a6136bbfdfb8b69f",
                "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQDlS7lXrqoiGeYr\n4HIy9vUpoe14dndVk3+4WIxx+5bHE60+bgQcA7SyVb3XX6KklGPn5lxLz2tOX4FF\n+1K5+qUeQv11SlwY4g0SiPgbm+hH0Z3OTP12Ww1WFRTeQdiGFEn8nq9/xwna+YF1\nykNUS/Fw1k25cFRprC6LQqAE8f8LvYADcTmcbN78nrB7s/DaOrWF1XwjDyEbrg0d\np7Mr4PSbSZQsxAhSNqe3nVeszNJU997DFolqJZDACjxpU8TCdjzwu+Ie/DKBLgpM\noYfdGEqepk8v4rrB/p4DdHKMzl6CXy5d2Viq9+Y5b6ZffHrFkr0H/Fs4npHneRb4\nsm8oVwW9AgMBAAECggEAGA0UlJYpWdjaHBWXnPFq/1IxGL7iXwtQ7Qr6tlUDuH9/\nn0oGa9LWsBMOzenF41n+TbuLyFbqJEcfxfGp+ICKM82mjNg/J0wEv4I29hxpJale\n0l4ggvrjf/lHnlWNSukTZqhVc8NyrPGZavvLiqrJmUKdVftqm0f4fNqA8uvYSwiD\ncoffILbxGPZTr6ecXJKaaX1VomvVpf+q/e6rwUGnmxf705k1dE3BuOOmDg2Y+qKQ\nI+K5S9iLUDUc9447pQjrX1Wt208TVQNdxlQVI9hnKm6jXK0s3Egrv/6uQIYU5PBX\n79e9EbhIAAbeihlI68PgOW17Wx0uJH+Y4sqV0uI5WQKBgQDymqZe4Jkm2gdflWtA\nZdPFzztsxVr/dPNom86ph+bWdeqtRli+NLUi9dZT4DW4aNPvDO9r2/P1BWLhCJhE\n3lVr3prOXQ0ec1qKPOjetGRE0Jp2yXVC4MxmCwhIOtCM+7R9akflxeW0jS+NHO3j\nGzwOA4OLAjnC8p2kvWVg8q1HRQKBgQDx9PQXoL3ISEzBUdxIIy6Z+3zGbjFn2Kzh\n8z+GkPW4HdhFfzvfBUhQ+l55RqF4tZKAlCXl+xc6E0nnqADOTNiLuDz7VAo4qtfR\nl5IGZwOfqReq4W5tBDESgnmxaWAW9cYmvsq8t1hr2XvW0wKFamxIk40gcYL5EZkP\nZlL2kCfQGQKBgQCLX1EI3JrfeQ4XWW2+F0GsODt5Z3+5lmRnymrVdh+lQSTK2skM\nrJcLOJQip4H1KTPn91RscHYcYzXE9f0UQ25rg/0HZOmufrKbDBb0KkoYRocWivH0\ns9R5IwllBXTeKZQtIKuhUyl9qkaRGPeJKxI7MsWVTHgGiP8Lr0rYgVIOyQKBgBIf\npA0FCFIxQDaW2CY7JGl6Uf1XEbJSo5iFLPP6db1l1uZVwnlRHvqZ1mvFI6E0EJY7\nAp+4cCP0f+uvROgvD2Vf1omI4P8fpOzZKqH6I2ZZNyGgozHdR4O4bD8iwoTVwhLy\n5aK/JQtnDgSoZ57wus2w57hPaF0ZuVpS8tHvOFw5AoGACDpc7rd1zpFIAhzryAhW\n1UaI+9bjgi1i+/W+KmrsX3HC0zEDhv54px7suheU+fbQYM0N+8eFeq7L2f59XZbw\nAjz1SSw8niO81NxGxbOI6tz6T1RvxNV/jiwdjruVHlAgdasaZC8PYNBAWn0NB/Cs\nRpDQmaCeAdBDEIi1LrA8z3w=\n-----END PRIVATE KEY-----\n",
                "client_email": "firebase-adminsdk-qhgxg@moil-parameters.iam.gserviceaccount.com",
                "client_id": "117948852740737504260",
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-qhgxg%40moil-parameters.iam.gserviceaccount.com",
                "universe_domain": "googleapis.com"
            }
            cred = credentials.Certificate(_PRIVATE_TOKEN)
            app = initialize_app(cred)
        return firestore.client(app)

    def on_check_token_clicked(self):
        # cegah re-entrancy kalau tombol ditekan berkali-kali sangat cepat
        if getattr(self, "_checking_token", False):
            return
        self._checking_token = True

        try:
            token = (self.token_input.text() or "").strip()
            if not token:
                self.errorMessage("Token is Empty.")
                return

            db = self.ensure_db()

            if token == "uU5FXwDa81zOP9EJQ9OvFX3khiMknk":
                docs = db.collection(token).stream()
                all_data = {}
                for doc in docs:
                    all_data[doc.id] = doc.to_dict()  # gunakan ID dokumen sebagai key
                camera_param = all_data
                expiration = None
            else:
                snap = db.collection("authentication").document(token).get()
                if not snap.exists:
                    self.controller.model.errorfunction()
                    self.param_combo.clear()
                    self.populate_camera_devices(refresh=True)
                    self.update_camera_dropdown()
                    self.errorMessage("Token Not Found")
                    return

                camera_param = snap.get("cameraParameter")
                if not isinstance(camera_param, dict):
                    self.controller.model.errorfunction()
                    self.param_combo.clear()
                    self.populate_camera_devices(refresh=True)
                    self.update_camera_dropdown()
                    self.errorMessage("Failed to get camera parameter")
                    return
                expiration = snap.get("expiration")
                valid, massage = self.controller.model.is_token_valid_by_local_date(expiration)
                if not valid:
                    self.controller.model.errorfunction()
                    self.param_combo.clear()
                    self.populate_camera_devices(refresh=True)
                    self.update_camera_dropdown()
                    return self.errorMessage(massage)

            # tulis ke file JSON
            os.makedirs(os.path.dirname(self.out_path), exist_ok=True)
            with open(self.out_path, "w", encoding="utf-8") as f:
                json.dump(camera_param, f, ensure_ascii=False, indent=4)

            self.controller.model.update_json_data(token=token, expired_token=expiration)
            # lakukan aksi lanjutan
            self.controller.model.load_parameters_from_json()
            self.param_combo.clear()
            self.populate_camera_devices()
            self.update_camera_dropdown()
            self.successMessage("Token valid, Camera Parameters saved.")

        except Exception as e:
            # tampilkan alasan error agar mudah debug
            self.errorMessage(f"Failed to check Token: {e}")
        finally:
            self._checking_token = False

    def check_token_first_time(self):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = os.path.join(get_cache_dir(), "cache")
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

                token = config_data["token"]
                expired_token = config_data["expired_token"]

            if token == "uU5FXwDa81zOP9EJQ9OvFX3khiMknk":
                self.token_input.setText(token)
                self.is_json_empty()
                return
            if token is not None and expired_token is not None:
                valid, massage = self.controller.model.is_token_valid_by_local_date(expired_token)
                if valid:
                    self.token_input.setText(token)
                    self.controller.model.load_parameters_from_json()
                    self.controller.model.load_camera_parameters_cache_from_json()
                    self.param_combo.clear()
                    self.update_camera_dropdown()
                    # self.successMessage(massage)
                else:
                    empty_data = {}
                    os.makedirs(os.path.dirname(self.out_path), exist_ok=True)
                    with open(self.out_path, "w", encoding="utf-8") as f:
                        json.dump(empty_data, f, ensure_ascii=False, indent=4)
                    self.controller.model.load_parameters_from_json()
                    self.controller.model.load_camera_parameters_cache_from_json()
                    self.param_combo.clear()
                    self.update_camera_dropdown()
                    self.controller.model.update_json_data(token=token, expired_token=0)
                    # self.errorMessage(massage)

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def is_json_empty(self):
        """Check if the JSON file contains only an empty object '{}'."""
        # Check if file exists
        if not os.path.exists(self.out_path):
            return False, "File does not exist."

        # Try to load the content from the JSON file
        try:
            with open(self.out_path, "r", encoding="utf-8") as f:
                data = json.load(f)

                if isinstance(data, dict) and not data:
                    self.on_check_token_clicked()
                    return True, "JSON contains only an empty object '{}'."
                else:
                    return False, "JSON contains data or is not an empty object."
        except Exception as e:
            return False, f"Error reading or parsing the JSON file: {e}"

    def _add_title(self):
        title_label = QLabel("Media Source Selection")
        title_label.setFont(QFont("Poppins", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(title_label)

    def _add_buttons(self):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        button_layout.setAlignment(Qt.AlignRight)

        self.ok_button = QPushButton("OK")
        self.ok_button.setFixedWidth(100)
        # self.ok_button.setStyleSheet(StyleManager.OK_BUTTON_STYLE)
        self.ok_button.clicked.connect(self.on_ok_clicked)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setFixedWidth(100)
        self.cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #8A0000; 
                color: white; 
                font-size: 14px;
                padding: 4px 8px; 
                border-radius: 5px;
                border: none;
            }QPushButton:hover {
                background-color: #FF4C4C;
            } """)
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)

        self.main_layout.addLayout(button_layout)

    def update_form(self):
        self.selected_source = self.source_selector.currentText()
        if self.selected_source == "Open Camera":
            self._show_camera_form()
        elif self.selected_source == "Load Media":
            self._show_media_form()
        elif self.selected_source == "Camera URL":
            self._show_camera_url_form()

    def _show_camera_form(self):
        for widget in self.camera_widgets:
            widget.setVisible(True)
        for widget in self.media_widgets:
            widget.setVisible(False)
        for widget in self.camera_url_widgets:
            widget.setVisible(False)
        self.update_camera_dropdown()

    def _show_media_form(self):
        for widget in self.media_widgets:
            widget.setVisible(True)
        for widget in self.camera_widgets:
            widget.setVisible(False)
        for widget in self.camera_url_widgets:
            widget.setVisible(False)
        self.update_camera_dropdown()

    def _show_camera_url_form(self):
        for widget in self.camera_url_widgets:
            widget.setVisible(True)
        for widget in self.media_widgets:
            widget.setVisible(False)
        for widget in self.camera_widgets:
            widget.setVisible(False)
        self.update_camera_dropdown()
            
    def _create_camera_form(self):
        # Device ID
        self.device_id_label = QLabel("Device:")
        self.device_id_label.setAlignment(Qt.AlignLeft| Qt.AlignVCenter)
        self.device_id_label.setFixedWidth(120)

        self.device_id_combo = QComboBox()
        self.device_id_combo.setFixedWidth(270)
        self.device_id_combo.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        self.refresh_button = QPushButton()
        self.refresh_button.setIcon(get_icon("refresh"))
        self.refresh_button.setIconSize(QSize(16, 16)) 
        self.refresh_button.setToolTip("Refresh device list")
        self.refresh_button.setMinimumSize(25, 25)
        self.refresh_button.clicked.connect(lambda: self.populate_camera_devices(refresh=True))

        device_id_layout = QHBoxLayout()
        device_id_layout.addWidget(self.device_id_label)
        device_id_layout.addStretch()
        device_id_layout.addWidget(self.device_id_combo)
        device_id_layout.addWidget(self.refresh_button)
        device_id_layout.setSpacing(15)

        self.form_layout.addLayout(device_id_layout, 0, 0)
        self.camera_widgets.extend([self.device_id_label, self.device_id_combo, self.refresh_button])
        self.populate_camera_devices(refresh=True, first_time=True)

    def populate_camera_devices(self, refresh=False, first_time=False):
        if refresh:
            check_file = self.controller.model.check_and_create_file_camera_parameters_json()
            if not check_file:
                self.device_id_combo.clear()
                self.device_id_combo.addItem("Please check token first and refresh camera", -1)
                return
            else:
                self.controller.model.detect_cameras(force_refresh=True)
        cameras = self.controller.get_available_cameras()
        self.device_id_combo.clear()
        if cameras:
            for index, name in cameras:
                self.device_id_combo.addItem(f"{name} (Index: {index})", index)
            if not first_time:
                self.successMessage("Successfully populated camera fisheye list.")
        else:
            self.device_id_combo.addItem("No cameras detected", -1)

    def update_camera_dropdown(self):
        """Update the dropdown with camera names."""
        camera_names = self.controller.model.get_camera_names()
        if not camera_names:
            return
        if camera_names:
            self.param_combo.clear()  # Clear existing items
            self.param_combo.addItems(camera_names)
        else:
            self.param_combo.addItem("No Parameters Found")

        if self.selected_source == "Load Media":
            media_cache = self.controller.model.cache_media_path
            media_param_cache = self.controller.model.current_media_parameters
            self.param_combo.setCurrentText(media_param_cache)
            if not os.path.exists(media_cache):
                logger.warning(f"File media tidak ditemukan: {media_cache}, mengubah nilai menjadi ''.")
                self.media_path_input.setText("")  # Mengubah nilai menjadi string kosong jika file tidak ditemukan
                self.controller.model.update_media_parameters_cache_from_json(params=media_param_cache,
                                                                              media="")
            else:
                self.media_path_input.setText(media_cache)
        elif self.selected_source == "Open Camera":
            cache_params = self.controller.model.current_camera_parameters[1]
            self.param_combo.setCurrentText(cache_params)
        elif self.selected_source == "Camera URL":
            cache_params = self.controller.model.current_cameraurl_parameters
            self.param_combo.setCurrentText(cache_params)

    def _create_media_form(self):
        # Media Path
        self.media_path_label = QLabel("File Path:")
        self.media_path_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        self.media_path_input = QLineEdit()
        self.media_path_input.setPlaceholderText("Select or enter file path...")
        self.media_path_input.setStyleSheet("""
            QLineEdit {
                background-color: #2A3240;
                color: white;
                font-size: 12px;
                padding: 5px;
                border-radius: 5px;
                border: 1px solid #444;
            }
        """)
        self.media_path_input.setFixedWidth(200)
        self.media_path_input.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        self.open_file_button = QPushButton("Browse...")
        self.open_file_button.setFixedWidth(100)
        self.open_file_button.clicked.connect(self.on_open_file_clicked)

        media_path_layout = QHBoxLayout()
        media_path_layout.addWidget(self.media_path_label)
        media_path_layout.addStretch()
        media_path_layout.addWidget(self.media_path_input)
        media_path_layout.addWidget(self.open_file_button) 


        self.form_layout.addLayout(media_path_layout, 0, 0)
        self.media_widgets.extend([self.media_path_label, self.media_path_input, self.open_file_button])

    def _create_camera_url_form(self):
        # Media Path
        self.media_path_label = QLabel("Url Camera:")
        self.media_path_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.media_path_label.setFixedWidth(120)

        self.cameraurl_path_input = QLineEdit()
        self.cameraurl_path_input.setPlaceholderText("Select or enter file path...")
        self.cameraurl_path_input.setStyleSheet("""
            QLineEdit {
                background-color: #2A3240;
                color: white;
                font-size: 12px;
                padding: 5px;
                border-radius: 5px;
                border: 1px solid #444;
            }
        """)
        self.cameraurl_path_input.setFixedWidth(315)
        self.cameraurl_path_input.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        # self.open_file_button.setFixedWidth(100)
        # self.open_file_button.clicked.connect(self.on_open_file_clicked)

        media_path_layout = QHBoxLayout()
        media_path_layout.addWidget(self.media_path_label)
        media_path_layout.addStretch()
        media_path_layout.addWidget(self.cameraurl_path_input)
        # media_path_layout.addWidget(self.open_file_button)
        media_path_layout.setSpacing(15)

        self.form_layout.addLayout(media_path_layout, 0, 0)
        self.camera_url_widgets.extend([self.media_path_label, self.cameraurl_path_input])

    def on_open_file_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Media File", 
            "", 
            "Images & Videos (*.png *.jpg *.jpeg *.bmp *.gif *.mp4 *.avi *.mov *.mkv *.webm);"
        )
        if file_path:
            self.media_path_input.setText(file_path)

    def on_config_clicked(self):
        get_selected_param = self.param_combo.currentText()
        parameters = self.controller.model.camera_parameters
        data = self.controller.model.data
        dialog = ParameterConfigurationDialog(self, parameters, get_selected_param, data)
        if dialog.exec() == QDialog.Accepted:
            self.param_combo.setCurrentText(dialog.get_data_parameters())
            logger.info("Parameter configuration saved")
        else:
            logger.info("Parameter configuration cancelled")

    def check_token_ok_button(self):
        """Update JSON data untuk index tertentu lalu regenerasi maps."""
        cache_dir = os.path.join(get_cache_dir(), "cache")
        cache_file = os.path.join(cache_dir, "views_config.json")

        # Cek apakah file cache ada
        if not os.path.exists(cache_file):
            logger.error("Error: File views_config.json tidak ditemukan.")
            return

        try:
            # Baca JSON dari file
            with open(cache_file, "r") as file:
                config_data = json.load(file)

                token = config_data["token"]

            if token is None:
                return False, "Please check token first"
            else:
                if token != self.token_input.text():
                    return False, "Please check token first"

                return True, "Token in cache"

        except json.JSONDecodeError:
            logger.error("Error: File views_config.json tidak valid.")

    def on_ok_clicked(self):
        cek_token, massage = self.check_token_ok_button()
        if not cek_token:
            return self.errorMessage(massage)

        if self.token_input.text() == "":
            return self.errorMessage("Token cannot be empty")

        if self.param_combo.currentText() == "":
            return self.errorMessage("Camera Parameter cannot be empty")

        if self.selected_source == "Open Camera":
            self.camera_device_index = self.device_id_combo.currentData()
            self.selected_camera_parameter = self.param_combo.currentText()
            if self.camera_device_index is not None and self.camera_device_index != -1:
                self.selected_device_index = self.camera_device_index
                self.selected_camera_name = self.device_id_combo.currentText()
                self.controller.model.update_camera_parameters_cache_from_json(self.selected_device_index,
                                                                               self.selected_camera_parameter)
            else:
                self.errorMessage("No valid camera selected.")
                logger.error("No valid camera selected.")
                return
        elif self.selected_source == "Load Media":
            self.media_path = self.media_path_input.text().strip()
            self.selected_camera_parameter = self.param_combo.currentText()
            self.controller.model.update_media_parameters_cache_from_json(self.selected_camera_parameter, self.media_path)
            if not self.media_path:
                self.errorMessage("Media path cannot be empty.")
                logger.error("Media path cannot be empty.")
                return

        elif self.selected_source == "Camera URL":
            self.cameraurl_path = self.cameraurl_path_input.text().strip()
            self.selected_camera_parameter = self.param_combo.currentText()
            self.controller.model.update_cameraurl_parameters_cache_from_json(self.selected_camera_parameter, self.cameraurl_path)
            if not self.cameraurl_path:
                self.errorMessage("Url path cannot be empty.")
                logger.error("Url path cannot be empty.")
                return

        self.accept()

    def get_selected_values(self):
        if self.selected_source == "Open Camera":
            return {
                "parameter": self.param_combo.currentText(),
                "source": "camera",
                "media_path": self.camera_device_index
            }
        elif self.selected_source == "Load Media":
            return {
                "parameter": self.param_combo.currentText(),
                "source": "media",
                "media_path": self.media_path,
            }
        elif self.selected_source == "Camera URL":
            return {
                "parameter": self.param_combo.currentText(),
                "source": "camUrl",
                "media_path": self.cameraurl_path,
            }

    def get_selected_name(self):
        """Mengambil nilai perangkat yang dipilih."""
        return {"device_name": self.selected_camera_name}

    def closeEvent(self, event: QCloseEvent):
        self.reject()
        event.accept()

