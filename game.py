import random
import time
import gymnasium as gym
import numpy as np
from gymnasium import spaces


class CatchBombEnv(gym.Env):

    def __init__(self):
        self.max_seconds = 60
        self.target_score = 100
        self.action_space = spaces.Discrete(3)
        #paddle x/y, apple x/y , bomb x/y , current score , time left
        lowest_values = np.array([0,0,0,0,0,-500,0],dtype=np.float32)
        highest_values = np.array([10, 10, 10, 10, 10, 500, 60], dtype=np.float32)
        self.observation_space = spaces.Box(
            low=lowest_values,
            high=highest_values,
            dtype=np.float32
        )

    def reset(self, seed=None, options=None):

        super().reset(seed=seed)

        self.paddle_x = 5
        self.apple_y = 10
        self.bomb_y = 10
        self.apple_x = random.randint(0, 10)
        self.bomb_x = random.randint(0, 10)
        self.current_score = 0
        self.start_time = time.time()
        time_left = self.max_seconds


        observation = np.array([
            self.paddle_x,
            self.apple_x,
            self.apple_y,
            self.bomb_x,
            self.bomb_y,
            self.current_score,
            time_left
        ], dtype=np.float32)

        return observation, {}

    def step(self, action):
        # 0 -> move left, 1 -> stay still, 2-> move right
        if (action == 0):

            if (self.paddle_x <= 0):
                self.paddle_x = 0
            else:
                self.paddle_x -= 1

        elif (action == 2):
            if (self.paddle_x >= 10):
                self.paddle_x = 10
            else:
                self.paddle_x += 1            
        else:
            self.paddle_x = self.paddle_x

        # gravity
        self.apple_y -= 1
        self.bomb_y -= 1

        terminated = False
        truncated = False
        reward = 0
        

        if self.apple_y == 0:
            if self.apple_x == self.paddle_x:
                reward += 10
                self.current_score += 10
            else:

                reward -= 5
                

            self.apple_y = 10
            self.apple_x = random.randint(0, 10)


        if self.bomb_y == 0:
            if self.paddle_x == self.bomb_x:

                reward -= 15
                terminated = True
            else:

                reward += 10
                

            self.bomb_y = 10
            self.bomb_x = random.randint(0, 10)    


        elapsed_time = time.time() - self.start_time
        time_left = self.max_seconds -elapsed_time
        if time_left<0:
            time_left = 0        

        if self.current_score >= self.target_score:
            terminated = True
            reward += 100 


        elapsed_time = time.time() - self.start_time
        time_left = self.max_seconds - elapsed_time
        

        if time_left <= 0:
            time_left = 0
            truncated = True

        observation = np.array([
            self.paddle_x,
            self.apple_x,
            self.apple_y,
            self.bomb_x,
            self.bomb_y,
            self.current_score,
            time_left
        ], dtype=np.float32)

        info = {}
        return observation,reward,terminated,truncated,info

# 1. Create the game universe you just built
env = CatchBombEnv()

# 2. Press the "New Game" button
obs, info = env.reset()
terminated = False
truncated = False

print("Starting the Stress Test...")

# 3. The Game Loop
while not (terminated or truncated):
    
    # The "Toddler" picks a random button (0, 1, or 2)
    random_action = env.action_space.sample()
    
    # The game steps forward one tick
    obs, reward, terminated, truncated, info = env.step(random_action)
    
    # Let's print the Box to see what is happening!
    # obs[5] is the Score, obs[6] is the Time Left
    print(f"Action: {random_action} | Score: {obs[5]} | Time Left: {obs[6]:.1f}")

if terminated:
    print("Game Over! The target was reached, or a bomb was caught.")
if truncated:
    print("Time's Up! The 60 seconds ran out.")