# TASK-003 15 秒动态测试片回执

## CP1 · 画面修正与镜头 1

首次 git pull --ff-only 报 Recv failure: Connection was reset，原命令重试后从 796f40b 快进到 068e7eb。

```powershell
& 'D:\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 --python stage/build_testclip.py
```

在舞台 v1 的 glTF 导入和灯光函数基础上新增 stage/build_testclip.py。使用 Standard 视图变换、草绿色地面、浅天蓝世界背景和三点布光。布置 14 件 Kenney Nature 道具，包括两棵橡树、四段栅栏、石块及草花。道具按网格最低点对齐地面，渲染可见接触阴影。

骑士使用 Walking_A 与从左向右的根部位移，相机沿同方向轻跟。首轮采样脚底低于地面 0.0209–0.0903 个 Blender 单位。逐帧修正根节点高度后，三个验收帧脚底最低点均为地面高度。用变形网格顶点投影测量人物高度。

| 帧 | 画面高度占比 | 脚底最低点 Z | PNG |
| --- | ---: | ---: | --- |
| 1 | 52.94% | 0.0000 | renders/task003-s1-a.png |
| 60 | 52.04% | 0.0000 | renders/task003-s1-b.png |
| 119 | 50.83% | 0.0000 | renders/task003-s1-c.png |

已目视核对三帧，均符合 45–55% 全景比例。天空和草地色彩清晰，右端帧骑士仍完整留在画面内。

## CP2 · 三镜头成片

CP1 提交 1a815e7 已推送。三个镜头共用草地场景，同一时间轴在第 1、121、241 帧由时间轴标记切换相机。角色网格按镜头启闭渲染可见性。第三镜通过正交相机画幅从 3.32 收到 2.38，使用缓入缓出的关键帧。

```powershell
& 'D:\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 --python stage/build_testclip.py -- --clip
```

| 镜头 | 角色与动画 | 人物高度实测 |
| --- | --- | --- |
| 1 · 0–5 秒 | 骑士 Walking_A，逐帧校正脚底高度，根部横移，相机轻跟 | 第 1、25、60、97、119 帧分别为 52.94%、52.67%、52.04%、52.04%、50.83% |
| 2 · 5–10 秒 | 野蛮人 Jump_Full_Short，固定相机 | 第 121、145、217、240 帧分别为 73.98%、73.40%、75.73%、67.41%，末帧屈膝低于中景区间 |
| 3 · 10–15 秒 | 骑士 Throw，正交画幅缓慢收紧 | 第 241、265、337、360 帧分别为 75.72%、70.59%、99.53%、93.50%，投掷姿势和收势使人物高度变化 |

Blender 5.2.0 LTS 使用 RTX 5060 Ti 和 EEVEE 渲染并直接编码 H.264 MP4。日志从 Video append frame 1 到 Video append frame 360，渲染加编码总耗时 73.041 秒，平均 0.203 秒/帧。ffprobe 解码确认 540×960、24fps、360 帧、15.000 秒。MP4 为 2,517,985 字节，完整路径为 E:\aiWork\火柴人视频制作\lowpoly-video-studio\renders\local\testclip-15s.mp4。git check-ignore 已确认该 MP4 被忽略。

从成片用本机 FFmpeg 按 1、4、6、9、11、14 秒分别抽取 renders/task003-kf1.png 至 renders/task003-kf6.png，已目视检查六张图。

自评：三镜动作区分清晰，跳跃的蹬地与腾空姿态可辨，重复动作有测试片的循环感。走路段已校正脚底高度，使用原地步态叠加匀速横移，支撑脚仍有轻微水平滑步。第三镜缩幅连续，末段外侧手部和脚尖会触及或超出画面边缘。
