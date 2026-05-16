import numpy as np

# -----------------------------
# NORMALIZATION CONSTANTS
# -----------------------------
MAX_SPEED = 30.0        # m/s
MAX_DISTANCE = 200.0   # meters
MAX_VEHICLES = 30
MAX_QUEUE = 60.0       # meters
MAX_TIME = 60.0        # seconds


def build_state_vector(
    traffic_state,
    ambulance_speed,
    ambulance_distance,
    signal_state,
    time_remaining
):
    """
    Builds the final normalized state vector
    using REAL Phase-2 output.
    """

    state_vector = np.array([
        ambulance_speed / MAX_SPEED,
        ambulance_distance / MAX_DISTANCE,
        traffic_state["vehicle_count"] / MAX_VEHICLES,
        traffic_state["queue_length"] / MAX_QUEUE,
        traffic_state["lane_occupancy"],   # already 0–1
        signal_state,                       # 0 or 1
        time_remaining / MAX_TIME
    ], dtype=np.float32)

    return state_vector