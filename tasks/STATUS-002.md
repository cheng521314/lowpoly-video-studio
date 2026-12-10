# TASK-002 舞台模板 v1 回执

## 步骤 0 · Quaternius 重试

访问作者镜像 https://quaternius.itch.io/，其主页链接中未找到同名 Ultimate Animated Character Pack。检查对应包名的 ultimate-animated-character-pack、ultimate-animated-character 和 ultimate-animated-characters 页面，均返回 HTTP 404。按步骤 0 跳过，未下载或解压，因此无文件统计。

## CP1 · KayKit 资产盘点

首次 git pull --ff-only 返回 Failed to connect to github.com:443 after 21150 ms。原命令重试成功，main 从 a5d8e81 快进至 bb12350。

运行 Python pathlib.rglob 逐项递归盘点 KayKit Adventurers Free 2.0，将路径、扩展名和字节数写入 stage/ASSET-INVENTORY.md。读取 8 个 GLB 的 JSON 数据块，确认 6 个角色本体均有 1 个蒙皮且无内嵌动画，另有独立 General 和 MovementBasic 动画文件，分别含 15 和 11 段。
清单记录 250 个文件。

## CP2 · 舞台模板与预览

CP1 提交 c2ffbc8 已推送。构建命令如下。

```powershell
& 'D:\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 --python stage/build_stage_v1.py
```

主角选用 KayKit Free 2.0 的 Characters/gltf/Barbarian.glb，其文件名在带骨骼角色中排第一。变体为同目录的 Knight.glb。Blender 的 glTF 导入保留两者的蒙皮，并从独立 Animations/gltf/Rig_Medium/Rig_Medium_MovementBasic.glb 读取 Walking_A。两套角色均与动作源匹配 23 根骨骼，已绑定 Walking_A 动作槽，片段范围 0–25.600 帧。日志确认 GPU 为 NVIDIA GeForce RTX 5060 Ti。

首轮检查发现导入时生成的骨骼控制形状进入画面，调整构建脚本以保留其原有的隐藏链接后重新渲染。边界检查调用时，Blender 启动设置自动加载了现有插件并在退出报告 unregister_class 警告。构建与渲染使用 --factory-startup，且未调用插件功能。最终画面经目视检查，主角和变体全身可见。

| 预览 | 构图 | EEVEE 渲染并写入 PNG 耗时 |
| --- | --- | ---: |
| renders/task002-a-front.png | Barbarian 全身正面 | 0.436 秒 |
| renders/task002-b-variant.png | Knight 同机位全身正面 | 0.272 秒 |
| renders/task002-c-scene.png | Barbarian 与 Kenney Nature 的橡树、栅栏、小石块全景 | 0.257 秒 |

三张图均为 540×960。工程已保存到 stage/stage-v1.blend。本次 git check-ignore stage/stage-v1.blend 未命中规则（退出码 1）。按 CP2 文件清单逐项暂存，工程仅留在本地。

## CP3 · 24 帧动画测速

CP2 提交 0899578 已推送。重新打开 stage/stage-v1.blend，核实 EEVEE、540×960、24 fps 和主角 Walking_A 动作槽，比较第 1 和第 12 帧确认骨骼姿态发生变化。命令如下，输出目录由 PowerShell 在本机临时目录创建。

```powershell
$task002Frames=New-Item -ItemType Directory (Join-Path ([IO.Path]::GetTempPath()) ('task002-frames-'+[guid]::NewGuid().ToString('N')))
& 'D:\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup stage/stage-v1.blend --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; a=bpy.data.collections['Barbarian']; rig=next(o for o in a.objects if o.type=='ARMATURE'); assert rig.animation_data.action.name=='Walking_A'; assert (s.render.engine,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.fps)==('BLENDER_EEVEE',540,960,100,24); s.frame_set(1); p1=[b.matrix.copy() for b in rig.pose.bones]; s.frame_set(12); assert any(b.matrix!=m for b,m in zip(rig.pose.bones,p1)); print('Verified Walking_A pose changes at frames 1 and 12',flush=True)" -o "$($task002Frames.FullName)/frame_####" -s 1 -e 24 -a
```

Blender 日志确认渲染第 1–24 帧，每帧 64 样本。本次生成 24 张 PNG，共 13,146,487 字节，输出到 C:\Users\大哥成\AppData\Local\Temp\task002-frames-fc68397be12349b59898751622e966e6。计数后已清理 24 张临时图。沙箱环境临时目录与本机不同，清理使用本次日志中的本机路径。

| 指标 | 时间 |
| --- | ---: |
| 540×960 连续 24 帧总耗时，含启动、载入及写盘 | 8.149 秒 |
| 540×960 平均帧耗时 | 0.340 秒 |
| 1080×1920 按像素面积 4 倍推算 | 约 1.358 秒/帧 |
| 60 秒、24 fps、1440 帧推算 | 约 32 分 36 秒 |

结论：本地舞台模板可用，角色和换装变体轮廓清楚，同机位右侧可见少量栅栏边缘。以本场景的 24 帧实测为基准，正式分辨率的 60 秒动画按面积比例粗估约 32 分 36 秒。
