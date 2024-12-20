import cv2
import mediapipe as mp
import os
import pyvirtualcam
from pyvirtualcam import PixelFormat
from util.moildev import Moildev
import time

# Initialize Moildev
moildev = Moildev.Moildev("util/syue_7730v1_7_2592x1944_yuanman_Andy_20231031.json")
# map_x, map_y = moildev.maps_anypoint_mode1(10, 0, 3)
map_x, map_y = moildev.maps_panorama_car(110, 80, 0)

# map_x, map_y = moildev.maps_panorama_tube(0, 110)


# Initialize MediaPipe Face Detection and Drawing utils
mp_face_detection = mp.solutions.face_detection
mp_drawing = mp.solutions.drawing_utils

# Load OpenCV's Haar Cascade for face detection as a backup
haar_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# OpenCV Video Capture
video_path = 0  # Use 0 for webcam
cap = cv2.VideoCapture(video_path, cv2.CAP_DSHOW)
# Set frame dimensions for the video
imageWidth, imageHeight = 2592, 1944  # Adjust as needed
cap.set(cv2.CAP_PROP_FRAME_WIDTH, imageWidth)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, imageHeight)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, imageHeight)

fourcc = cv2.VideoWriter_fourcc(*'MJPG')
cap.set(cv2.CAP_PROP_FOURCC, fourcc)
WIDTH = 640*2
HEIGHT = 480
if not cap.isOpened():
    print(f"Error: Unable to open video device '{video_path}'.")
    exit()

# Open virtual camera
with pyvirtualcam.Camera(width=WIDTH, height=HEIGHT, fps=30, fmt=PixelFormat.BGR) as cam:
    print(f"Virtual camera started: {cam.device}")

    # Initialize face detection model
    with mp_face_detection.FaceDetection(min_detection_confidence=0.6) as face_detection:
        while cap.isOpened():
            time_start = time.time()

            # Read a frame from the video file
            ret, frame = cap.read()

            if not ret:
                print("End of video file or error reading the frame.")
                break

            # Remap the frame for fisheye correction
            frame = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR)

            # Resize for faster processing (processing size)
            small_frame = cv2.resize(frame, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)

            # Flip the frame vertically
            small_frame = cv2.flip(small_frame, 0)
            # Convert the frame to RGB for MediaPipe processing
            rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            # Process the frame using MediaPipe
            results = face_detection.process(rgb_frame)

            if results.detections:
                # If MediaPipe detects faces, draw bounding boxes and keypoints
                for detection in results.detections:
                    bboxC = detection.location_data.relative_bounding_box
                    ih, iw, _ = small_frame.shape
                    bbox = int(bboxC.xmin * iw), int(bboxC.ymin * ih), \
                        int(bboxC.width * iw), int(bboxC.height * ih)

                    # Draw the bounding box and confidence
                    cv2.rectangle(small_frame, bbox, (0, 255, 0), 2)
                    confidence = int(detection.score[0] * 100)
                    cv2.putText(small_frame, f'{confidence}%', (bbox[0], bbox[1] - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            else:
                # If no face is detected by MediaPipe, use Haar cascade as backup
                gray_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)
                faces = haar_cascade.detectMultiScale(gray_frame, scaleFactor=1.1, minNeighbors=5)
                for (x, y, w, h) in faces:
                    cv2.rectangle(small_frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                    cv2.putText(small_frame, "Face", (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

            # Send the frame to the virtual camera
            cam.send(small_frame)

            # Wait for the next frame
            cam.sleep_until_next_frame()

            # Log processing time for the frame
            print(f"Frame processing time: {time.time() - time_start:.3f}s")

# Release the video capture
cap.release()
