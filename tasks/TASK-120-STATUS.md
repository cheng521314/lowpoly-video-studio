# TASK-120 东北民间故事 EP02《胡三太爷为什么姓胡》

## CP1 制作和验收完成

- 核对已验收的 EP02_01.png 至 EP02_28.png，28 张均为 1080×1920，按编号归档至 episodes/胡三太爷姓胡/分镜。
- 经本机封装服务运行 MiniMax H3，480×832、8 步、24 fps，无原生音轨。28 个镜头每个 73 帧，逐镜 FFmpeg -xerror 解码通过。过程日志保存在本机 __pycache__/task120-progress.jsonl。
- 逐镜抽查三个时间点，第 1、13、21、24 镜保留原分镜提示框。第 23 镜初版圣旨出现多余文字，采用重跑任务 task-f5c8e55138ad483a，复核原道具样式及宣旨动作。[28 镜中帧预览](TASK-120-preview.jpg)
- 对 322 个汉字计时，标点不计，按每秒 5 字加 0.25 秒、每镜至少 1.8 秒计算，再对齐视频帧。第 3、10 镜插帧慢放至 78 帧。28 句字幕逐字匹配原文，起止与硬切切点一致。
- 雪林风声、追兵脚步和火把、油灯、庙前人声及宣旨道具声逐镜铺设。录音来源包括 Mixkit [雪地](https://mixkit.co/free-sound-effects/discover/snow/)、[火焰](https://mixkit.co/free-sound-effects/fire/)和[人群](https://mixkit.co/free-sound-effects/crowd/)。音轨 AAC 48 kHz 双声道，解码峰值 −12.10 dBFS，整体 RMS −31.76 dBFS，逐镜 RMS −37.03 至 −26.49 dBFS。
- 成片 episodes/胡三太爷姓胡/ep-ne02-sfx.mp4，89509501 字节。Lanczos 放大、轻锐化、硬切，H.264 CRF20，1080×1920，24 fps，1714 帧。音视频均为 71.416667 秒，完整解码零错误，无烧录字幕。独立字幕为 episodes/胡三太爷姓胡/ep-ne02.srt。两件文件通过文件接口下载均 HTTP 200，与本地逐字节一致。按标题硬链接到成片/胡三太爷姓胡.mp4 和字幕/胡三太爷姓胡.srt。
- 两队列空闲后 POST /free 返回 200。可用内存 5.64 → 19.06 GiB，显存占用 13358 → 1446 MiB。封装服务 healthz 200，ComfyUI queue_remaining=0。
