import json
import logging
from src.models.cache_model import get_cache_dir
from src.models.virtual_camera_thread_model import VirtualCameraThreadModel
import os
logger = logging.getLogger(__name__)


class MainModel:
    def __init__(self):
        self.virtual_camera_model = None

    def start_virtual_camera(self, source, camera_parameter, device,):
        self.virtual_camera_model = VirtualCameraThreadModel(source, camera_parameter, device,)

