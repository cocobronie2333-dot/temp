graph TD
    Start((开始训练)) --> Init[1. 初始化 Q-Table 为全 0<br/>设置超参数 Alpha, Gamma, Epsilon]
    
    Init --> EpisodeLoop{Episode 循环<br/>1 到 2000}
    
    subgraph "单轮训练 (Episode)"
    EpisodeLoop --> Reset[重置环境<br/>获取初始状态 S]
    Reset --> StepLoop{Step 循环<br/>最多 100 步}
    
    subgraph "单步交互 (Step)"
    StepLoop --> Strategy{Epsilon-Greedy 策略}
    Strategy -- 概率 Epsilon --> Explore[随机选择动作 A]
    Strategy -- 概率 1-Epsilon --> Exploit[选择当前最优动作<br/>A = argmax Q(S, :)]
    
    Explore --> EnvStep[执行动作 env.step]
    Exploit --> EnvStep
    
    EnvStep --> Feedback[获得反馈:<br/>新状态 S', 奖励 R, 是否结束 Done]
    
    Feedback --> Update[更新价值函数 Q-Table:<br/>使用 Q-Learning 更新公式]
    Update --> StateUpdate[更新当前状态: S = S']
    end
    
    StateUpdate --> IsDone{是否结束?}
    IsDone -- 否 --> StepLoop
    IsDone -- 是 --> EpsilonDecay[衰减探索率 Epsilon]
    end
    
    EpsilonDecay --> AllEpisodes{所有轮次<br/>是否完成?}
    AllEpisodes -- 否 --> EpisodeLoop
    AllEpisodes -- 是 --> End((训练结束<br/>输出最终 Q-Table))

    style Update fill:#f96,stroke:#333,stroke-width:2px
    style Strategy fill:#bbf,stroke:#333,stroke-width:2px