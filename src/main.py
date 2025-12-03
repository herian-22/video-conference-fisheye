import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtGui import QFontDatabase, QFont
from PySide6.QtWidgets import QApplication
from src.models.icons.icon_models import resource_path
from src.view.main_window import MainWindow


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet("""
        QWidget {
            color: white;
        }
    """)
    poppins_id = QFontDatabase.addApplicationFont(
        resource_path("assets/fonts/Poppins-Regular.ttf")
    )

    if poppins_id != -1:
        families = QFontDatabase.applicationFontFamilies(poppins_id)
        if families:
            poppins_family = families[0]
            app.setFont(QFont(poppins_family, 10))
        else:
            print("Poppins loaded but no family found, fallback to system font.")
    else:
        print("Failed to load Poppins, fallback to system font.")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())