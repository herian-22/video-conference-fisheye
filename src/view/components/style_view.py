import sys
from PySide6.QtGui import QPalette, QColor
import os


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath("..")
    return os.path.join(base_path, relative_path)


ICON_DIR = resource_path("assets/icons")


def get_icon(name):
    icons = {
        "up_dark": ":/assets/icons/arrow_drop_up_dark.svg",
        "down_dark": ":/assets/icons/arrow_drop_down_dark.svg",
    }
    return icons.get(name, "")


def apply_theme(app):
    """Menerapkan tema dark mode ke seluruh aplikasi."""

    app.setStyleSheet(f"""
        {app.styleSheet()}
        QPushButton {{
            icon-size: 24px;
        }}
    """)

    # Menggunakan QPalette untuk mengatur warna tema
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(46, 59, 78))
    palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
    palette.setColor(QPalette.Base, QColor(36, 47, 64))
    palette.setColor(QPalette.AlternateBase, QColor(46, 59, 78))
    palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
    palette.setColor(QPalette.ToolTipText, QColor(255, 255, 255))
    palette.setColor(QPalette.Text, QColor(255, 255, 255))
    palette.setColor(QPalette.Button, QColor(0, 191, 165))
    palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
    palette.setColor(QPalette.BrightText, QColor(255, 0, 0))
    palette.setColor(QPalette.Link, QColor(0, 191, 165))
    palette.setColor(QPalette.Highlight, QColor(0, 142, 118))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))

    app.setPalette(palette)
    stylesheet = """
        QWidget {
            color: white;
            background-color: #222831
        }
        QPushButton {
            background-color: #00473E;
            color: white;
            font-size: 14px;
            padding: 5px;
            border-radius: 5px;
        }
        QPushButton:hover {
            background-color: #008E76;
        }
        QPushButton:pressed {
            background-color: #00735C;
        }
        QLabel {
            font-size: 14px;
        }
        QComboBox {
            background: #2A3240;
            color: white;
            font-size: 12px;
            padding: 6px;
            border-radius: 5px;
            border-color: white;
        }

        QComboBox QAbstractItemView {
            selection-background-color: ;
        }

        QCheckBox {
            color: white;
        }
        QRadioButton {
            color: white;
        }


        QScrollBar:vertical {
            border: none;
            width: 10px;
            margin: 0px 0px 0px 0px;
        }
        QScrollBar::handle:vertical {
            background: black;
            min-height: 20px;
        }

        QScrollBar::track:vertical {
            background: none;
            border: none;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            border: none;
            background: none;
        }
        QPushButton#CloseButton {
            background-color: #FF1744; 
            color: white; 
            font-size: 14px;
            font-weight: bold;
            padding: 8px 16px; 
            border-radius: 5px;
            border: none;  
        }
        QPushButton#CloseButton:hover{
            background-color: #D50000;
        }

    """
    app.setStyleSheet(stylesheet)


