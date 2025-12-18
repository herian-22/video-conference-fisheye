from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QComboBox,
    QSpacerItem, QSizePolicy, QScrollArea
)
from PySide6.QtCore import QSize, Qt, Signal, QTimer
from src.controller.icons.icon_controller import get_icon
from src.view.components.style_view import StyleManager


class RecordedVideosPanel(QWidget):
    pin_toggled = Signal(str, bool)
    delete_video = Signal(str, str)
    play_video = Signal(str)
    record_toggled = Signal(bool)
    pause_toggled = Signal(bool)
    start_record_timer = Signal() 
    stop_record_timer = Signal()   

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("recordPanel")
        self.setFixedWidth(500)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 20, 16, 20)
        main_layout.setSpacing(8)

        # Toast notification label
        self.toast_label = QLabel("recording video start")
        self.toast_label.setStyleSheet("""
            background-color: #222831;  
            color: white;
            border-radius: 11px; 
            padding: 11px;
            font-size: 16px;  
            font-weight: bold;
            border: 1px solid #4a90e2;
        """)
        self.toast_label.setAlignment(Qt.AlignCenter)
        self.toast_label.setFixedHeight(50)
        self.toast_label.hide()

        main_layout.addWidget(self.toast_label)

        # Timer untuk auto-hide toast
        self.toast_timer = QTimer()
        self.toast_timer.setSingleShot(True)
        self.toast_timer.timeout.connect(self.hide_toast)

        # === Title: Recorded Videos ===
        title = QLabel("Recorded Videos")
        title.setStyleSheet(StyleManager.LABEL_MENU_STYLE)
        main_layout.addWidget(title)
        main_layout.addSpacing(4)

        # === Record Button (Toggle) ===
        self.btn_record = QPushButton("   Start Record")
        self.btn_record.setIcon(get_icon("record"))
        self.btn_record.setIconSize(QSize(24, 24))
        self.btn_record.setCheckable(True) 
        self.btn_record.setChecked(False)   
        
        # Set style untuk state "Start Record" (tidak recording)
        self.btn_record.setStyleSheet(
            StyleManager.CAMERA_OPTION_BUTTON_STYLE +
            StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
        )
        
        # Connect signal untuk toggle
        self.btn_record.toggled.connect(self.on_record_toggled)
        main_layout.addWidget(self.btn_record)
        main_layout.addSpacing(8)

        # Pause Button
        self.btn_pause = QPushButton("   Pause Record")
        self.btn_pause.setIcon(get_icon("pause_dark"))
        self.btn_pause.setIconSize(QSize(24,24))
        self.btn_pause.setCheckable(True)
        self.btn_pause.setChecked(False)
        self.btn_pause.setStyleSheet(
            StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
        )
        # connect signal
        self.btn_pause.toggled.connect(self.on_pause_toggled)
        self.btn_pause.hide()
        main_layout.addWidget(self.btn_pause)
        main_layout.addSpacing(8)

        # === Video List Title ===
        title_video_list = QLabel("Recorded Video List")
        title_video_list.setStyleSheet(StyleManager.CAMERA_PANEL_TITLE_STYLE)
        main_layout.addWidget(title_video_list)

        # === Sort + Refresh Controls ===
        control_layout = QHBoxLayout()
        control_layout.setSpacing(10)
        control_layout.setContentsMargins(0, 0, 0, 0)

        self.combo_sort = QComboBox()
        self.combo_sort.setStyleSheet(StyleManager.generate_combo_purple_style())
        self.combo_sort.addItems(["Sort: Newest First", "Sort: Oldest First"])
        control_layout.addWidget(self.combo_sort)

        self.btn_refresh = QPushButton()
        self.btn_refresh.setFixedWidth(100)
        self.btn_refresh.setText("Refresh")
        self.btn_refresh.setIcon(get_icon("refresh"))
        self.btn_refresh.setIconSize(QSize(20, 20))
        self.btn_refresh.setStyleSheet(
            StyleManager.DEVICE_REFRESH_BUTTON_STYLE)
        control_layout.addWidget(self.btn_refresh)

        main_layout.addLayout(control_layout)
        main_layout.addSpacing(12)

        # Create a scrollable area for the video items
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)  # Allow resizing to fit content
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)  # Disable horizontal scroll
        scroll_area_widget = QWidget()
        scroll_area.setWidget(scroll_area_widget)

        # Container for the items inside the scrollable area
        item_layout = QVBoxLayout(scroll_area_widget)
        item_layout.setContentsMargins(12, 12, 12, 12)
        item_layout.setSpacing(8)

        # Add the scrollable area to the main layout
        main_layout.addWidget(scroll_area)

        self.item_layout = item_layout  # Store this layout to use in add_item_list()
        self.setFixedWidth(235)

    def show_toast(self, message, duration=3000):
        """Tampilkan toast dengan pesan tertentu selama durasi (ms)"""
        self.toast_label.setText(message)
        self.toast_label.show()
        
        # Start timer untuk auto-hide
        self.toast_timer.start(duration)
    
    def hide_toast(self):
        """Sembunyikan toast"""
        self.toast_label.hide()
    
    def on_record_toggled(self, checked):
        """Handle record button toggle - update UI dan emit signal"""
        if checked:
            # State: Recording aktif
            self.btn_record.setText("   Stop Record")
            self.btn_record.setIcon(get_icon("stop"))
            self.btn_record.setStyleSheet(
                StyleManager.STOP_RECORD_BUTTON_STYLE
            )
            self.show_toast("Recording started...", 2000)
            
            # TAMPILKAN PAUSE BUTTON SAAT RECORDING DIMULAI
            self.btn_pause.show()
            self.btn_pause.setChecked(False)  # Reset ke state tidak paused
            self.btn_pause.setText("   Pause Record")
            self.btn_pause.setIcon(get_icon("pause"))
            self.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
            )
            
            # Emit signal untuk memulai timer overlay
            self.start_record_timer.emit()
            
        else:
            # State: Recording tidak aktif
            self.btn_record.setText("   Start Record")
            self.btn_record.setIcon(get_icon("record"))
            self.btn_record.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )
            self.show_toast("Recording stopped and saved!", 3000)

            # SEMBUNYIKAN PAUSE BUTTON SAAT RECORDING BERHENTI
            self.btn_pause.hide()
            self.btn_pause.setChecked(False)
            
            # Emit signal untuk menghentikan timer overlay
            self.stop_record_timer.emit()
        
        # Emit signal ke controller
        self.record_toggled.emit(checked)

    def on_pause_toggled(self, checked):
        """Handle pause button toggle"""
        if checked:
            # State: Pause aktif
            self.btn_pause.setText("   Resume Record")
            self.btn_pause.setIcon(get_icon("start"))
            self.btn_pause.setStyleSheet(
                StyleManager.STOP_RECORD_BUTTON_STYLE
            )
            self.show_toast("Recording paused...", 2000)
            
        else:
            # State: Resume
            self.btn_pause.setText("   Pause Record")
            self.btn_pause.setIcon(get_icon("pause_dark"))
            self.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_DEFAULT_STYLE
            )
            self.show_toast("Recording resumed...", 2000)
        
        self.pause_toggled.emit(checked)

    def set_record_state(self, is_recording):
        """Set state recording dari external"""
        # Hanya update state tanpa memicu signal
        self.btn_record.blockSignals(True)  # Block sementara agar tidak emit signal
        self.btn_record.setChecked(is_recording)
        
        # Update UI sesuai state
        if is_recording:
            self.btn_record.setText("   Stop Record")
            self.btn_record.setIcon(get_icon("stop"))
            self.btn_record.setStyleSheet(
                StyleManager.STOP_RECORD_BUTTON_STYLE
            )
            # TAMPILKAN PAUSE BUTTON
            self.btn_pause.show()
            self.btn_pause.setText("   Pause Record")
            self.btn_pause.setIcon(get_icon("pause"))
            self.btn_pause.setChecked(False)
            self.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )
            # Emit signal untuk memulai timer
            self.start_record_timer.emit()
        else:
            self.btn_record.setText("   Start Record")
            self.btn_record.setIcon(get_icon("record"))
            self.btn_record.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )
            # SEMBUNYIKAN PAUSE BUTTON
            self.btn_pause.hide()
            self.btn_pause.setChecked(False)  # Reset pause state
            # Emit signal untuk menghentikan timer
            self.stop_record_timer.emit()
            
        self.btn_record.blockSignals(False)

    def set_pause_state(self, is_paused):
        """Set state pause dari external"""
        self.btn_pause.blockSignals(True)
        self.btn_pause.setChecked(is_paused)
        
        # Update UI sesuai state
        if is_paused:
            self.btn_pause.setText("   Resume Record")
            self.btn_pause.setIcon(get_icon("start"))
            self.btn_pause.setStyleSheet(
                StyleManager.STOP_RECORD_BUTTON_STYLE
            )
        else:
            self.btn_pause.setText("   Pause Record")
            self.btn_pause.setIcon(get_icon("pause"))
            self.btn_pause.setStyleSheet(
                StyleManager.CAMERA_OPTION_BUTTON_STYLE +
                StyleManager.BUTTON_VARIANT_PRIMARY_STYLE
            )
            
        self.btn_pause.blockSignals(False)

    def add_item_list(self, videos):
        if not videos or all(video['size'] == "0 B" for video in videos):
            # Show a message if there are no videos
            no_videos_label = QLabel("No video recorded available.")
            no_videos_label.setAlignment(Qt.AlignCenter)  # Center the text
            no_videos_label.setStyleSheet("""
                        font-size: 16px;
                        font-weight: bold;
                        color: #4a90e2;  
                        background-color: #f0f0f0;  
                        border: 2px dashed #4a90e2;  
                        padding: 20px;
                        margin-top: 30px;
                        border-radius: 10px;  # Rounded corners
                        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);  
                    """)
            self.item_layout.addWidget(no_videos_label)
        else:
            for video in videos:
                if video['size'] != "0 B":
                    # Create a new video item widget
                    item_widget = QWidget()
                    item_widget.setStyleSheet("background-color : #333333;")
                    item_layout = QVBoxLayout(item_widget)
                    item_layout.setContentsMargins(8, 8, 8, 8)
                    item_layout.setSpacing(12)

                    # Thumbnail placeholder
                    thumbnail = QLabel()
                    thumbnail.setFixedSize(266, 150)
                    thumbnail.setStyleSheet("background-color: #555; border: 1px solid #555;")
                    thumbnail.setAlignment(Qt.AlignCenter)
                    if not video["thumb"].isNull():
                        thumbnail.setPixmap(video["thumb"])
                    else:
                        thumbnail.setText("No Preview")
                    item_layout.addWidget(thumbnail, 0, Qt.AlignCenter)

                    # Info: filename, size, date
                    info_layout = QVBoxLayout()
                    info_layout.setSpacing(2)

                    filename_label = QLabel(video["name"])
                    filename_label.setStyleSheet("font-weight: bold; color: white; font-size: 13px;")
                    info_layout.addWidget(filename_label)

                    size_label = QLabel(f"Size: {video['size']}")
                    size_label.setStyleSheet("color: #aaa; font-size: 12px;")
                    info_layout.addWidget(size_label)

                    date_label = QLabel(f"Recorded: {video['time']}")
                    date_label.setStyleSheet("color: #aaa; font-size: 12px;")
                    info_layout.addWidget(date_label)

                    item_layout.addLayout(info_layout)

                    # Spacer to keep buttons on the right
                    item_layout.addSpacerItem(QSpacerItem(0, 0, QSizePolicy.Expanding, QSizePolicy.Minimum))

                    # Action buttons (pin, delete, play)
                    btn_pin = QPushButton()
                    btn_pin.setFixedSize(30, 30)
                    btn_pin.setCheckable(True)
                    btn_pin.setChecked(video["pinned"])
                    if video["pinned"]:
                        btn_pin.setStyleSheet(StyleManager.BUTTON_VARIANT_WARNING_STYLE)
                        btn_pin.setIcon(get_icon("pin"))
                        btn_pin.setIconSize(QSize(16, 16))
                    else:
                        btn_pin.setStyleSheet(StyleManager.BUTTON_VARIANT_DEFAULT_STYLE)
                        btn_pin.setIcon(get_icon("pin_dark"))
                        btn_pin.setIconSize(QSize(16, 16))
                    btn_pin.toggled.connect(
                        lambda checked, n=video["name"]: self.on_pin_toggled(checked, n)
                    )

                    btn_delete = QPushButton()
                    btn_delete.setIcon(get_icon("delete"))
                    btn_delete.setIconSize(QSize(16, 16))
                    btn_delete.setFixedSize(30, 30)
                    btn_delete.setStyleSheet(StyleManager.BUTTON_VARIANT_DANGER_STYLE)
                    btn_delete.clicked.connect(
                        lambda checked=False, p=video["path"], n=video["name"]: self.on_delete_video(p, n)
                    )

                    btn_play = QPushButton(" Play")
                    btn_play.setIcon(get_icon("start"))
                    btn_play.setIconSize(QSize(16, 16))
                    btn_play.setFixedHeight(30)
                    btn_play.setStyleSheet(StyleManager.BUTTON_VARIANT_PRIMARY_STYLE + "padding-left: 8px; padding-right: 8px;")
                    btn_play.clicked.connect(
                        lambda checked=False, p=video["path"]: self.on_play_video(p)
                    )
                    action_layout = QHBoxLayout()
                    action_layout.setSpacing(4)
                    action_layout.addWidget(btn_pin)
                    action_layout.addWidget(btn_delete)
                    action_layout.addWidget(btn_play)

                    item_layout.addLayout(action_layout)

                    # Add item widget to the scrollable layout
                    self.item_layout.addWidget(item_widget)

    def on_pin_toggled(self, checked, video_name):
        """Emit a signal when the pin button is toggled."""
        self.pin_toggled.emit(video_name, checked)

    def on_delete_video(self, path, name):
        """Emit a signal when the delete button is clicked."""
        self.delete_video.emit(path, name)

    def on_play_video(self, path):
        """Emit a signal when the play button is clicked."""
        print(path)
        self.play_video.emit(path)