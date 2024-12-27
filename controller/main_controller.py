from PySide6.QtWidgets import QFileDialog


class MainController:
    def open_action(self):
        print("OPEN button clicked!")

    def mirror_action(self):
        print("MIRROR button clicked!")

    def start_action(self):
        print("START button clicked!")

    def about_action(self):
        print("ABOUT button clicked!")

    def theme_action(self):
        print("THEME button clicked!")
        
    def __init__(self, parent):
        self.parent = parent
        
    def on_mirror_button_clicked(self):
        print("Mirror button clicked")
        
    def on_start_button_clicked(self):
        print("Start button clicked")

    def select_file(self):
        # Membuka dialog untuk memilih file
        file_dialog = QFileDialog(self.parent)
        file_dialog.setFileMode(QFileDialog.ExistingFile)
        file_dialog.setNameFilter("Media Files (*.mp4 *.avi *.mkv);;All Files (*)")
        if file_dialog.exec():
            selected_file = file_dialog.selectedFiles()[0]
            print(f"Selected File: {selected_file}")
            return selected_file
        return None