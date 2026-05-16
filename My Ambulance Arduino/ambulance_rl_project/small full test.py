import numpy as np
from stable_baselines3 import PPO

# Load trained PPO model
model = PPO.load("ppo_ambulance_signal")

def map_action_to_real_values(action):
    TRIGGER_MIN, TRIGGER_MAX = 20.0, 150.0
    GREEN_MIN, GREEN_MAX = 5.0, 30.0
    
    a0, a1 = action[0]

    trigger_distance = TRIGGER_MIN + (a0 + 1) * 0.5 * (TRIGGER_MAX - TRIGGER_MIN)
    green_duration = GREEN_MIN + (a1 + 1) * 0.5 * (GREEN_MAX - GREEN_MIN)

    return trigger_distance, green_duration

def test_state(vehicle_count, queue_length, lane_occupancy):
    state = np.array([
        18.5 / 30.0,          # ambulance speed
        100.0 / 200.0,        # ambulance distance
        vehicle_count / 30.0,
        queue_length / 60.0,
        lane_occupancy,
        0.0,                  # signal RED
        0.0                   # time remaining
    ], dtype=np.float32).reshape(1, -1)

    action, _ = model.predict(state, deterministic=True)
    
    trigger_distance, green_duration = map_action_to_real_values(action)

    print(f"""
Traffic State
------------
Vehicles       : {vehicle_count}
Queue Length   : {queue_length}
Lane Occupancy : {lane_occupancy}

PPO Output
----------
Raw Action     : {action}
Trigger Dist   : {trigger_distance:.2f} m
Green Duration : {green_duration:.2f} s
""")

# ✅ Test distinct regimes
test_state(1, 5, 0.1)     # LOW traffic
test_state(6, 20, 0.4)    # MEDIUM traffic
test_state(18, 45, 0.8)   # HIGH traffic