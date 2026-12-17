# TASK-117 EP12《荷兰监狱为什么要从外国进口犯人？》

## CP1 制作和验收完成

2026-12-17，交付目录为 episodes/荷兰监狱/。视频及分镜保存在本机。

- 已核对 EP12 原始分镜 28 张，硬链接至分镜目录。运行 tools/local/task117_batch.py，通过本机 MiniMax H3 生成 480×832、8 步、24 fps 的无声镜头。镜头/shot-01.mp4 至 shot-28.mp4 每镜 73 帧，ffprobe 与 FFmpeg -xerror 检查通过，verified=28。日志保存在 __pycache__/task117-progress.jsonl。
- 逐镜抽查三个时间点。第 12 镜初版气泡消失，运行 task117_alt.py 补拍，采用 task-9b2122fd23f24533，复查气泡保留。第 1、21 镜的提示框也保留。[成片逐镜中帧](TASK-117-preview.jpg)
- task117_edit.py sub 按 316 个汉字计时，标点不计，每镜最低 1.8 秒，累计切点取整至帧。task117_sfx.py 使用 Mixkit [牢门](https://mixkit.co/free-sound-effects/discover/prison/)、[钥匙](https://mixkit.co/free-sound-effects/discover/keys/)、[街道](https://mixkit.co/free-sound-effects/city/)、[大巴](https://mixkit.co/free-sound-effects/discover/bus/)、[机场](https://mixkit.co/free-sound-effects/discover/airport/) 录音与织针、法槌等合成效果。按画面调整第 23 镜快门及第 28 镜围巾声。无旁白，无烧录字幕。
- task117_edit.py edit mux，Lanczos 放大轻锐化、硬切。ep12-sfx.mp4 共 93732384 字节，H.264 CRF20，1080×1920，24 fps，1685 帧。AAC 48 kHz 双声道，音视频均 70.208333 秒。全片解码零错误。解码峰值 −12.14 dBFS，整体 RMS −35.02 dBFS，逐镜 RMS −42.29 至 −26.89 dBFS，均非静音。
- ep12.srt 28 句逐字匹配，28 SRT cues and cuts OK。按标题硬链接至成片/荷兰监狱.mp4 与字幕/荷兰监狱.srt。文件接口下载两项均 HTTP 200，逐字节一致。
- 确认两队列空闲后 POST /free 返回 200。可用内存 6.72 → 18.21 GiB，显存占用 13744 → 1225 MiB。封装服务 healthz 200，ComfyUI queue_remaining=0，服务继续运行。
