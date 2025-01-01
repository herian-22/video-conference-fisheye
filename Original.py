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
# map_x, map_y = moildev.maps_anypoint_mode1(0, 180, 4)

# OpenCV Video Capture

# File source
# video_path = "util/video2.avi"
# cap = cv2.VideoCapture(video_path)
# map_x, map_y = moildev.maps_panorama_car(130, 80, 0)

#  webcam
video_path = 0
cap = cv2.VideoCapture(video_path, cv2.CAP_DSHOW)
map_x, map_y = moildev.maps_panorama_car(180, 80, 180)

# Set frame dimensions for the video
imageWidth, imageHeight = 2592, 1944
cap.set(cv2.CAP_PROP_FRAME_WIDTH, imageWidth)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, imageHeight)
fourcc = cv2.VideoWriter_fourcc(*'MJPG')
cap.set(cv2.CAP_PROP_FOURCC, fourcc)

# WIDTH, HEIGHT = 1280//2, 480//2
# WIDTH, HEIGHT = 2592//4, 1944//4
WIDTH, HEIGHT = 640*2, 480*2  # Output resolution for virtual camera
PROCESSED_WIDTH, PROCESSED_HEIGHT = WIDTH * 2, HEIGHT  # Processing resolution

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

        # Resize the frame for processing (1280x480)
        processed_frame = cv2.resize(frame, (PROCESSED_WIDTH, PROCESSED_HEIGHT), interpolation=cv2.INTER_LINEAR)

        # Crop or scale the processed frame to 640x480 for the virtual camera
        # Option 1: Crop the center portion
        start_x = (PROCESSED_WIDTH - WIDTH) // 2
        cropped_frame = processed_frame[:, start_x:start_x + WIDTH]

        # Option 2: Downscale to fit (uncomment if needed)
        # cropped_frame = cv2.resize(processed_frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)

        # Send the cropped or resized frame to the virtual camera
        cam.send(cropped_frame)

        # Wait for the next frame
        cam.sleep_until_next_frame()

        # Log processing time for the frame
        print(f"Frame processing time: {time.time() - time_start:.3f}s")

# Release the video capture
cap.release()
