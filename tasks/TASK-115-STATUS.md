# TASK-115 EP09《古人没有厕纸，用什么擦屁股》完成回执

## CP1 续跑与验收

- 第 24 镜失败发生在封装服务将历史任务整表序列化写盘时。原文件 754102743 字节，内嵌首帧占 753892752 个字符。已在本机 %LOCALAPPDATA%/lowpoly-video-studio/tasks-before-115.json 备份并核对 SHA-256。
- 修复 service/server.py，终态任务移除内嵌首尾帧，流式写临时文件、同步后原子替换，读取损坏记录时停止启动。临时目录模拟写入 MemoryError，原文件逐字节不变。重启封装服务后 245 个原 ID 均保留，记录缩至 204833 字节。未入队的旧任务按原重启逻辑标记失败。复核 01–23 后补完 24–28，当前 250 条共 209041 字节。
- 28 镜均通过解码，MiniMax H3 8 步，480×832、24 fps、每镜 73 帧无声。剪辑按汉字数 / 5 + 0.25 秒、最低 1.8 秒取整至帧，保留 28 句原文。表中秒数合计 81.4 秒超过 65–75 秒目标，因此采用公式。长镜插帧，Lanczos 放大、轻锐化、硬切，逐镜抽帧核查。字幕起止与切点一致。
- episodes/古人厕纸/ep09-sfx.mp4 共 82619213 字节，H.264 CRF20，1080×1920，24 fps，1727 帧，音视频均为 71.958333 秒。全片 FFmpeg -xerror 解码通过。AAC 48 kHz 双声道，录音与合成效果混合，解码峰值 −12.09 dBFS，整体 RMS −35.10 dBFS，各镜 RMS −41.18 至 −30.04 dBFS。无旁白、无烧录字幕。
- episodes/古人厕纸/ep09.srt 共 28 条。成片和字幕同时按标题硬链接至同目录下的 成片/古人厕纸.mp4 和 字幕/古人厕纸.srt。文件接口下载两项均 HTTP 200，逐字节一致。视频仅存本地。
- 确认队列空闲，ComfyUI /free 返回 200，显存占用 14653 → 2109 MiB，可用内存 7.39 → 16.27 GiB。封装服务 healthz 200，队列为 0。

## 历史暂停回执（已解决）

第 24 镜提交时服务保存任务记录失败。遵照任务的未覆盖事项停下报告要求，未修改服务代码、重启服务或重复提交。第 24–28 镜及最终合成、全片解码和音轨验收待完成。

## 现场

2026-12-15 12:08:44 本机时间，客户端第 24 镜提交 8.47 秒后未收到任务 ID。原始错误如下。

```text
Remote end closed connection without response
service/server.py, line 520, in do_POST
    save_tasks()
service/server.py, line 64, in save_tasks
    TASKS_PATH.write_text(json.dumps(tasks, ensure_ascii=False, indent=1), encoding="utf-8")
D:/Python/Python310/lib/pathlib.py, line 1155, in write_text
    return f.write(data)
MemoryError
```

本机日志位于 `__pycache__/service-1214.stderr.log` 和 `__pycache__/task115-progress.jsonl`。写盘失败时 service/tasks.json 一度为 0 字节。已在执行的第 21 镜重跑完成后，12:11:06 文件恢复至 754102743 字节。按首帧核对，唯一 queued 记录 task-6d9c4908b1bb4f0d 属于第 24 镜。异常发生在 work_queue.put(task_id) 之前，尚未进入执行队列。ComfyUI queue_remaining=0。服务保留原状，未清空记录。

## 已完成部分

- 核对分镜 28 张。MiniMax H3 8 步，`episodes/古人厕纸/镜头/shot-01.mp4` 至 `shot-23.mp4` 已落盘并逐镜解码通过，480×832、24 fps、每镜 73 帧、无音轨。按道具及口型抽帧换入 01、03、06、10、15、20、21 重跑版本。
- 字幕表给定秒数合计 81.4 秒，与 65–75 秒验收目标冲突。本机 `episodes/古人厕纸/ep09.srt` 为草稿，按文档字数公式和最低 1.8 秒排出 28 条。初次取整使相邻镜头相差一帧，调整短镜切点后通过检查，1727 帧约 71.958 秒，未做成片对齐验收。
- Mixkit 免费音效库的木门、冲水、河水、脚步、钟声和纸张录音配合合成音效，草稿 `__pycache__/115edit/fx.wav` 峰值 −12 dBFS。长录音下载曾报 curl (28) 超时，重试成功。来源页面为 [浴室](https://mixkit.co/free-sound-effects/bathroom/)、[河流](https://mixkit.co/free-sound-effects/discover/river/)、[脚步](https://mixkit.co/free-sound-effects/footsteps/)、[钟声](https://mixkit.co/free-sound-effects/bell/)、[纸张](https://mixkit.co/free-sound-effects/paper/)。
- 确认实际队列空闲后 POST /free 返回 200，可用内存 8.62 → 22.25 GiB，显存占用 13572 → 1009 MiB。封装服务 healthz 200。