class StyleManager:
    @staticmethod
    def generate_spinbox_style():
        up_icon = get_icon("up_dark")
        down_icon = get_icon("down_dark")

        style = f"""
        QDoubleSpinBox, QSpinBox {{
            background-color: #555;
            color: white;
            font-size: 12px;
            padding: 4px;
            border-radius: 5px;
            border: 1px solid #ffffff;
            selection-color: #000000;
            selection-background-color: #ffffff;
        }}

        QDoubleSpinBox::up-button, QDoubleSpinBox::down-button,
        QSpinBox::up-button, QSpinBox::down-button {{
            background-color: #555;
            border: 1px solid #ffffff;
            width: 20px;
            subcontrol-origin: border;
        }}

        QDoubleSpinBox::up-button, QSpinBox::up-button {{
            subcontrol-position: top right;
            border-bottom: 1px solid #ffffff;
            border-top-right-radius: 4px;
        }}

        QDoubleSpinBox::down-button, QSpinBox::down-button {{
            subcontrol-position: bottom right;
            border-bottom-right-radius: 4px;
        }}

        /* Custom SVG Icons */
        QDoubleSpinBox::up-arrow, QSpinBox::up-arrow {{
            image: url({up_icon});
            width: 16px;
            height: 16px;
        }}

        QDoubleSpinBox::down-arrow, QSpinBox::down-arrow {{
            image: url({down_icon});
            width: 16px;
            height: 16px;
        }}

        /* Hover & Pressed Effects */
        QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover,
        QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
            background-color: #666;
        }}

        QDoubleSpinBox::up-button:pressed, QDoubleSpinBox::down-button:pressed,
        QSpinBox::up-button:pressed, QSpinBox::down-button:pressed {{
            background-color: #666;
        }}

        QToolTip {{
            background-color: #00473E;
            color: white;
            padding: 5px 9px;            
            border-radius: 8px;
            font-family: Arial, sans-serif;
            font-size: 14px;
            border: none;
            white-space: nowrap;         
                           
        }}
        """
        return style
    
    @staticmethod
    def generate_combo_purple_style():
        """Generate style untuk combobox variant purple dengan icon custom"""
        # Gunakan down_icon dari get_icon
        down_icon = get_icon("down_dark")
        up_icon = get_icon("up_dark") 
        
        style = f"""
        QComboBox {{
            background-color: #6c5ce7;
            color: white;
            border: none;
            padding: 8px 12px;
            padding-right: 30px;
            border-radius: 4px;
            font-weight: 600;
            min-height: 24px;
            selection-background-color: #5b4bd8;
        }}
        
        QComboBox:hover {{
            background-color: #5b4bd8;
        }}
        
        QComboBox:focus {{
            border: 2px solid #a29bfe;
            outline: none;
        }}
        
        QComboBox:disabled {{
            background-color: #3d3d4d;
            color: #888;
        }}
        
        QComboBox::drop-down {{
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 24px;
            border-left: 1px solid rgba(255, 255, 255, 0.2);
            border-top-right-radius: 4px;
            border-bottom-right-radius: 4px;
            background-color: rgba(0, 0, 0, 0.1);
        }}
        
        QComboBox::down-arrow {{
            image: url({down_icon});
            width: 16px;
            height: 16px;
        }}
        
        QComboBox::down-arrow:on {{
            /* Optional: icon berbeda saat dropdown terbuka */
            image: url({up_icon});
        }}
        
        QComboBox QAbstractItemView {{
            background-color: #2a2a3a;
            border: 1px solid #444;
            border-radius: 4px;
            padding: 4px;
            outline: none;
            selection-background-color: #6c5ce7;
            selection-color: white;
        }}
        
        QComboBox QAbstractItemView::item {{
            padding: 8px 12px;
            border-radius: 2px;
            min-height: 28px;
        }}
        
        QComboBox QAbstractItemView::item:hover {{
            background-color: #3a3a4a;
        }}
        
        QComboBox QAbstractItemView::item:selected {{
            background-color: #6c5ce7;
        }}
        
        QComboBox QScrollBar:vertical {{
            background: #2a2a3a;
            width: 10px;
            border-radius: 5px;
        }}
        
        QComboBox QScrollBar::handle:vertical {{
            background: #6c5ce7;
            min-height: 20px;
            border-radius: 5px;
        }}
        
        QComboBox QScrollBar::handle:vertical:hover {{
            background: #5b4bd8;
        }}
        """
        return style

    MAIN_WINDOW_STYLE = """
    QMainWindow {
        background-color: #2b2f33;
    }
    #centralContainer {
        background-color: #1f2226;
        border-radius: 4px;
    }
    #videoArea {
        background-color: #000000;
        border-radius: 4px;
        border: 2px solid #15181c;
    }
    #videoTile {
        background-color: #2a2e33;
        border: 1px solid #15181c;
        border-radius: 2px;
    }
    """
    LABEL_MENU_STYLE = """
        QLabel {
            color: #ffffff;
            font-size: 14px;
            font-weight: 600;
        }
     """

    BUTTON_CENTER_TEXT_STYLE = """
        QPushButton {
            text-align: center;
            }   
        """
    BUTTON_LEFT_TEXT_STYLE = """
        QPushButton {
            text-align: left;
            }   
        """

    SIDEBAR_BUTTON_STYLE = """
    QPushButton {
        background-color: #30353b;
        color: #e0e0e0;
        border: none;
        border-radius: 6px;
        font-size: 14px;
    }
    QPushButton:hover {
        background-color: #3e444b;
    }
    QPushButton:pressed {
        background-color: #0069A8;
    }
    """

    VIDEO_LABEL_STYLE = """
    QLabel {
        color: #f5f5f5;
        font-size: 16px;
        font-weight: 500;
    }
    """

    CAMERA_PANEL_TITLE_STYLE = """
    QLabel {
        color: #ffffff;
        font-size: 13px;
        font-weight: 600;
    }
    """

    START_CAMERA_BUTTON_STYLE = """
    QPushButton {
        background-color: #0069A8;
        color: white;
        font-size: 16px;
        padding: 8px;
        border: none;
        border-radius: 8px;
    }
    QPushButton:hover {
        background-color: #5A9BD5;
    }
    """
    DEVICE_REFRESH_BUTTON_STYLE = """
    QPushButton {
        background-color: #0069A8;
        color: white;
        font-size: 14px;
        padding: 12px;
        border: none;
        border-radius: 6px;
        text-align: center;
    }
    QPushButton:hover {
        background-color: #5A9BD5;
    }
    """
    CAMERA_OPTION_BUTTON_STYLE = """
    QPushButton {
        text-align: left;
        padding: 6px 11px 6px 20px;
        margin: 4px 0;
        border-radius: 6px;
        border: none;
        background-color: transparent;
        color: #e0e0e0;
        font-size: 16px;
    }
    QPushButton:hover {
        background-color: #4a90e2;
    }
    QPushButton:checked {
        background-color: #4a90e2;
        color: #ffffff;
    }
    QPushButton::icon {
        padding-left: 5px;
        margin-right: 8px;
    }
    """
    STOP_RECORD_BUTTON_STYLE = """
    QPushButton {
        text-align: center;
        background-color: #E74C3C;
        padding: 6px 11px 6px 20px;
        margin: 4px 0;
        border-radius: 6px;
        border: none;
        font-size: 16px;
        color: white;
    }
    QPushButton:hover {
        background-color: #CF3E2F;
    }
    QPushButton:pressed {
        background-color: #B23124;
    }
    QPushButton::icon {
        padding-left: 5px;
        margin-right: 8px;
    }
    """

    LEFT_LAYOUT_START_APP_STYLE = """
    background-color: #4B4B4B;
    margin: 0px;
    padding: 0px;    
    """
    HISTORY_BOX_STYLE = """
    QGroupBox {
        color: white;
        font-size: 14px;
        font-weight: bold;
        border: 1px solid white;
        border-radius: 5px;
    }
    """
    SOURCE_MEDIA_BOX_STYLE = """
    QGroupBox {
        color: white;
        font-size: 16px;
        font-weight: bold;
        border: 1px solid white;
        border-radius: 8px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top center;
        padding: 0 3px;
    }
    """
    MEDIA_BOX_STYLE = """
    QGroupBox {
        color: white;
        font-size: 16px;
        font-weight: bold;
        border: 1px solid white;
        border-radius: 8px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top center;
        padding: 0 3px;
    }
    """
    TEXT_LABEL_BOLD_STYLE = """
    color : white;
    font-size: 16px;
    font-weight: bold;
    margin-bottom: 0px;
    padding-bottom: 0px;
    """

    COMBO_BOX_STYLE = """
    QComboBox {
        background-color: #6E6E6E;
        color: white;
        font-size: 14px;
        padding: 4px;
        border: none;
        border-radius: 6px;
    }
    QComboBox:hover {
        background-color: #7F7F7F;
    }
    """
    COMBO_LARGE_SIDEBAR_STYLE = """
    QComboBox {
        min-width: 196px;
        max-width: 196px;
        min-height: 28px;
        max-height: 28px;
        border-radius: 4px;
        padding: 4px 28px 4px 8px;
        font-size: 12px;
    }
    QComboBox::drop-down {
        border: none;
        width: 20px;
    }
    QComboBox::down-arrow {
        image: none;
    }
    """

    COMBO_VARIANT_DEFAULT_STYLE = """
    QComboBox {
        background-color: #3F4348;
        border: 1px solid #2F3336;
        color: #F0F0F0;
    }
    QComboBox:hover {
        background-color: #4A4F55;
    }
    QComboBox:disabled {
        background-color: #2C2F33;
        color: #777777;
    }
    """
    COMBO_VARIANT_PRIMARY_STYLE = """
    QComboBox {
        background-color: #007ACC;
        border: none;
        color: #FFFFFF;
    }
    QComboBox:hover {
        background-color: #0064A8;
    }
    """
    COMBO_VARIANT_PURPLE_STYLE = """
        QComboBox {
        background-color: #6c5ce7;
        color: white;
        border: none;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        text-align: center;
        padding-left: 20px; 
    }
    
    QComboBox QAbstractItemView::item {
        text-align: center;
        background-color: #2a2a2a;   
        color: #ffffff;             
        selection-background-color: #5c37d4;  
        selection-color: white;thon
        border: 1px solid #444;
        padding: 4px;
        outline: none;
    }
    
    QComboBox::drop-down {
        border: none;
    }
    
    QComboBox::down-arrow {
        image: url(arrow_down.png);
        width: 10px;
        height: 10px;
    }
    QComboBox QAbstractItemView::item:hover {
        background-color: #403060;
        text-align: center;
    }

    """
    LINE_EDIT_STYLE = """
    QLineEdit {
        background-color: #6E6E6E;
        color: white;
        font-size: 14px;
        padding: 4px;
        border: none;
        border-radius: 6px;
    }
    QLineEdit:focus {
        border: 1px solid #007ACC;
    }
    QLineEdit:disabled {
        background-color: #2C2F33;
        color: #777777;
    }
    """

    BUTTON_BASE_LARGE_STYLE = """
    QPushButton {
        min-width: 226px;
        max-width: 226px;
        min-height: 32px;
        max-height: 32px;
        padding: 6px 16px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 600;
    }
    QPushButton:disabled {
        opacity: 0.6;
    }
    """
    BUTTON_BASE_NORMAL_STYLE = """
    QPushButton {
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 500;
    }
    QPushButton:disabled {
        opacity: 0.6;
    }
    """
    BUTTON_NORMAL_STYLE = """
    QPushButton {
        min-width: 120px;
        max-width: 160px;
        min-height: 20px;
        max-height: 20px;
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 500;
    }
    QPushButton:disabled {
        opacity: 0.6;
    }
    """
    BUTTON_SMALL_NORMAL_STYLE = """
    QPushButton {
        min-width: 60px;
        max-width: 60px;
        min-height: 20px;
        max-height: 20px;
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 500;
    }
    QPushButton:disabled {
        opacity: 0.6;
    }
    """

    BUTTON_BASE_SMALL_STYLE = """
    QPushButton {
        min-width: 30px;
        max-width: 30px;
        min-height: 20px;
        max-height: 20px;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 500;
    }
    QPushButton:disabled {
        opacity: 0.6;
    }
    """

    # ---- variant warna ----
    BUTTON_VARIANT_DEFAULT_STYLE = """
    QPushButton {
        background-color: #F5F5F5;
        color: #444444;
        border: 1px solid #C0C0C0;
    }
    QPushButton:hover {
        background-color: #FFFFFF;
    }
    QPushButton:pressed {
        background-color: #E5E5E5;
    }
    """
    BUTTON_VARIANT_SUCCESS_STYLE = """
    QPushButton {
        background-color: #00A085;
        color: #FFFFFF;
        border: 1px solid #00A085;
    }
    QPushButton:hover {
        background-color: #008F73;
    }
    QPushButton:pressed {
        background-color: #00A085;
    }
    """

    BUTTON_VARIANT_WARNING_STYLE = """
        QPushButton {
            background-color: #FAB11E;
            color: #FFFFFF;
            border: 1px solid #FAB11E;
        }
        QPushButton:hover {
            background-color: #E7A41C;
        }
        QPushButton:pressed {
            background-color: #E7A41C;
        }
    """

    BUTTON_VARIANT_PRIMARY_STYLE = """
    QPushButton {
        background-color: #007ACC;
        color: #FFFFFF;
        border: none;
    }
    QPushButton:hover {
        background-color: #0064A8;
    }
    QPushButton:pressed {
        background-color: #004F82;
    }
    """
    BUTTON_PRIMARY_STYLE = """
    QPushButton {
        background-color: #007ACC;
        color: #FFFFFF;
        border: none;
    }
    """

    BUTTON_VARIANT_DANGER_STYLE = """
    QPushButton {
        background-color: #E74C3C;
        color: #FFFFFF;
        border: none;
    }
    QPushButton:hover {
        background-color: #CF3E2F;
    }
    QPushButton:pressed {
        background-color: #B23124;
    }
    """

    BUTTON_ICON_STYLE = """
    QPushButton {
        background-color: transparent;           
        border: 2px solid transparent;
        border-radius: 8px;               
        padding: 0px;
        margin: 0px;
    }
    QPushButton:checked {
        background-color: #005A9E;           /* Biru lebih gelap saat aktif/terpilih */
        
    }
    QPushButton:hover {
        background-color: #0066B2;           /* Biru sedikit lebih terang saat hover */
    }
    QPushButton:pressed {
        background-color: #004C8C;           /* Biru lebih gelap saat ditekan */
    }
    """

    BUTTON_TEXT_CENTER = """
        QPushButton{
            text-align : center;
        }
    """

    LOADER_STYLE = """
            QDialog {
                border-radius: 12px;
            }
            QLabel#titleLabel {
                font-size: 18px;
                font-weight: bold;
                qproperty-alignment: AlignCenter;
            }
            QProgressBar {
                font-size: 18px;
                height: 22px;
                border: 1px solid #4c566a;
                border-radius: 10px;
                background-color: #3b4252;
                text-align: center;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #007ACC;
                border-radius: 10px;
            }
            QPushButton {
                background-color: #4c566a;
                border: none;
                border-radius: 8px;
                color: #d8dee9;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #81a1c1;
            }
            """
    QMESSAGEBOX_STYLESHEET = """
        QMessageBox {
            background-color: #222831;
            color: white;
        }

         /* No background label*/
        QMessageBox QLabel {
            background: transparent;
            padding: 5px;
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
            background-color: #007ACC;
            color: white;
        }
        QMessageBox QPushButton[text="OK"]:hover,
        QMessageBox QPushButton[text="&OK"]:hover,
        QMessageBox QPushButton[text="Yes"]:hover,
        QMessageBox QPushButton[text="&Yes"]:hover {
            background-color: #0064A8;
        }
        QMessageBox QPushButton[text="OK"]:pressed,
        QMessageBox QPushButton[text="&OK"]:pressed,
        QMessageBox QPushButton[text="Yes"]:pressed,
        QMessageBox QPushButton[text="&Yes"]:pressed {
            background-color: #004F82;
        }
        
        /* Tombol No / Cancel */
        QMessageBox QPushButton[text="No"],
        QMessageBox QPushButton[text="&No"],
        QMessageBox QPushButton[text="Cancel"],
        QMessageBox QPushButton[text="&Cancel"] {
            background-color: #D7D9DA;
            color: black;
        }
        QMessageBox QPushButton[text="No"]:hover,
        QMessageBox QPushButton[text="&No"]:hover,
        QMessageBox QPushButton[text="Cancel"]:hover,
        QMessageBox QPushButton[text="&Cancel"]:hover {
            background-color: #A7A7A7;
        }
        QMessageBox QPushButton[text="No"]:pressed,
        QMessageBox QPushButton[text="&No"]:pressed,
        QMessageBox QPushButton[text="Cancel"]:pressed,
        QMessageBox QPushButton[text="&Cancel"]:pressed {
            background-color: #A9ABAC;
        }
    """
    TOOLTIP_STYLE = """
        QToolTip {
            background-color: #007ACC;
            color: white;
            min-width: 200px;
            min-height: 30px;
            
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12pt;
            text-align: center;     
        }
    """
    VIDEO_SLIDER_STYLE = """
        QSlider::groove:horizontal {
            border: 1px solid #999999;
            height: 4px;
            background: #333333;
            border-radius: 4px;
        }
        
        QSlider::handle:horizontal {
            background: #007ACC;
            border: 1px solid #5c5c5c;
            width: 12px;
            height: 12px;
            border-radius: 6px;
            margin: -4px 0; 
        }
        
        QSlider::sub-page:horizontal {
            background: #007ACC;
            border-radius: 4px;
            height: 4px;
        }
    """

    PLAYBACK_BUTTON_STYLE = """
            QPushButton {
                background-color: #007ACC;
                color: white;
                font-size: 11px;
                padding: 6px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #0064A8;
            }
            QPushButton:pressed {
                background-color: #004F82;
            }
        """

    CONTEXT_MENU_STYLE = """
            QMenu {
                background-color: #2c3e50;
                border: 1px solid #34495e;
                border-radius: 4px;
                padding: 6px;
            }
            QMenu::item {
                background-color: transparent;
                color: white;
                padding: 8px;
                border-radius: 5px;
            }
            QMenu::item:selected {
                background-color: #16a085;
            }
            QMenu::item:hover {
                background-color: #1abc9c;
            }
        """


@staticmethod
def get_style(style_name):
    return getattr(StyleManager, style_name, "")
