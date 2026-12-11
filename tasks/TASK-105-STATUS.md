# TASK-105 · MiniMax H3 草船借箭音视频

## 节点输出核查

仓库同步至 `9086437`。在本机 ComfyUI `/object_info` 查询节点，结合 `comfy_extras/nodes_minimax_h3.py` 中 `_av_latent` 和 `MiniMaxH3ImageToVideo.execute` 核对。`MiniMaxH3ImageToVideo` 的第 1 号 `LATENT` 端口内是一个联合 `NestedTensor`，依次存视频和音频 latent。其中视频布局为 `[B,24,T,H/16,W/16]`，音频布局为 `[B,32,2,T40]`，音频 latent 为每秒 40 帧。

- `MiniMaxH3ImageToVideo` 的输出 0 是 `positive` (`CONDITIONING`)，输出 1 是 `LATENT`（视频与音频）。
- `LTXVSeparateAVLatent` 的输出 0 是 `video_latent` (`LATENT`)，输出 1 是 `audio_latent` (`LATENT`)。本机节点描述明确支持 MiniMax H3。
- `VAELoader` 输出 `VAE`，本机已列出 `models/vae/minimax_h3_audio_vae_fp32.safetensors`，文件大小 605,254,808 B。
- `VAEDecode` 输出 `IMAGE`；`VAEDecodeAudio` 输出 `AUDIO`；`CreateVideo` 接收 `images` 和可选的 `audio`，输出 `VIDEO`；`SaveVideo` 保存 MP4。

## 工作流 JSON

完整 [ComfyUI API 工作流](task105-h3-audio-workflow.json) 基于 `service/workflow-h3.json`。沿用模板的 352×608、24 fps、8 步采样、原模型、LoRA 和种子。使用服务已上传的草船借箭首帧 `ComfyUI/input/task-22c080ee44e54d6a-first_frame.png`，沿用该镜的画面提示词并加入箭矢、船桨与水声提示。

采样后保留原有卸载节点 16，再拆分视频和音频 latent。主要连接的 JSON 摘录如下。

```json
{
  "21": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["16", 0]}},
  "22": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
  "23": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["21", 1], "vae": ["22", 0]}},
  "12": {"class_type": "VAEDecode", "inputs": {"samples": ["21", 0], "vae": ["4", 0]}},
  "14": {"class_type": "CreateVideo", "inputs": {"images": ["12", 0], "fps": 24.0, "audio": ["23", 0]}}
}
```

## 运行与音轨核验

本机 ComfyUI `/prompt` 接受任务 `94d5f253-ab67-492c-9c55-1c941a1e9ab6`，`node_errors` 为空，history 为 `success`。从提交到读到成功状态为 289.06 秒，含前序任务排队；本次实际执行 135.96 秒。日志确认加载 `MiniMaxH3AudioVAE`。

原始 `ComfyUI/output/task105/h3-audio_00001_.mp4` 已同时含有 H.264 视频和 AAC 音频。H3 在 24 fps 下按 `17k+5` 帧数对齐，使用模型支持的 124 帧生成约 5.167 秒。随后用 FFmpeg 将原视频和原音轨一起裁到前 5.000 秒，编码为最终 `service/files/task105-h3-caocuan-audio.mp4`。成片大小 1,646,539 B，本机保留。抽查 2.5 秒画面，仍可见草船、箭雨和前景持扇人物。

成片经 `ffprobe -count_frames` 核验为 352×608、24 fps、120 帧、视频时长 5.000000 秒。音轨字段摘录如下。

```json
{
  "index": 1,
  "codec_type": "audio",
  "codec_name": "aac",
  "profile": "LC",
  "sample_rate": "32000",
  "channels": 2,
  "channel_layout": "stereo",
  "start_time": "0.000000",
  "duration": "5.000000",
  "bit_rate": "128893"
}
```

FFmpeg `volumedetect` 测得平均音量 −25.9 dBFS、峰值 −7.6 dBFS，有非静音信号。
