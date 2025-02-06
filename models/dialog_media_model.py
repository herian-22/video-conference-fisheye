import os
# import firebase_admin
# from firebase_admin import credentials, firestore
import cv2
import json
from pygrabber.dshow_graph import FilterGraph


class DialogMediaModel:
    def __init__(self):
        # self.firebase_initialized = False
        self.path_file = os.path.dirname(os.path.realpath(__file__))
        # self.firebase_credential_file = os.path.join(self.path_file, 'moil_key.json')
        # self.token = None  # Token will now come directly from input, not from a file
        # self.db = None

        self.available_cameras = []  # To store detected cameras
        self.detect_cameras()  # Detect cameras during initialization
        # self.load_camera_parameters()
        # self.load_default_token()

    # def initialize_firebase(self):
    #     """Initialize Firebase connection."""
    #     if not self.firebase_initialized:
    #         try:
    #             cred = credentials.Certificate(self.firebase_credential_file)
    #             firebase_admin.initialize_app(cred)
    #             self.db = firestore.client()
    #             self.firebase_initialized = True
    #             print("Firebase initialized successfully.")
    #         except Exception as e:
    #             print(f"Error initializing Firebase: {e}")
    #             return

    # def fetch_data(self):
    #     """Fetch data from Firestore using the token."""
    #     if not self.token:
    #         print("Token is not set.")
    #         return None
    #     try:
    #         doc_ref = self.db.collection('authentication').document(self.token)
    #         doc = doc_ref.get()
    #         if doc.exists:
    #             return doc.to_dict()
    #         else:
    #             print("No document found for the provided token.")
    #             return None
    #     except Exception as e:
    #         print(f"Error fetching data: {e}")
    #         return None

    def detect_cameras(self):
        """Detect available cameras on the system and their indices."""
        # print("Detecting available cameras...")
        
        # Initialize the FilterGraph
        graph = FilterGraph()
        camera_list = graph.get_input_devices()  # Get camera names from pygrabber

        self.available_cameras = []
        for index, camera_name in enumerate(camera_list):
            cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)  # Use DirectShow as the backend
            if cap.isOpened():  # Check if the camera is valid
                ret, _ = cap.read()  # Attempt to read a frame
                if ret:  # Camera is valid if a frame is successfully read
                    self.available_cameras.append((index, camera_name))
                    # print(f"{camera_name} - {index}")
                else:
                    print(f"Invalid camera detected at index {index} ({camera_name})")
                cap.release()
            else:
                print(f"Failed to open camera at index {index} ({camera_name})")
        
        # if self.available_cameras:
        #     print("Available cameras:")
        #     for index, name in self.available_cameras:
        #         print(f"  Index {index}: {name}")
        # else:
        #     print("No cameras detected.")
            
    # def load_camera_parameters(self):
    #     """Load camera parameters from camera_parameters.json."""
    #     json_file = os.path.join(os.path.dirname(os.path.realpath(__file__)), "camera_parameters.json")
    #     print(f"Loading camera parameters from: {json_file}")  # Debug log
    #     if os.path.exists(json_file):
    #         try:
    #             with open(json_file, 'r') as file:
    #                 # Load JSON data
    #                 self.camera_parameters = json.load(file)

    #                 # Sort the parameters by keys in ascending order
    #                 self.camera_parameters = {
    #                     key: self.camera_parameters[key]
    #                     for key in sorted(self.camera_parameters.keys())
    #                 }

    #                 print(f"Camera parameters loaded and sorted: {list(self.camera_parameters.keys())}")
    #         except Exception as e:
    #             print(f"Error loading camera parameters: {e}")
    #             self.camera_parameters = {}
    #     else:
    #         print("camera_parameters.json not found.")
    #         self.camera_parameters = {}

    # def get_camera_names(self):
    #     """Get the list of camera names from parameters."""
    #     return list(self.camera_parameters.keys())

    # def save_data_to_file(self, data, filename):
    #     """Save data to a file, format depends on the file extension."""
    #     try:
    #         # Get Extension file
    #         _, file_extension = os.path.splitext(filename)
    #         file_extension = file_extension.lower().strip('.')

    #         with open(filename, 'w') as file:
    #             if file_extension == "json":
    #                 # Save Data with JSON
    #                 json.dump(data, file, indent=4)
    #             else:
    #                 # Save data with Text
    #                 file.write(data)
    #         print(f"Data successfully saved to {filename}.")
    #     except Exception as e:
    #         print(f"Error saving data to file: {e}")

    # def load_default_token(self):
    #     """Load default token from token_params.txt."""
    #     token_file_path = os.path.join(self.path_file, 'token_params.txt')
    #     if os.path.exists(token_file_path):
    #         try:
    #             with open(token_file_path, 'r') as file:
    #                 self.token = file.read().strip()
    #                 print(f"Default token loaded: {self.token}")
    #         except Exception as e:
    #             print(f"Error reading token file: {e}")
    #             self.token = None
    #     else:
    #         print("Token file not found.")
    #         self.token = None
