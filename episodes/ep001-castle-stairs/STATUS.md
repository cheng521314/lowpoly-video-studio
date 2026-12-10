# EP01 执行回执

## CP1 · 配音与动画对照

仓库由 1fdd7d9 快进到 b36212b，已读取 AGENTS.md、EP-TEMPLATE.md、本集 TASK.md、script.md、episode.json 和 NARRATION-TTS.md。

执行命令为 `& 'D:/venvs/qwen3-tts/Scripts/python.exe' -u __pycache__/ep001-voice.py`。逐句读取 script.md 定稿，使用指定 Qwen3-TTS 1.7B Base、RTX 5060 Ti、固定参考 WAV 和完整 PROMPT_TEXT.txt。七句使用同一次创建的提示，语言为 Chinese。进程提示 flash-attn 未安装、SoX 不在 PATH，模型仍正常加载，耗时 2.994 秒。

### 本地 GLB 片段盘点

直接读取两份 GLB 的 JSON 块和 animations 记录。

- Rig_Medium_General.glb（15 段）· Death_A、Death_A_Pose、Death_B、Death_B_Pose、Hit_A、Hit_B、Idle_A、Idle_B、Interact、PickUp、Spawn_Air、Spawn_Ground、T-Pose、Throw、Use_Item。
- Rig_Medium_MovementBasic.glb（11 段）· Jump_Full_Long、Jump_Full_Short、Jump_Idle、Jump_Land、Jump_Start、Running_A、Running_B、T-Pose、Walking_A、Walking_B、Walking_C。

| 本集动作 | 使用片段 | 对应与替代 |
| --- | --- | --- |
| S1、S2 守军、S6 守军、S7 左手剑手待机 | Idle_A | General，待机 |
| S2 野蛮人上行 | Walking_A | MovementBasic，步行，构建时标定步速 |
| S3 单手挥剑 | Use_Item | General，替代。两份 GLB 无单手剑攻击专用片段，用单手用物动作持剑演示 |
| S4 举剑受中柱阻碍 | Idle_A | General，使用任务允许的待机摆位，配合身体侧倾和持剑朝向 |
| S5 踩空跌倒 | Death_A | General，替代。使用倒地过程表现失足 |
| S6 野蛮人倒地 | Death_A_Pose | General，倒地定格 |

以上四个替代或摆位片段名已填入 episode.json，覆盖原占位符。

### 七句配音实测

文件位于 episodes/ep001-castle-stairs/voice/，WAV 为 24 kHz，已回读采样数与采样率核对 timing.json。逐句使用 script.md 原文。下表为实测，并将实测时长加 0.250 秒后换算为 24 fps、向上取整，以保存末尾旁白和停顿。

| 镜头 | WAV | 实测时长 | 合成耗时 | 计划帧数 |
| --- | --- | ---: | ---: | ---: |
| S1 | line01.wav | 7.600 秒 | 19.721 秒 | 189 |
| S2 | line02.wav | 8.960 秒 | 22.455 秒 | 222 |
| S3 | line03.wav | 7.440 秒 | 18.590 秒 | 185 |
| S4 | line04.wav | 6.960 秒 | 17.165 秒 | 174 |
| S5 | line05.wav | 9.600 秒 | 23.650 秒 | 237 |
| S6 | line06.wav | 7.600 秒 | 19.350 秒 | 189 |
| S7 | line07.wav | 7.600 秒 | 18.736 秒 | 189 |

旁白总长 55.760 秒，逐镜向上取整后共 1,385 帧（约 57.708 秒）。WAV 原件留在本机，版本库提交 timing.json。
