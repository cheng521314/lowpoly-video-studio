# TASK-002 舞台模板 v1 回执

## 步骤 0 · Quaternius 重试

访问作者镜像 https://quaternius.itch.io/，其主页链接中未找到同名 Ultimate Animated Character Pack。检查对应包名的 ultimate-animated-character-pack、ultimate-animated-character 和 ultimate-animated-characters 页面，均返回 HTTP 404。按步骤 0 跳过，未下载或解压，因此无文件统计。

## CP1 · KayKit 资产盘点

首次 git pull --ff-only 返回 Failed to connect to github.com:443 after 21150 ms。原命令重试成功，main 从 a5d8e81 快进至 bb12350。

运行 Python pathlib.rglob 逐项递归盘点 KayKit Adventurers Free 2.0，将路径、扩展名和字节数写入 stage/ASSET-INVENTORY.md。读取 8 个 GLB 的 JSON 数据块，确认 6 个角色本体均有 1 个蒙皮且无内嵌动画，另有独立 General 和 MovementBasic 动画文件，分别含 15 和 11 段。
清单记录 250 个文件。
