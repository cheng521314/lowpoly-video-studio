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
