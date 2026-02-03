import gymnasium as gym
import numpy as np
import random

# --- 1. 环境初始化 ---
# "FrozenLake-v1" 是一个 4x4 的网格世界，目标是从起点走到终点，避开冰洞
env = gym.make("FrozenLake-v1", is_slippery=False, render_mode="ansi")

# --- 2. 价值函数与策略的定义 ---
# 价值函数 (Q-Table): 
# 我们定义一个表格，行代表状态(S)，列代表动作(A)。
# Q[s, a] 表示在状态 s 下执行动作 a 预期的长期累积奖励。
state_size = env.observation_space.n
action_size = env.action_space.n
q_table = np.zeros((state_size, action_size))

# 超参数
learning_rate = 0.8    # 学习率 (Alpha)
gamma = 0.95           # 折扣因子 (Gamma) - 决定对未来奖励的重视程度
epsilon = 1.0          # 探索率 (Epsilon) - 初始完全探索
epsilon_decay = 0.001  # 探索率衰减
min_epsilon = 0.01
episodes = 2000        # 训练轮数

print("开始训练...")

# --- 3. 强化学习运行循环 ---
for episode in range(episodes):
    # 【步骤一：观察状态】 重置环境并获取初始状态
    state, info = env.reset()
    done = False
    
    for step in range(100):
        # 【步骤二：选择动作】 使用 Epsilon-Greedy 策略
        # 策略定义：以 epsilon 的概率随机探索，以 (1-epsilon) 的概率选择 Q 值最大的动作（利用）
        if random.uniform(0, 1) < epsilon:
            action = env.action_space.sample() # 探索
        else:
            action = np.argmax(q_table[state, :]) # 利用

        # 【步骤三：执行与反馈】
        # 执行动作，环境返回：新状态、奖励、是否结束、是否被截断
        next_state, reward, terminated, truncated, info = env.step(action)
        done = terminated or truncated

        # 【步骤四：学习与策略更新】
        # 使用 Q-Learning 更新公式修正 Q 值（价值函数更新）
        # 逻辑：旧值 + 学习率 * (即时奖励 + 折扣后的未来最大期望 - 旧值)
        best_next_action = np.argmax(q_table[next_state, :])
        td_target = reward + gamma * q_table[next_state, best_next_action]
        q_table[state, action] = q_table[state, action] + learning_rate * (td_target - q_table[state, action])

        state = next_state
        if done:
            break
            
    # 逐渐减少随机探索，增加“利用”比例
    epsilon = max(min_epsilon, epsilon - epsilon_decay)

print("训练完成！")

# --- 4. 测试训练结果 ---
print("\n测试训练后的策略:")
state, info = env.reset()
for step in range(10):
    print(env.render())
    action = np.argmax(q_table[state, :]) # 此时完全使用最优策略
    next_state, reward, terminated, truncated, info = env.step(action)
    state = next_state
    if terminated or truncated:
        print(env.render())
        print("成功到达终点！" if reward > 0 else "掉进冰洞了...")
        break