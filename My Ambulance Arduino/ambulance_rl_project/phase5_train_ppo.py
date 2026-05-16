from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from phase4_rl_environment import AmbulanceTrafficEnv

# -----------------------------
# ENVIRONMENT
# -----------------------------
env = DummyVecEnv([lambda: AmbulanceTrafficEnv()])

# -----------------------------
# PPO MODEL
# -----------------------------
model = PPO(
    policy="MlpPolicy",
    env=env,
    learning_rate=0.0003,
    n_steps=2048,
    batch_size=64,
    n_epochs=10,
    gamma=0.99,
    gae_lambda=0.95,
    clip_range=0.2,
    ent_coef=0.01,
    seed=42,
    verbose=1
)

# -----------------------------
# TRAIN PPO
# -----------------------------
print("🚦 PPO Training Started...")
model.learn(total_timesteps=600_000)
print("✅ PPO Training Completed")

# -----------------------------
# SAVE MODEL
# -----------------------------
model.save("ppo_ambulance_signal")
print("💾 Model saved as ppo_ambulance_signal.zip")