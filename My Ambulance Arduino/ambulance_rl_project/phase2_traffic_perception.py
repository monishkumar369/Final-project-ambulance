import cv2
import numpy as np
from ultralytics import YOLO

# -----------------------------
# LOAD YOLO MODEL
# -----------------------------
model = YOLO("yolov8n.pt")

# -----------------------------
# CAMERA CALIBRATION VALUES
# -----------------------------
STOP_LINE_Y = 420          # y-coordinate of stop line (adjust once)
METERS_PER_PIXEL = 0.05   # pixel-to-meter scale (approx)

# -----------------------------
# MAIN FUNCTION: IMAGE → TRAFFIC STATE
# -----------------------------
def get_traffic_state(frame):
    """
    Input  : frame (camera image)
    Output : annotated frame, traffic_state dictionary
    """

    # Run YOLO detection
    results = model(frame, conf=0.4, classes=[2, 3, 5, 7])  
    # classes: car, motorcycle, bus, truck

    vehicle_count = 0
    total_vehicle_area = 0
    max_queue_pixels = 0

    h, w, _ = frame.shape
    road_area = h * w

    for r in results:
        for box in r.boxes:
            vehicle_count += 1

            # Bounding box coordinates
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # -----------------------------
            # VEHICLE AREA (for occupancy)
            # -----------------------------
            box_area = (x2 - x1) * (y2 - y1)
            total_vehicle_area += box_area

            # -----------------------------
            # QUEUE LENGTH CALCULATION
            # -----------------------------
            bottom_y = y2
            distance_pixels = STOP_LINE_Y - bottom_y

            if distance_pixels > max_queue_pixels:
                max_queue_pixels = distance_pixels

            # -----------------------------
            # DRAW BOUNDING BOX
            # -----------------------------
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    # Convert pixels to meters
    queue_length = max_queue_pixels * METERS_PER_PIXEL

    # Lane occupancy (0 to 1)
    lane_occupancy = total_vehicle_area / road_area if road_area > 0 else 0

    # -----------------------------
    # DRAW STOP LINE
    # -----------------------------
    cv2.line(frame, (0, STOP_LINE_Y), (w, STOP_LINE_Y), (0, 0, 255), 2)

    traffic_state = {
        "vehicle_count": vehicle_count,
        "queue_length": round(queue_length, 2),
        "lane_occupancy": round(lane_occupancy, 2)
    }

    return frame, traffic_state