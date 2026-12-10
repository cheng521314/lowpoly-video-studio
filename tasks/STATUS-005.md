# TASK-005 Qwen3-TTS 三句旁白验证

## CP1 · 模型加载与首句合成

git pull --ff-only 已将本地 main 从 66e8ab7 快进至 58690cd。已读取 AGENTS.md、tools/NARRATION-TTS.md 和本任务文档。

通过本地验证脚本运行指定环境。

```powershell
& 'D:/venvs/qwen3-tts/Scripts/python.exe' -u '__pycache__/task005-58690cd.py'
```

从 D:/AI-Models/Qwen3-TTS-12Hz-1.7B-Base 加载模型至 CUDA:0。用 NARRATION-TTS.md 指定的 dashcam_ref_en_16_24.wav 和 PROMPT_TEXT.txt 全文创建一次音色提示。合成设为 Chinese，其余合成参数保留默认值。合成计时包含 GPU 同步，不含写 WAV 和模型加载。

| 项目 | 实测 |
| --- | --- |
| 模型加载 | 3.199 秒 |
| 建立音色提示 | 1.797 秒 |
| 首句合成 | 21.546 秒 |
| WAV 时长、采样率 | 6.960 秒、24,000 Hz |
| 首句 RTF | 3.096 |
| GPU | NVIDIA GeForce RTX 5060 Ti |
| 截至首句的 PyTorch CUDA 峰值 | 已分配 8,704 MiB，保留 9,050 MiB |

首句成功写入 E:/aiWork/tts/test-output/line01.wav。启动日志提示 flash-attn 未安装，使用 PyTorch 实现，并提示 SoX 不在 PATH。两条提示均未阻塞模型加载或 WAV 输出。模型和音色提示保留在同一进程中，等待 CP1 推送后继续。

## CP2 · 其余两句、试听与排期

CP1 f1f1bef 已推送。随后同一进程复用已创建的音色提示与已加载模型，生成 line02.wav 和 line03.wav。三句 WAV 均保存至 E:/aiWork/tts/test-output/。三句 PyTorch CUDA 峰值均为已分配 8,704 MiB、保留 9,050 MiB。

| 句子 | 合成耗时 | WAV 时长 | RTF | 仓库试听文件 |
| --- | ---: | ---: | ---: | --- |
| line01 | 21.546 秒 | 6.960 秒 | 3.096 | renders/task005-voice1.mp3 |
| line02 | 11.753 秒 | 3.920 秒 | 2.998 | renders/task005-voice2.mp3 |
| line03 | 10.750 秒 | 3.840 秒 | 2.800 | renders/task005-voice3.mp3 |

用 D:/ffmpeg/bin/ffmpeg.exe 以 libmp3lame 64 kbps 转码。ffprobe 确认三份均为单声道 24 kHz MP3，时长与对应 WAV 一致，文件分别为 56,300、32,108 和 31,340 字节。

### WAV 自检

用本机缓存的 faster-whisper large-v3 离线转写。首次控制台编码损坏，用 UTF-8 重跑后得到以下结果。波形检查使用 20 ms 的 RMS 窗。

| 句子 | 转写校对 | 峰值 | 削波采样 |
| --- | --- | ---: | ---: |
| line01 | 转写将「钓鱼城」识别为「达尔维城」，将「大汗」识别为「达汉」。其余内容与原稿一致。这两处待人工复听，尚无法区分合成发音偏差与识别误差。 | −5.14 dBFS | 0 |
| line02 | 忽略标点及简繁差异，转写与原稿一致，未发现漏读或多读。 | −7.11 dBFS | 0 |
| line03 | 忽略标点，转写与原稿一致，未发现漏读或多读。 | −4.94 dBFS | 0 |

三句使用同一音色提示。最安静的 20 ms 窗分别为数字静音、数字静音和约 −104.6 dBFS，波形检查未见削波。当前验收采用转写与波形检查，音色听感一致性及可闻底噪、电音仍待人工试听确认。

### 结论

文字到 WAV 的管线可用，首句两处专名仍需复听。三句合成共 44.050 秒，音频共 14.720 秒。单句 RTF 算术平均为 2.965，按总音频时长加权为 2.993。按 60 秒成品旁白粗估，纯合成约 180 秒，另计冷启动加载和参考提示约 5 秒。按本次 81 个汉字的实测吞吐估算，350–400 字约需 190–218 秒纯合成时间。
