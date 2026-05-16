import gymnasium as gym
import numpy as np
from gymnasium import spaces


class AmbulanceTrafficEnv(gym.Env):

    def __init__(self):
        super().__init__()

        # -----------------------------
        # STATE SPACE
        # -----------------------------
        self.observation_space = spaces.Box(
            low=0.0,
            high=1.0,
            shape=(7,),
            dtype=np.float32
        )

        # -----------------------------
        # ACTION SPACE (NORMALIZED)
        # -----------------------------
        self.action_space = spaces.Box(
            low=np.array([-1.0, -1.0], dtype=np.float32),
            high=np.array([1.0, 1.0], dtype=np.float32),
            dtype=np.float32
        )

        self.reset()

    # -----------------------------
    # RESET WITH TRAFFIC REGIMES
    # -----------------------------
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)

        self.ambulance_speed = np.random.uniform(10, 25)
        self.ambulance_distance = np.random.uniform(80, 200)

        traffic_mode = np.random.choice(["LOW", "MEDIUM", "HIGH"])

        if traffic_mode == "LOW":
            self.vehicle_count = np.random.randint(0, 4)
            self.queue_length = np.random.uniform(0, 15)
            self.lane_occupancy = np.random.uniform(0.0, 0.3)

        elif traffic_mode == "MEDIUM":
            self.vehicle_count = np.random.randint(4, 10)
            self.queue_length = np.random.uniform(15, 30)
            self.lane_occupancy = np.random.uniform(0.3, 0.6)

        else:
            self.vehicle_count = np.random.randint(10, 25)
            self.queue_length = np.random.uniform(30, 60)
            self.lane_occupancy = np.random.uniform(0.6, 0.9)

        self.signal_state = 0
        self.time_remaining = 30

        return self._get_state(), {}

    # -----------------------------
    # STATE VECTOR
    # -----------------------------
    def _get_state(self):
        return np.array([
            self.ambulance_speed / 30.0,
            self.ambulance_distance / 200.0,
            self.vehicle_count / 30.0,
            self.queue_length / 60.0,
            self.lane_occupancy,
            self.signal_state,
            self.time_remaining / 60.0
        ], dtype=np.float32)

    # -----------------------------
    # ACTION MAPPING
    # -----------------------------
    def _map_action(self, action):
        TRIGGER_MIN, TRIGGER_MAX = 20.0, 150.0
        GREEN_MIN, GREEN_MAX = 5.0, 30.0

        trigger_distance = TRIGGER_MIN + (action[0] + 1) * 0.5 * (TRIGGER_MAX - TRIGGER_MIN)
        green_duration = GREEN_MIN + (action[1] + 1) * 0.5 * (GREEN_MAX - GREEN_MIN)

        return trigger_distance, green_duration

    # -----------------------------
    # STEP WITH TRAFFIC‑AWARE REWARD
    # -----------------------------
    def step(self, action):
        trigger_distance, green_duration = self._map_action(action)

        reward = 0.0
        terminated = False
        truncated = False

        # Ambulance motion
        self.ambulance_distance -= self.ambulance_speed * 0.5
        reward += 1.0  # progress reward

        # SUCCESS
        if self.ambulance_distance <= 0:
            reward += 300.0
            terminated = True

        # --------------------------------
        # TRAFFIC-CONDITIONED REWARD
        # --------------------------------
        if self.vehicle_count < 4:
            reward -= 1.0 * green_duration
            reward -= 0.5 * trigger_distance

        elif self.vehicle_count < 10:
            reward -= 0.5 * abs(green_duration - 15)

        else:
            reward += 0.3 * green_duration

        # REGULARIZATION AGAINST MAX POLICY
        reward -= 0.05 * (green_duration / 30)
        reward -= 0.05 * (trigger_distance / 150)

        reward = float(reward)

        return self._get_state(), reward, terminated, truncated, {}