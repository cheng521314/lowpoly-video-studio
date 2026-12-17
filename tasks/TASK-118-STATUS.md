# TASK-118 东北民间故事 EP01《黄皮子拦路讨封》

## CP1 制作和验收完成

2026-12-17，按任务交付至 episodes/黄皮子讨封/，视频及分镜保存在本机。

- 核对 28 张原始 PNG，硬链接至分镜目录。运行 tools/local/task118_batch.py，MiniMax H3，480×832、8 步、24 fps、每镜 73 帧，无音轨。镜头/shot-01.mp4 至 shot-28.mp4 均通过 ffprobe 与 FFmpeg -xerror 检查，verified=28，未重试。本机日志 __pycache__/task118-progress.jsonl。
- 逐镜抽查三个时间点，原分镜第 1、3、19 镜提示框保留。[成片逐镜中帧](TASK-118-preview.jpg)
- task118_edit.py sub 以 301 个汉字计算，标点不计，每镜至少 1.8 秒，累计切点取整至帧。task118_sfx.py 将 [雪地脚步与冬风](https://mixkit.co/free-sound-effects/discover/snow/)、[鸡叫](https://mixkit.co/free-sound-effects/discover/rooster/) 等录音与作揖衣料声、跪雪冲击声等合成音效按镜混合。无旁白，无烧录字幕。
- task118_edit.py edit mux 使用 Lanczos 放大、轻锐化和硬切。ne01-sfx.mp4 共 94738244 字节，H.264 CRF20，1080×1920，24 fps，1613 帧。AAC 48 kHz 双声道，音视频均 67.208333 秒。全片解码 0 错误，峰值 −11.98 dBFS，整体 RMS −34.22 dBFS，逐镜 RMS −40.30 至 −31.48 dBFS，28 镜均有音效。
- ne01.srt 的 28 句与原文逐字一致，28 SRT cues and cuts OK。按标题硬链接至成片/黄皮子讨封.mp4 与字幕/黄皮子讨封.srt。两个文件通过文件接口下载均 HTTP 200，逐字节一致。
- 确认两队列空闲，POST /free 返回 200。可用内存 6.42 → 19.56 GiB，显存占用 13891 → 1384 MiB。封装服务 healthz 200，ComfyUI queue_remaining=0，服务继续运行。
