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
