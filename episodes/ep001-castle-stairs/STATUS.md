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

## CP2 · 七镜中段预览

CP1 提交 d3b4695 已推送。构建和渲染命令如下。脚本读取 episode.json 和采样数实测 timing.json，以 EEVEE 渲染 540×960。逐镜从本地 KayKit 与 Castle Kit 导入，程序化生成塔心柱及 14 级石阶。S7 反转螺旋方向，剑绑定到 Ranger 的左手插槽。S5 中段三处异常级差为 0.35、0.08、0.31 Blender 单位，其余常规级差为 0.19。

```powershell
& 'D:/Blender Foundation/Blender 5.2/blender.exe' -b --factory-startup --python-exit-code 1 --python episodes/ep001-castle-stairs/build_ep001.py
```

| 镜头 | 中段帧／计划帧数 | 预览 | 人物高度占画面 |
| --- | ---: | --- | ---: |
| S1 | 95／189 | preview/s1.png | 17.7% |
| S2 | 111／222 | preview/s2.png | 75.0% |
| S3 | 93／185 | preview/s3.png | 75.0% |
| S4 | 87／174 | preview/s4.png | 75.0% |
| S5 | 119／237 | preview/s5.png | 37.5%（横向跌倒姿势） |
| S6 | 95／189 | preview/s6.png | 16.6%（顶部骑士） |
| S7 | 95／189 | preview/s7.png | 75.0% |

S2 从上行途中的台阶起步。Walking_A 一个周期实测 25.600 帧，双脚支撑相合计步幅约 0.4162 Blender 单位，折算上行路径速度约 0.3902 单位／秒，逐帧检查最低点并对齐踏面。S2 中段帧主要呈现上行者，顶部守军在场景中，未入该张关键帧。

S1、S6 优先把螺旋轮廓、柱子和落脚点纳入竖屏，人物占比低于镜头表原目标，留待验收确认。S1 推近终点另作投影检查，骑士占画面高度 18.4%，水平范围约 43.2%–59.8%，未触边。S5 开场取台阶近景，中段给跌倒人物及相邻台阶留出横向空间。S3 采用已报备的 Use_Item 替代动作，持剑朝向外侧。

三套楼梯均使用 blender-asset-qa 的 render 配置检查。首轮发现第一级与第二级台阶底面重叠，调整后发现第一级与中柱底面重叠。错开底面后，顺时针、异常级差和逆时针三套均通过，错误和警告均为零。另核验每套 15 个封闭楼梯部件，未发现非流形边或零面积面。目视检查全部七张 PNG，文件头均为 540×960。

本集无 BGM。当前状态为 **等待验收**。本轮执行到 CP2。
