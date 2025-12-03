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
        "up_dark": ":/icons/assets/icons/arrow_drop_up_dark.svg",
        "down_dark": ":/icons/assets/icons/arrow_drop_down_dark.svg",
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
            background-color: #2A3240;
            color: white;
            font-size: 12px;
            padding: 6px;
            border-radius: 5px;
            border: 1px solid #ffffff;
        }}

        QDoubleSpinBox::up-button, QDoubleSpinBox::down-button,
        QSpinBox::up-button, QSpinBox::down-button {{
            background-color: #2A3240;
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
            background-color: #393E46;
        }}

        QDoubleSpinBox::up-button:pressed, QDoubleSpinBox::down-button:pressed,
        QSpinBox::up-button:pressed, QSpinBox::down-button:pressed {{
            background-color: #00ADB5;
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

    CAMERA_OPTION_BUTTON_STYLE = """
    QPushButton {
        text-align: left;
        padding: 8px 10px;
        margin: 4px 0;
        border-radius: 6px;
        border: none;
        background-color: transparent;
        color: #e0e0e0;
        font-size: 12px;
    }
    QPushButton:hover {
        background-color: #4a90e2;
    }
    QPushButton:checked {
        background-color: #4a90e2;
        color: #ffffff;
    }
    """

    @staticmethod
    def get_style(style_name):
        return getattr(StyleManager, style_name, "")