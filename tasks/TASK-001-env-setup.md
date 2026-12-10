# TASK-001 环境自检与资产下载

执行前先读仓库根目录 `AGENTS.md`。回执写到 `tasks/STATUS-001.md`。本任务有 3 个回传点，到点立即 commit + push（格式见 AGENTS.md 第 4 条），不要攒到最后。

## 步骤

1. **环境自检**（结果逐项写进 STATUS）：
   - 操作系统版本
   - Blender 是否已安装、版本号（终端跑 `blender --version`；若命令不在 PATH，找常见安装路径再试）
   - 显卡型号与显存（确认是否为 RTX 5060 Ti）
   - Python 版本、git 版本
   - 本仓库所在磁盘的剩余空间
   - → **回传点 CP1**：提交 STATUS（环境自检部分）。
2. **Blender 烟雾测试**：用 Blender 无头模式打开默认场景，渲染一帧 540×960 的默认立方体图，输出到 `renders/task001-smoke.png`，把实际单帧耗时写进 STATUS。命令示例：
   `blender -b --render-output //../renders/task001-smoke -f 1`（路径按本机实际调整，并把最终用的完整命令原样写进 STATUS）
   - → **回传点 CP2**：提交 STATUS 更新 + `renders/task001-smoke.png`。
3. **下载资产**（按 `assets/ASSETS.md` 清单）：
   - KayKit Adventurers、Quaternius 角色包、Kenney 先下 City/Nature/Castle/Pirate 四包
   - 解压到 `assets/local/<包名>/`，每个包记录：来源页面、下载文件名、解压后路径、里面 .blend/.fbx/.gltf 文件数量
   - 哪个下不动（需登录、付费墙、链接失效）就如实记录，跳过，不要找替代源
4. **回执**：`tasks/STATUS-001.md` 汇总以上全部结果，最后写一行结论：环境是否齐备、缺什么。
   - → **回传点 CP3**：提交最终版 STATUS，本任务结束。

## 禁止

- 不要安装清单外的软件；Blender 若未安装，只记录缺失，不要自行下载安装（等新任务文档）。
- 不要渲染任何正式内容，本任务只有第 2 步的一帧烟雾测试。
