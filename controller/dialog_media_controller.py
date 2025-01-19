import json

from PySide6.QtWidgets import QMessageBox


class MediaDialogController:
    def __init__(self, model):
        self.model = model
        self.model.initialize_firebase()
        self.selected_camera_parameter = None
        self.selected_device_index = None

    def handle_fetch_and_cache(self):
        """Fetch and cache data using the model."""
        data = self.model.fetch_data()
        if data:
            self.model.save_data_to_file(data['cameraParameter'], "models/camera_parameters.json")

            # Reload the camera parameters after saving
            self.model.load_camera_parameters()
            print("Data fetched and cached successfully.")
        else:
            # Show pop-up error message using QMessageBox
            QMessageBox.critical(
                None,
                "Error",
                "Camera Token Not Found",
                QMessageBox.Ok
            )
            print("No data found or error occurred.")

    def set_token(self, token):
        """Set the token in the model."""
        self.model.token = token  # Update the token in the model
        self.model.save_data_to_file(token, "models/token_params.txt")
        print(f"Controller: Token set to {token}")

    def get_available_cameras(self):
        """Get the list of available cameras from the model."""
        self.model.detect_cameras()
        # Ensure the format is a list of tuples: [(index, name), ...]
        return [(index, name) for index, name in self.model.available_cameras]


    def get_camera_names(self):
        """Get the list of camera names from the model."""
        return self.model.get_camera_names()

    def set_selected_values(self, camera_parameter, device_index):
        """Set selected values from dialog."""
        self.selected_camera_parameter = camera_parameter
        self.selected_device_index = device_index
        print(
            f"Controller: Camera Parameter: {self.selected_camera_parameter}, Device Index: {self.selected_device_index}")
