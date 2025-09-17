import json
import logging
from models.cache_model import get_cache_dir
import os
logger = logging.getLogger(__name__)


class ResolutionModel:
    def __init__(self, cache_path=os.path.join(get_cache_dir(), "cache/views_config.json")):
        self.cache_path = cache_path
        self.height = None
        self.width = None

        self.height_maps = None
        self.width_maps = None
        self.load_resolution()

    def load_resolution(self):
        """Load resolution from the cache file."""
        try:
            with open(self.cache_path, 'r') as file:
                data = json.load(file)
                camera = data["placement_camera"]
                data = data[camera]
                if "resolution_canvas" in data:
                    self.height = data["resolution_canvas"].get("height")
                    self.width = data["resolution_canvas"].get("width")
                    self.height_maps = data["resolution_maps"].get("height")
                    self.width_maps = data["resolution_maps"].get("width")
                else:
                    raise ValueError(logger.error("Resolution canvas or maps data is missing in the cache."))
        except (FileNotFoundError, json.JSONDecodeError, ValueError) as e:
            logger.error(f"Error loading resolution data: {e}")

    def get_resolution(self):
        """Return the width and height as a tuple."""
        if self.height is not None and self.width is not None:
            return self.width, self.height
        return None, None

    def get_resolution_maps(self):
        """Return the width and height as a tuple."""
        if self.height_maps is not None and self.width_maps is not None:
            return self.width_maps, self.height_maps
        return None, None

    def update_resolution(self, width, height):
        """Update the resolution and save it to the cache file."""
        self.width = width
        self.height = height

        # Update the in-memory resolution
        data = {
            "resolution_canvas": {
                "width": self.width,
                "height": self.height
            }
        }

        # Save the updated resolution to the cache file
        try:
            with open(self.cache_path, 'w') as file:
                json.dump(data, file, indent=4)
            logger.info(f"Resolution updated to {self.width}x{self.height} and saved to cache.")
        except IOError as e:
            logger.error(f"Error saving updated resolution to cache: {e}")

    def update_resolution_maps(self, width, height, worker):
        """Update the resolution and save it to the cache file."""
        self.width_maps = width
        self.height_maps = height

        # Update the in-memory resolution
        data = {
            "resolution_maps": {
                "width": self.width,
                "height": self.height
            }
        }

        # Read the existing data from the cache
        try:
            with open(self.cache_path, 'r') as file:
                data = json.load(file)

            placement_camera = data["placement_camera"]
            # Update resolution_maps
            data[placement_camera]["resolution_maps"]["width"] = self.width_maps
            data[placement_camera]["resolution_maps"]["height"] = self.height_maps

            # Save the updated resolution_maps back to the cache file
            with open(self.cache_path, 'w') as file:
                json.dump(data, file, indent=4)

            logger.info(f"Resolution updated to {self.width_maps}x{self.height_maps} and saved to cache.")
            # Call generate_maps() in VirtualCameraWorker after updating the resolution
            if worker.isRunning():
                worker.generate_maps()
        except IOError as e:
            logger.error(f"Error saving updated resolution to cache: {e}")

    def __str__(self):
        """Return string representation of resolution."""
        return logger.info(f"Resolution: {self.width}x{self.height}")
