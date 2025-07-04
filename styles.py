from PySide6.QtGui import QPalette, QColor

def apply_theme(app):
    """Menerapkan tema dark mode ke seluruh aplikasi."""
    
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

    # Stylesheet tambahan untuk memastikan semua elemen menggunakan dark mode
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

        QDoubleSpinBox {
            background: #2A3240;
            color: white;
            font-size: 12px;
            padding: 6px;
            border-radius: 5px;
            border-color: white;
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

        QDoubleSpinBox {
            color: white;
            font-size: 12px;
            border: 2px solid #cccccc;    /* Warna border */
            border-radius: 4px;        /* Border melengkung */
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

CLOSE_BUTTON_STYLE = """
    QPushButton {
        background-color: #FF1744; 
        color: white; 
        font-size: 14px;
        font-weight: bold;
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
        background-color: #456882; 
        color: white; 
        font-size: 14px;
        font-weight: bold;
        padding: 8px 16px; 
        border-radius: 5px;
        border: none;  
    }
    QPushButton:hover {
        background-color: #D50000;
    }
"""
CANCEL_BUTTON_STYLE = """
    QPushButton {
        background-color: red;
        color: white;
        font-size: 14px;
        font-weight: bold;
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