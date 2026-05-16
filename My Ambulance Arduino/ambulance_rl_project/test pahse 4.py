from phase4_rl_environment import AmbulanceTrafficEnv

env = AmbulanceTrafficEnv()
state = env.reset()
print("Initial State:", state)

action = env.action_space.sample()
next_state, reward, done, _ = env.step(action)

print("Next State:", next_state)
print("Reward:", reward)