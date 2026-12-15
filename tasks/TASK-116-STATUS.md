# TASK-116 EP10《古人考试作弊有多拼》完成回执

## CP1 制作与复核

2026-12-15，采用 EP10_v2 全部 28 张核准分镜，按标题归档到 episodes/考试作弊/分镜。原图及视频保留本机。

- 本机 tools/local/task116_batch.py 通过封装服务执行 MiniMax H3，480×832、8 步、24 fps、73 帧、无音轨。episodes/考试作弊/镜头/shot-01.mp4 至 shot-28.mp4 逐镜 ffprobe 与 FFmpeg -xerror 解码通过，verified=28。过程日志在本机 __pycache__/task116-progress.jsonl。
- 18:00:52 Windows 系统事件 2004 报虚拟内存不足。第 10 镜 task-d511c5de0c534e4c 返回 [WinError 10061] 由于目标计算机积极拒绝，无法连接。封装服务仍可访问，ComfyUI 8188 端口不可用。用原批处理复核 01–09 并断点续跑，服务内置 ensure_comfy 自动拉起 ComfyUI，task-9f916d0c3fa3426f 用时 638.09 秒成功。未改服务代码、系统设置或模型参数。
- 逐镜抽查中间帧及临近末帧。第 1 镜提示框提前出画，重跑出现对白，最终使用 task-bfcdc94f0ddf4621。第 2 镜多余文字，换用 task-7af366645b1243ce。两镜均复查多个时间点后重新剪入。
- task116_edit.py sub 按 320 个汉字逐句计算时长，累计切点取整到帧。task116_sfx.py 混合 [人群](https://mixkit.co/free-sound-effects/crowd/)、[鸽子](https://mixkit.co/free-sound-effects/discover/pigeon/)、[山风](https://mixkit.co/free-sound-effects/wind/)、脚步、纸张和钟声等录音与合成惊堂木、心跳等效果。无旁白。edit mux 及两镜替换后 task116_recut.py edit mux 均通过全片解码、字幕与关键帧切点检查。

## 交付与验收

- episodes/考试作弊/ep10-sfx.mp4，86471168 字节。Lanczos 放大轻锐化、硬切、H.264 CRF20，1080×1920，24 fps，1704 帧，71.000 秒。无烧录字幕。FFmpeg -xerror 全片解码 0 错误。
- AAC 48 kHz 双声道 71.000 秒，解码峰值 −12.13 dBFS，整体 RMS −34.56 dBFS，逐镜 RMS −38.61 至 −30.03 dBFS，28 镜均有音效。
- episodes/考试作弊/ep10.srt，28 条原文逐字匹配，起止时间与切点一致。同目录下成片/考试作弊.mp4 与字幕/考试作弊.srt 为硬链接。文件接口下载两项均 HTTP 200，逐字节一致。
- 首批和补镜结束均确认两队列空闲并 POST /free，均返回 200。最后一次可用内存 7.64 → 21.26 GiB，显存占用 13562 → 1025 MiB。ComfyUI queue_remaining=0，封装服务 /healthz 200，两服务保留运行。
