import cv2
import numpy as np
import time
from stable_baselines3 import PPO

from phase2_traffic_perception import get_traffic_state
from phase3_state_builder import build_state_vector

# -------------------------------------
# LOAD TRAINED PPO MODEL
# -------------------------------------
model = PPO.load("ppo_ambulance_signal")
MIN_GREEN_TIME = 10   # seconds (once green, stay green)
MIN_RED_TIME   = 5    # seconds (once red, stay red)

last_switch_time = time.time()
# -------------------------------------
# AMBULANCE PARAMETERS
# -------------------------------------
ambulance_speed = 18.5      # m/s
ambulance_distance = 120.0  # meters

# -------------------------------------
# SIGNAL STATE
# -------------------------------------
RED = 0
GREEN = 1
signal_state = RED

green_end_time = 0  # timestamp when green should end

# -------------------------------------
# CAMERA
# -------------------------------------
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # ================================
    # PHASE 2: TRAFFIC PERCEPTION
    # ================================
    frame, traffic_state = get_traffic_state(frame)

    # ================================
    # PHASE 3: BUILD STATE VECTOR
    # ================================
    state_vector = build_state_vector(
        traffic_state,
        ambulance_speed,
        ambulance_distance,
        signal_state,
        max(0, int(green_end_time - time.time()))
    )
    state_vector = np.expand_dims(state_vector, axis=0)

    # ================================
    # PPO INFERENCE (NORMALIZED)
    # ================================
    action, _ = model.predict(state_vector, deterministic=True)

    # Clip safety
    action = np.clip(action, -1.0, 1.0)

    # Map to real-world values
    a0, a1 = action[0]
    trigger_distance = 20 + (a0 + 1) * 0.5 * (150 - 20)
    green_duration   = 5 + (a1 + 1) * 0.5 * (30 - 5)
    
    if traffic_state["vehicle_count"] == 0:
        trigger_distance = 0.0
        green_duration = 0.0
    else:
        trigger_distance = trigger_distance
        green_duration = green_duration

    # ================================
    # SIGNAL DECISION (PPO‑DRIVEN)
    # ================================
    current_time = time.time()

    # -------------------------------
    # STATE MACHINE (CORRECT)
    # -------------------------------
    if signal_state == RED:

        # ✅ Only allow RED → GREEN ONCE
        if (
            traffic_state["vehicle_count"] > 0 and
            ambulance_distance <= trigger_distance
        ):
            signal_state = GREEN
            green_end_time = current_time + green_duration   # SET ONCE
            print("✅ GREEN STARTED")

    elif signal_state == GREEN:

        # ✅ Stay GREEN until green_end_time
        if current_time >= green_end_time:
            signal_state = RED
            print("🔴 GREEN ENDED → RED")
    # ================================
    # AMBULANCE MOVEMENT (SIMULATED)
    # ================================
    ambulance_distance -= ambulance_speed * 0.5
    if ambulance_distance <= 0:
        ambulance_distance = 120.0
        signal_state = RED

    # ================================
    # DASHBOARD
    # ================================
    dashboard = np.zeros((420, 520, 3), dtype=np.uint8)

    cv2.putText(dashboard, "LIVE PPO SIGNAL CONTROL",
                (30, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0,255,255), 2)

    cv2.putText(dashboard, f"Vehicles       : {traffic_state['vehicle_count']}",
                (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    cv2.putText(dashboard, f"Queue Length   : {traffic_state['queue_length']:.2f} m",
                (20, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    cv2.putText(dashboard, f"Lane Occupancy : {traffic_state['lane_occupancy']:.2f}",
                (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    cv2.putText(dashboard, f"Trigger Dist   : {trigger_distance:.1f} m",
                (20, 200), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)

    cv2.putText(dashboard, f"Green Duration : {green_duration:.1f} s",
                (20, 235), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)

    

    cv2.imshow("Traffic Camera", frame)
    cv2.imshow("PPO Control Dashboard", dashboard)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()