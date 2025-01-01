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
model_path = "util/yolov11n-face.pt"
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model file '{model_path}' not found!")
model = YOLO(model_path)

# OpenCV Video Capture
# video_path = "util/video2.avi"
# cap = cv2.VideoCapture(video_path)

video_path = 0
cap = cv2.VideoCapture(video_path, cv2.CAP_DSHOW)
map_x_default, map_y_default = moildev.maps_panorama_car(180, 80, 180)

# Set frame dimensions
imageWidth, imageHeight = 2592, 1944
cap.set(cv2.CAP_PROP_FRAME_WIDTH, imageWidth)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, imageHeight)


fourcc = cv2.VideoWriter_fourcc(*'MJPG')
cap.set(cv2.CAP_PROP_FOURCC, fourcc)

WIDTH, HEIGHT = 640, 480
if not cap.isOpened():
    print(f"Error: Unable to open video device '{video_path}'.")
    exit()

# Function to dynamically combine images
def combine_images(images, width, height):
    num_images = len(images)
    cols = int(np.ceil(np.sqrt(num_images)))
    rows = int(np.ceil(num_images / cols))

    cell_width = width // cols
    cell_height = height // rows
    combined_frame = np.zeros((rows * cell_height, cols * cell_width, 3), dtype=np.uint8)

    for idx, img in enumerate(images):
        resized_img = cv2.resize(img, (cell_width, cell_height), interpolation=cv2.INTER_LINEAR)
        r, c = divmod(idx, cols)
        combined_frame[r * cell_height:(r + 1) * cell_height, c * cell_width:(c + 1) * cell_width] = resized_img

    return combined_frame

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

        # Remap the frame for default fisheye correction
        frame = cv2.remap(frame, map_x_default, map_y_default, interpolation=cv2.INTER_LINEAR)

        frame = cv2.resize(frame, (WIDTH*2, HEIGHT), interpolation=cv2.INTER_AREA)
        # YOLO Face Detection
        results = model.predict(source=frame, conf=0.8, imgsz=WIDTH*2, max_det=10, stream=False)

        # Process detections
        processed_images = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2
                # Crop a square area around the center
                crop_size = max(x2 - x1, y2 - y1)  # Use the larger dimension

                half_size = crop_size*3

                # Define crop boundaries
                crop_x1 = max(0, center_x - half_size)
                crop_y1 = max(0, center_y - half_size)
                crop_x2 = min(frame.shape[1], center_x + half_size)
                crop_y2 = min(frame.shape[0], center_y + half_size)

                # Crop the area
                cropped_image = frame[crop_y1:crop_y2, crop_x1:crop_x2]
                processed_images.append(cropped_image)

        # Combine all processed images
        if processed_images:
            combined_frame = combine_images(processed_images, WIDTH, HEIGHT)
        else:
            combined_frame = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)


        combined_frame = cv2.resize(combined_frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA)
        # Send the combined frame to the virtual camera
        cam.send(combined_frame)

        # Wait for the next frame
        cam.sleep_until_next_frame()

        # Log processing time for the frame
        print(f"Frame processing time: {time.time() - time_start:.3f}s")

# Release the video capture
cap.release()
