from PySide6.QtGui import QPalette, QColor

def apply_dark_theme(app):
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
    dark_stylesheet = """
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
            background-color: #3A4A5E;
            color: white;
            border: 1px solid #5A6A7E;
            padding: 5px;
            border-radius: 3px;
        }
        QComboBox QAbstractItemView {
            background-color: #3A4A5E;
            selection-background-color: #008E76;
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
            background: #00BFA5;
            min-height: 20px;
            border-radius: 5px;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            border: none;
            background: none;
        }
    """
    app.setStyleSheet(dark_stylesheet)
