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

## CP2b 修正

由 74a9028 快进至 6a5ccd7，按 FIX-CP2.md 修正 build_ep001.py。使用下列命令输出九张 540×960 EEVEE 预览，随后单独以 `-- S3` 复核并更新 S3。已逐张检查并通过 PNG 文件头核实尺寸。

```powershell
& 'D:/Blender Foundation/Blender 5.2/blender.exe' -b --factory-startup --python-exit-code 1 --python episodes/ep001-castle-stairs/build_ep001.py
```

1. **楼梯与平台（S1、S6）**。改为 27 个扇形踏步和 1 个顶部平台，相邻踏步转角 20°，首末中心线跨 540°，共 1.5 圈。顶部平台厚 0.075 Blender 单位，半径缩至 2.02。S1 和 S6 均可见骑士双脚；S6 可同时看到两段明显的螺旋弧和底部倒地者。S6 骑士占画面高度 13.9%，倒地者占 7.7%。
2. **石材配色（全镜）**。提取 Castle Kit 墙体的面积加权主色样（sRGB 202、132、92），去饱和后用同一石灰色着色墙、拱门、中柱、台阶和平台。地面使用同色系深灰石板和深色板缝。
3. **井内机位（S1）**。相机在井内低位沿楼梯弧线仰看骑士，原低景近推改为镜头缓推。第 95／189 帧人物占比 32.4%；第 189 帧占 33.9%，归一化横向范围 0.283–0.565、纵向 0.564–0.903，四周留边。
4. **上楼与相遇（S2、S2b）**。拉远抬高跟拍，中段帧可辨至少四级踏面及连续弧线，野蛮人占 35.2%。保持标定步速 0.3902 Blender 单位／秒，路径从约第 20 级上行至约第 27 级；最后三分之一移镜将守军纳入画面。新增 s2b.png 为第 182／222 帧，野蛮人占 32.2%，上方骑士占 34.3%，两人面向对方。
5. **双人侧面机制（S3、S4）**。两镜统一用同一段楼梯，骑士在上、野蛮人在下。S3 从中段附近一个 Use_Item 循环窗口选取右手抬升幅度最高的第 94／185 帧，骑士右臂及剑身向外侧打开，人物占比分别为骑士 42.9%、野蛮人 40.3%。S4 于第 87／174 帧加大野蛮人侧倾，右手剑尖约束到柱面，同帧实测接触点偏差小于 0.001 Blender 单位。骑士占 44.9%，野蛮人占 39.9%。两镜野蛮人的部分下肢被前景台阶自然遮住。
6. **异常台阶与跌倒（S5、S5a）**。常规级差为 0.170，三处相邻异常级差改为 0.410、0.055、0.390，其中两处跳高分别是常规级差的 2.41 和 2.29 倍。首 24 帧只显示台阶，新增 s5a.png 为第 12／237 帧，人物占比 0%。第 25 帧切到人物。从站姿开始播放完整 Death_A 源范围 0.00–19.20，映射到本镜第 111–153 帧。s5.png 为第 119／237 帧，野蛮人处在跌倒前半段，占 37.2%。
7. **逆时针楼梯（S7）**。拉远并抬高机位，Ranger 左手剑可见，与十级以上逆时针台阶弧线同框。第 95／189 帧人物占比 18.0%。

顺时针、异常、逆时针三套楼梯通过 render 网格 QA，均无错误。每套 29 个封闭构件的法线方向、面面积和流形边均通过检查。扇形台阶采用纯色材质，QA 的无 UV 提示适用于这些无贴图构件。七句旁白总长仍为 55.760 秒，沿用已验收的动画对照。

**等待验收。** 本轮停在 CP2b，CP3 未执行。

## CP3 全量渲染与成片核验

git pull --ff-only 确认 main 已是 1380008。收到 Orion 通过 CP2b 的通知后直接调用已验收的 build_ep001.py 的 shot_scene 生成各镜。沿用原镜头构图、机位、动作、旁白及字幕原文。正式输出为 1080×1920、24 fps、EEVEE，使用 NVIDIA GeForce RTX 5060 Ti。

```powershell
& 'D:/Blender Foundation/Blender 5.2/blender.exe' -b --factory-startup --python-exit-code 1 --python __pycache__/ep001-cp3-render.py *> episodes/ep001-castle-stairs/render_full/render.log
python -u __pycache__/ep001-cp3-compose.py
python -u __pycache__/ep001-cp3-verify.py
```

| 镜头 | 帧数 | Blender 渲染与写盘 |
| --- | ---: | ---: |
| S1 | 189 | 115.137 秒 |
| S2 | 222 | 146.532 秒 |
| S3 | 185 | 122.847 秒 |
| S4 | 174 | 120.774 秒 |
| S5 | 237 | 159.712 秒 |
| S6 | 189 | 124.246 秒 |
| S7 | 189 | 121.310 秒 |

实际生成 1,385 张 PNG，逐张核验为 1080×1920。全量渲染含镜头构建耗时 **918.054 秒（15 分 18.054 秒）**。帧序列留在 episodes/ep001-castle-stairs/render_full/S1 至 S7。画面序列先按镜头和帧号生成无损画面中间文件，再调用仓库 tools/compose.py，将 timing.json 对应的七句 WAV 按顺序以 0.250 秒间隔拼接，烧录 script.md 原文的逐字字幕。无损拼接实测 14.567 秒，字幕合成编码 9.185 秒。中间画面 MP4 已清理。

### 成片

- 本地完整路径：E:/aiWork/火柴人视频制作/lowpoly-video-studio/renders/local/ep001-final.mp4。
- ffprobe 核实为 H.264 视频与 AAC 旁白双流，1080×1920、24 fps、1,385 帧，容器时长 **57.708333 秒**，9,283,296 字节。核验数据留在 render_full/final-ffprobe.json。
- 含停顿的旁白轨为 57.260 秒，按画面时长在片尾补约 0.448 秒静音。逐镜向上取整与固定句间停顿形成累计不足 0.174 秒的句首与切镜差，S7 处最大为 0.173 秒。七句尾段与原 WAV 的波形相关系数均不低于 0.9987，未发生旁白截断。
- 本集未加 BGM。

### 四张成片核验帧

| 文件 | 成片时间 | 核验内容 |
| --- | ---: | --- |
| preview/final1.png | 7.500 秒 | S1 顶部骑士和烧录的双行字幕 |
| preview/final2.png | 16.958 秒 | S2 相遇末段，处于句间，近处骑士局部遮住野蛮人 |
| preview/final3.png | 37.000 秒 | S5 异常台阶与跌倒段，字幕逐字累积到第二行 |
| preview/final4.png | 57.500 秒 | S7 逆时针楼梯与左手剑，处于片尾静音 |

四张均直接从成片抽取并目视检查，全部为 1080×1920。CP3 完成，回传四张成片帧与本回执，成片和全量序列留本地。
