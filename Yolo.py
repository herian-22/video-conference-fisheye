import cv2
import os
import time
import numpy as np
import pyvirtualcam
from pyvirtualcam import PixelFormat
from ultralytics import YOLO
from util.moildev import Moildev

# Initialize Moildev
moildev = Moildev.Moildev("util/syue_7730v1_7_2592x1944_yuanman_Andy_20231031.json")
# map_x, map_y = moildev.maps_anypoint_mode1(0, 180, 3)
# Load YOLO Model
model_path = "util/yolov11n-face.pt"  # Path ke model YOLO
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model file '{model_path}' not found!")
model = YOLO(model_path)  # Load model

# OpenCV Video Capture

# File source
# video_path = "util/video2.avi"
# cap = cv2.VideoCapture(video_path)
# map_x, map_y = moildev.maps_panorama_car(130, 80, 0)

#  webcam
video_path = "assets/recorded_video_Original_FisheyeView_20250114_142133.avi"
cap = cv2.VideoCapture(video_path)
map_x, map_y = moildev.maps_panorama_car(110, 0, 160)

# Set frame dimensions for the video
imageWidth, imageHeight = 2592, 1944
cap.set(cv2.CAP_PROP_FRAME_WIDTH, imageWidth)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, imageHeight)
fourcc = cv2.VideoWriter_fourcc(*'MJPG')
cap.set(cv2.CAP_PROP_FOURCC, fourcc)

WIDTH, HEIGHT = 640*2, 480
# WIDTH, HEIGHT = 2592//4, 1944//4
# WIDTH, HEIGHT = 640, 480
if not cap.isOpened():
    print(f"Error: Unable to open video device '{video_path}'.")
    exit()

# Open virtual camera
with pyvirtualcam.Camera(width=WIDTH, height=HEIGHT, fps=30, fmt=PixelFormat.BGR) as cam:
    print(f"Virtual camera started: {cam.device}")

    while cap.isOpened():
        time_start = time.time()

        # Read a frame from the video file
        ret, frame = cap.read()
        if not ret:
            print("End of video file or error reading the frame.")
            break

        # Remap the frame for fisheye correction
        frame = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)

        # Resize for faster processing
        small_frame = cv2.resize(frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)


        # YOLOv11 Face Detection
        results = model.predict(source=small_frame, conf=0.5, imgsz=WIDTH, max_det=10, stream=False)

        # Process detections and draw bounding boxes
        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])  # Bounding box coordinates
                confidence = float(box.conf[0])        # Confidence score

                # Draw bounding box
                cv2.rectangle(small_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(small_frame, f"Conf: {confidence:.2f}", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # Send the frame to the virtual camera
        cam.send(small_frame)

        # Wait for the next frame
        cam.sleep_until_next_frame()

        # Log processing time for the frame
        print(f"Frame processing time: {time.time() - time_start:.3f}s")

# Release the video capture
cap.release()
