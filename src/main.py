import sys
import os
from PySide6.QtCore import QCoreApplication
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PySide6.QtGui import QFontDatabase, QFont
from PySide6.QtWidgets import QApplication
from src.models.icons.icon_models import resource_path
from src.view.main_window import UiMainWindow
from src.controller.main_controller import MainController
from src.view.components import resources_rc
from src.view.components.style_view import StyleManager

os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "0"
os.environ["QT_SCALE_FACTOR_ROUNDING_POLICY"] = "PassThrough"
# os.environ["QT_LOGGING_RULES"] = "*.info=false;*.warning=false"

class MainWindow:
    """
      Represents the main window of the application.

      Initializes the application by creating an instance of the Model class,
      an instance of the Ui_MainWindow class, and an instance of the Controller
      class with the Ui_MainWindow and Model instances. The window is then shown.
      """
    def __init__(self):
        """
        Initializes the application by creating an instance of the Model class,
        an instance of the Ui_MainWindow class, and an instance of the Controller
        class with the Ui_MainWindow and Model instances. The window is then shown.
        """
        QCoreApplication.setOrganizationName("PerseveranceTechnology")
        QCoreApplication.setApplicationName("MoilMeet")
        ui_main_window = UiMainWindow()
        self.win = MainController(ui_main_window)
        self.win.show()
        self.win.check_last_source()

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
    sys.exit(app.exec())