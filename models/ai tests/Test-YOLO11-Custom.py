import os
import cv2
from ultralytics import YOLO

model_path = "models/util/yolo-sgd-200-epoch.pt"
confidence_threshold = 0.5  # Set the confidence threshold

# Ensure the model file exists
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model file '{model_path}' not found!")

# Load the YOLO model
model = YOLO(model_path)

# Initialize webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Cannot access the webcam")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Cannot read from the webcam")
        break

    # Perform inference
    results = model(frame, max_det=2,)

    # Initialize face index
    face_index = 1

    # Extract detections (YOLO outputs results differently)
    for result in results:  # Iterate through each result (1 frame in this case)
        boxes = result.boxes  # Get the detected boxes

        for box in boxes:
            # Extract bounding box coordinates, confidence, and class ID
            x1, y1, x2, y2 = box.xyxy[0]  # Bounding box
            conf = box.conf[0]  # Confidence score
            cls = int(box.cls[0])  # Class ID

            # Apply confidence threshold
            if conf < confidence_threshold:
                continue

            # Only label faces
            if model.names[cls].lower() == "face":  # Check if the class is 'face'
                label = f"Face {face_index}"  # Assign index to each face
                face_index += 1
            else:
                label = f"{model.names[cls]} {conf:.2f}"

            # Draw the bounding box and label on the frame
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            cv2.putText(frame, label, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # Display the frame
    cv2.imshow("Custom YOLO Detection with Face Indices", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
