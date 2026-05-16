import cv2
import numpy as np
from phase2_traffic_perception import get_traffic_state
from phase3_state_builder import build_state_vector

# -----------------------------
# AMBULANCE DATA
# -----------------------------
ambulance_speed = 18.5     # m/s
ambulance_distance = 120  # meters

# -----------------------------
# SIGNAL STATE
# -----------------------------
signal_state = 0          # 0 = RED, 1 = GREEN
time_remaining = 30       # seconds

# -----------------------------
# CAMERA
# -----------------------------
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # -------- PHASE 2 --------
    frame, traffic_state = get_traffic_state(frame)

    # -------- PHASE 3 --------
    state_vector = build_state_vector(
        traffic_state,
        ambulance_speed,
        ambulance_distance,
        signal_state,
        time_remaining
    )

    # =============================
    # WINDOW 1: TRAFFIC CAMERA
    # =============================
    cv2.imshow("Traffic Camera", frame)

    # =============================
    # WINDOW 2: SYSTEM DASHBOARD
    # =============================
    dashboard = np.zeros((400, 500, 3), dtype=np.uint8)

    cv2.putText(dashboard, "SYSTEM STATE DASHBOARD",
                (40, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    # Traffic data
    cv2.putText(dashboard, f"Vehicles       : {traffic_state['vehicle_count']}",
                (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.putText(dashboard, f"Queue Length   : {traffic_state['queue_length']} m",
                (20, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.putText(dashboard, f"Lane Occupancy : {traffic_state['lane_occupancy']}",
                (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    # State vector
    labels = [
        "Amb Speed",
        "Amb Distance",
        "Veh Count",
        "Queue Length",
        "Lane Occupancy",
        "Signal State",
        "Time Remaining"
    ]

    y = 200
    for i, label in enumerate(labels):
        cv2.putText(
            dashboard,
            f"{label:<15}: {round(state_vector[i], 2)}",
            (20, y + i * 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

    cv2.imshow("System State Dashboard", dashboard)

    # Exit on ESC
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()