# TASK-115 EP09《古人没有厕纸，用什么擦屁股》暂停回执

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
