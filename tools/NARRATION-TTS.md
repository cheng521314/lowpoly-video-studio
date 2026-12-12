# 中文旁白 TTS 使用说明

后续视频可以复用已用过的 Qwen3-TTS 旁白音色。音色偏冷静解说，带略美式的男声底色，合成语言为中文。本页记录本机 TTS 输入与用法，视频制作步骤以本仓库的任务文档为准。

## 本机环境与固定参考音

| 项目 | 本机路径或设置 |
| --- | --- |
| Python | `D:/venvs/qwen3-tts/Scripts/python.exe` |
| 模型 | `D:/AI-Models/Qwen3-TTS-12Hz-1.7B-Base` |
| 参考音目录 | `E:/aiWork/微信公众号/视频编辑/资产/voice_ref/` |
| 参考音频 | `dashcam_ref_en_16_24.wav` |
| 英文参考转写 | 同目录下的 `PROMPT_TEXT.txt` 全文 |
| 合成语言 | `Chinese` |

## 生成旁白

1. 用上述 Python 环境加载 Qwen3-TTS 的 Base 模型，使用声音克隆推理。
2. 将参考 WAV 和 `PROMPT_TEXT.txt` 的英文全文一起传给模型，建立音色提示。参考转写须与 WAV 中的英文朗读内容一致。
3. 复用同一音色提示，输入各段中文旁白原稿，指定输出语言为 `Chinese`，生成独立的旁白 WAV。跨段和跨集使用同一组参考 WAV 与转写，以保持音色一致。需要换默认音色时，由用户确认新的音频和对应转写。
4. 抽听旁白 WAV，核对漏读、多读、发音和音色一致性。参考 WAV、参考转写和模型均保存在本机。

参考 WAV 实测为 8 秒、44.1 kHz、单声道、16 位 PCM。三句中文旁白的出音结果与耗时见 [TASK-005 回执](../tasks/STATUS-005.md)。

## Orion 远程调用

服务地址为 `http://100.123.190.57:8790`，仅在 Tailscale 网络内访问。Orion 从已授权的 `100.83.154.33` 连接时可直接调用。其他来源须使用服务已配置的 `Authorization: Bearer` 凭据。参考录音和转写由服务从本机读取，调用方只提供旁白文本。

提交有序的 `segments` 数组，每次 1–12 段，每段最多 250 个字符。自动使用固定音色和中文推理。以下示例在 Orion 终端运行。

```sh
BASE=http://100.123.190.57:8790
curl -fsS "$BASE/healthz"
curl -fsS "$BASE/api/v1/tts/tasks" \
  -H 'Content-Type: application/json' \
  --data-binary '{"segments":["古人在冬天凿冰，把冰藏进地下冰窖。","到了夏天，一碗碎冰就能让人凉快下来。"]}'
```

提交返回 HTTP 200，例如 `{"id":"tts-0123456789abcdef","status":"queued"}`。把实际任务 ID 写入 `ID`，每隔几秒查询一次。

```sh
ID=tts-0123456789abcdef
curl -fsS "$BASE/api/v1/tts/tasks/$ID"
```

状态为 `queued`、`running`、`succeeded` 或 `failed`。成功后读取 `content.audio_urls`，其中相对 URL 按 `segments` 的顺序排列，对应独立的 24 kHz 单声道 16 位 PCM WAV。失败时响应含 `error`。用同一鉴权方式下载文件。

```sh
curl -fsS "$BASE/files/$ID/01.wav" -o 01.wav
curl -fsS "$BASE/files/$ID/02.wav" -o 02.wav
```

## 本机部署

在被 Git 忽略的 `service/config.json` 添加 `tts` 对象。字段 `python`、`model`、`reference_audio`、`reference_text` 分别填上面列出的 Python、模型、参考 WAV 和转写的绝对路径。保留现有 `bind_host`、`port`、`trusted_ips` 和 `api_key`。封装服务使用原系统 Python 启动 `service/server.py`，合成时再用独立的 Qwen3-TTS Python 启动子进程。

旁白和封装服务的视频任务共用一条队列。开始合成前，服务会请求空闲的 ComfyUI 卸载模型，并检查显存。若通过 ComfyUI 本身另有渲染在跑，旁白任务会返回失败，可等渲染完成后重新提交。一个旁白任务复用同一份音色提示逐段合成，子进程退出后释放模型。成品保存在本机 `service/files/`，合成日志保存在 `service/narration.log`。

本机验收任务 `tts-221024161335470a` 从提交到下载验证用时 64.83 秒。两段输出分别为 3.280 秒和 3.120 秒，均为 24 kHz 单声道 16 位 PCM WAV，且有音频信号。无认证提交与下载均返回 HTTP 401，空段落数组返回 HTTP 400，原视频任务查询和 `/healthz` 返回 HTTP 200。Orion 来源的远程调用待从其设备实测。
