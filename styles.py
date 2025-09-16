import sys
from PySide6.QtGui import QPalette, QColor
import os
import resources_rc


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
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
            background-color: #00BFA5;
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
        """
        return style

    CLOSE_BUTTON_STYLE = """
        QPushButton {
            background-color: #FF1744; 
            color: white; 
            font-size: 14px;
            padding: 8px 16px; 
            border-radius: 5px;
            border: none;  
        }
        QPushButton:hover {
            background-color: #D50000;
        }
    """

    OK_BUTTON_STYLE = """
        QPushButton {
            background-color: #28a745; 
            color: white; 
            font-size: 14px;
            padding: 6px 14px; 
            border-radius: 5px;
            border: none;  
        }
        QPushButton:hover {
            background-color: #218838;
        }
    """
    TOOLTIP_STYLE ="""
        QToolTip {
            background-color: #00BFA5;
            color: white;
            padding: 4px 8px;            
            border-radius: 8px;
            font-family: Arial, sans-serif;
            font-size: 12px;
            border: none;
            white-space: nowrap;         
                           
        }
    """

    CANCEL_BUTTON_STYLE = """
        QPushButton {
            background-color: red;
            color: white;
            font-size: 14px;
            padding: 6px 14px; 
            border-radius: 5px;
            border: none;
        }
        QPushButton:hover {
            background-color: #FF4C4C;
        }
        QPushButton:pressed {
            background-color: #CC0000;
        }
    """

    SIDEBAR_BUTTON_STYLE = """
        QPushButton {
            background-color: #00BFA5; 
            color: white; 
            font-size: 16px;
            border-radius: 8px;
            font-weight: 600;
            padding: 5px 10px 5px 50px;
            min-width: 120px;
            text-align: left;
        }
        QPushButton:hover {
            background-color: #008E76;
        }
        QPushButton:pressed {
            background-color: #00735C;
        }
        QPushButton::icon {
            padding-left: 5px;
            margin-right: 8px;
        }
    """

    DANGER_BUTTON_STYLE = """
        QPushButton {
            background-color: red;
            color: white;
            font-size: 16px;
            border-radius: 10px;
            padding: 5px 10px 5px 50px;
            min-width: 120px;
            text-align: left;
        }
        QPushButton:hover {
            background-color: #FF4C4C;
        }
        QPushButton:pressed {
            background-color: #CC0000;
        }
        QPushButton::icon {
            padding-left: 5px;
            margin-right: 8px;
        }
    """

    SUCCES_BUTTON_STYLE = """
        QPushButton {
            background-color: #28a745;
            color: white;
            font-size: 16px;
            border-radius: 10px;
            padding: 5px 10px 5px 50px;
            min-width: 120px;
            text-align: left;
        }
        QPushButton:hover {
            background-color: #218838;
        }
        QPushButton:pressed {
            background-color: #1e7e34;
        }
        QPushButton::icon {
            padding-left: 5px;
            margin-right: 8px;
        }
    """

    ON_BUTTON_STYLE = """
            QPushButton {
                background-color: #28a745;
                color: white;
                font-size: 12px;
                padding: 10px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:pressed {
                background-color: #1e7e34;
            }
    """

    OFF_BUTTON_STYLE = """
            QPushButton {
                background-color: red;
                color: white;
                font-size: 12px;
                padding: 10px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #FF4C4C;
            }
            QPushButton:pressed {
                background-color: #CC0000;
            }
    """

    SECONDARY_BUTTON_STYLE = """
            QPushButton {
                background-color: grey;
                color: white;
                font-size: 12px;
                padding: 10px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #A9A9A9;
            }
            QPushButton:pressed {
                background-color: #505050;
            }
    """

    BOTTOM_MENU_BUTTON_STYLE = """
        QPushButton{
            background-color: #00BFA5;
            color: white;
            font-size: 12px;
            padding: 10px;
            border-radius: 10px;
        }                         
        QPushButton:hover {
            background-color: #008E76;
        }
        QPushButton:pressed {
            background-color: #00735C;
        }
        QPushButton:disabled {
            background-color: #B0B0B0;  # Light gray color when disabled
            color: #707070;  # Darker text color when disabled
            border: 2px solid #A0A0A0;  # Slightly darker border
        }
    """

    CONTEXT_MENU_STYLE = """
        QMenu {
            background-color: #2c3e50;
            border: 1px solid #34495e;
            border-radius: 4px;
            padding: 5px;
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

    VERTICAL_SLIDER_STYLE = """
        QSlider {
            margin: 0;
            padding: 0;
        }
        QSlider::groove:vertical {
            width: 8px;
            background: #333;  
            border-radius: 4px;
        }
        QSlider::handle:vertical {
            height: 16px;
            background: #00BFA5; 
            border-radius: 8px;
            border: 2px solid #006F5F;  
            margin: -4px 0;  
        }
        QSlider::sub-page:vertical {
            background: #00BFA5;  
            border-radius: 4px;
        }
        QSlider::add-page:vertical {
            background: #444;  
            border-radius: 4px;
        }
        QSlider::handle:hover {
            background: #00A28F;  
        }
        QSlider::handle:pressed {
            background: #007F6F;  
        }
    """
    HORIZONTAL_SLIDER_STYLE = """
        QSlider {
            margin: 0;
            padding: 0;
        }
        QSlider::groove:horizontal {
            height: 8px;
            background: #333;  /* Darker background for the groove */
            border-radius: 4px;
        }
        QSlider::handle:horizontal {
            width: 16px;
            background: #00BFA5;  /* Base color for the handle */
            border-radius: 8px;
            border: 2px solid #006F5F;  /* Darker shade for the handle border */
            margin: -4px 0;  /* Centers the handle */
        }
        QSlider::sub-page:horizontal {
            background: #00BFA5;  /* Base color for the filled part of the slider */
            border-radius: 4px;
        }
        QSlider::add-page:horizontal {
            background: #444;  /* Dark background for the unfilled part of the slider */
            border-radius: 4px;
        }
        QSlider::handle:hover {
            background: #00A28F;  /* Slightly darker color for hover effect */
        }
        QSlider::handle:pressed {
            background: #007F6F;  /* Darker color when the handle is pressed */
        }
    """
    LOADER_STYLE = """
        QDialog {
            border-radius: 12px;
        }
        QLabel#titleLabel {
            font-size: 16px;
            font-weight: bold;
            qproperty-alignment: AlignCenter;
        }
        QProgressBar {
            font-size: 16px;
            height: 20px;
            border: 1px solid #4c566a;
            border-radius: 10px;
            background-color: #3b4252;
            text-align: center;
            color: white;
        }
        QProgressBar::chunk {
            background-color: #00BFA5;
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
    SIDEBAR_CARD_BUTTON_STYLE = """
        QPushButton {
            background-color: white;
            color: black;
            font-size: 10px;
            border-radius: 5px;
        }
        QPushButton:hover {
            background-color: #eeeeee;
        }
    """

    SIDEBAR_SMALL_BUTTON_STYLE = """
        QPushButton {
            background-color: #00BFA5; 
            color: white; 
            font-size: 16px;
            border-radius: 8px;
            font-weight: 600;
            padding: 5px;
            min-width: 30px;
        }
        QPushButton:hover {
            background-color: #008E76;
        }
        QPushButton:pressed {
            background-color: #00735C;
        }
        QPushButton::icon {
            padding-left: 5px;
            margin-right: 8px;
        }
    """

    DISABLED_BUTTON_STYLE = """
        QPushButton {
            background-color: #B0B0B0;  # Light gray color when disabled
            color: #707070;  # Darker text color when disabled
            font-size: 16px;
            border-radius: 8px;
            font-weight: 600;
            padding: 5px;
            min-width: 30px;
            border: 2px solid #A0A0A0;  # Slightly darker border
            text-align: left;
        }
        QPushButton::icon {
            padding-left: 5px;
            margin-right: 8px;
        }
        QPushButton:disabled {
            background-color: #B0B0B0;  # Light gray color when disabled
            color: #707070;  # Darker text color when disabled
            border: 2px solid #A0A0A0;  # Slightly darker border
            cursor: not-allowed;  # Change cursor to indicate disabled state
        }
    """

    SIDEBAR_CARD_SCROLLBAR_STYLE = """
            QScrollArea {
                border: none;
            }
            
            /* Vertical Scrollbar */
            QScrollBar:vertical {
                border: none;
                background: #2D2D2D;
                width: 8px;
                margin: 0px 0px 0px 0px;
            }
            
            QScrollBar::handle:vertical {
                background: #555555;
                min-height: 20px;
                border-radius: 4px;
            }
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
                height: 0px;
            }
            
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
            
            /* Horizontal Scrollbar (disabled in your case) */
            QScrollBar:horizontal {
                height: 0px;
            }
        """
    
    ALERT_STYLE = """
            QMessageBox {
                background-color: #222831;
                color: white;
                font-family: Arial;
                min-width: 900px;
                min-height: 900px;
            }
            
            QMessageBox QLabel#qt_msgbox_label,
            QMessageBox QLabel#qt_msgbox_informativelabel {
                qproperty-alignment: AlignCenter;
                font-size: 14px;
                padding: 32px;
                background-color: transparent;
            }
            
            QMessageBox QPushButton {
                min-width: 80px;
                padding: 5px 10px;
                border-radius: 4px;
                border: 1px solid #444;
            }
            
            QMessageBox QPushButton[text="Yes"],
            QMessageBox QPushButton[text="&Yes"] {  /* Menangkap juga versi dengan shortcut '&' */
                background-color: #00BFA5; 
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
                background-color: red; 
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
                background-color: #00BFA5;
                color: white;
            }
            QMessageBox QPushButton[text="OK"]:hover,
            QMessageBox QPushButton[text="&OK"]:hover {
                background-color: #008E76;
            }
            QPushButton[text="OK"]:pressed {
            background-color: #00735C;
            }
        """
    
    PLAYBACK_BUTTON_STYLE = """
            QPushButton {
                background-color: #00BFA5;
                color: white;
                font-size: 10px;
                padding: 6px;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #008E76;
            }
            QPushButton:pressed {
                background-color: #00735C;
            }
        """

    @staticmethod
    def get_style(style_name):
        return getattr(StyleManager, style_name, "")