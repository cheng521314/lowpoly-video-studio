# TASK-101 本地生视频服务环境盘点

检查日期为 2026-12-11（Asia/Shanghai）。仓库从 `cf53976` 快进到 `367491c`。以下为只读快照，未启动或停止服务、安装组件或修改系统及应用配置。

## 1. 硬件与系统

| 项目 | 实测 |
| --- | --- |
| GPU | NVIDIA GeForce RTX 5060 Ti，显存 16,311 MiB |
| 驱动与 CUDA | NVIDIA-SMI / KMD 610.88，CUDA UMD 13.3（驱动报告） |
| 内存 | 已安装 32.00 GiB（2 条），系统报告约 31.93 GiB 物理内存 |
| Windows | Windows 11 专业工作站版，26H2，内部版本 26300.10248。注册表 ProductName 仍显示 Windows 10 Pro for Workstations，产品名以 Win32_OperatingSystem.Caption 为准。 |

| 已就绪盘符 | 总量（GiB） | 剩余（GiB） |
| --- | ---: | ---: |
| C: | 194.61 | 22.65 |
| D: | 400.00 | 66.27 |
| E: | 335.74 | 86.74 |

来源为 `nvidia-smi`、系统注册表、CIM 与 `DriveInfo.GetDrives()`。沙箱内 CIM 返回无法访问，宿主账户查询成功。

## 2. Python 与工具链

`where.exe python` 仅返回 `D:/Python/Python314/python.exe`，`py -0p` 返回 `No installed Pythons found!`。补查 D:、E:、常见用户安装位置及 uv 工具目录。以下为检查范围内找到的可用解释器路径和版本。

| 版本 | 路径 |
| --- | --- |
| 3.14.6 | `D:/Python/Python314/python.exe` |
| 3.10.11 | `D:/Python/Python310/python.exe` |
| 3.13.14 | `D:/ComfyUI_windows_portable/python_embeded/python.exe` |
| 3.10.11 | `D:/ComfyUI_windows_portable/tools/tts-env/Scripts/python.exe` |
| 3.12.10 | `D:/GPT-SoVITS/GPT-SoVITS-v5-20261006nvidia50x0/runtime/python.exe` |
| 3.13.13 | `D:/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe` |
| 2.7.5 | `D:/CocosCreator/3.8.8/resources/tools/Python27-win32/Python27/python.exe` |
| 3.14.6 | `D:/Espressif/tools/python_env/idf5.4_py3.14_env/Scripts/python.exe`、`D:/Espressif/tools/python_env/idf6.1_py3.14_env/Scripts/python.exe` |
| 3.12.10 | `D:/JianyingPro/11.8.0.14778/Resources/agent_runtime_env/cli/python/python.exe` |
| 3.11.5 | `D:/KiCad/10.0/bin/python.exe` |
| 3.10.11 | `D:/LiveTalking/.venv/Scripts/python.exe`、`D:/venvs/dub-demucs/Scripts/python.exe`、`D:/venvs/qwen3-tts/Scripts/python.exe` |
| 3.10.20 | `D:/WXWork/5.0.13.8035/WeComAgent/python/3.10/python.exe`、`D:/WXWork/5.0.9.6029/WeComAgent/python/3.10/python.exe` |
| 3.14.6 | `C:/Users/大哥成/AppData/Roaming/uv/tools/blender-mcp/Scripts/python.exe`、`C:/Users/大哥成/AppData/Roaming/uv/tools/mcp-for-blender/Scripts/python.exe` |
| 3.10.11 | `E:/aiWork/短视频项目/尺子哥系列/04-制作工程/qwen-tts/venv310/Scripts/python.exe`、`E:/aiWork/短视频项目/尺子哥系列/04-制作工程/qwen-tts/cache/builds-v0/.tmp1YmtSx/Scripts/python.exe` |
| 3.14.6 | `E:/aiWork/蓝莓部落/平台代码/blueberry-vision/.venv/Scripts/python.exe`、`E:/ideaWork/地铁保护区巡查项目/metro-dxf-parser/.venv/Scripts/python.exe` |
| 3.10.11 | `E:/aiWork/图片高清处理/.venv/Scripts/python.exe`、`E:/aiWork/微信公众号/视频剪辑/工具/social-auto-upload/.venv/Scripts/python.exe` |

`E:/pythonWork/地铁项目测试/.venv/Scripts/python.exe` 对应的基础解释器 `C:/Python313/python.exe` 缺失，版本无法确认。

| 工具 | 路径与版本 |
| --- | --- |
| pip | `D:/Python/Python314/Scripts/pip.exe`，26.1.2 |
| uv / conda | `C:/Users/大哥成/.local/bin/uv.exe`，0.12.1；PATH 及常见目录未发现 conda |
| Git | `D:/Git/cmd/git.exe`，2.55.0.windows.3；Codex 随附版本 2.56.0.windows.4 |
| FFmpeg | PATH 未发现；`D:/ffmpeg/bin/ffmpeg.exe`，9.0-essentials_build |
| Node.js | `D:/nodejs/node.exe`，v22.23.2；Codex 随附版本 v24.24.0 |
| Codex 随附工具根目录 | `C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1209-1414-0_26.1209.1414.0_x64__3k8sg7r9htsxt/dependencies/`，Git 为 `native/git/cmd/git.exe`，Node.js 为 `node/bin/node.exe` |
| Docker | PATH、常见 Docker Desktop 安装目录和服务中未发现 |
| WSL | `C:/Windows/System32/wsl.exe`，2.7.11.0，内核 6.18.33.2-2。当前查询未列出发行版。 |

## 3. ComfyUI

| 项目 | 实测 |
| --- | --- |
| 安装 | `D:/ComfyUI_windows_portable/`，Windows portable 布局，应用位于 `ComfyUI/`，内置解释器位于 `python_embeded/` |
| 版本 | 当前代码文件 `comfyui_version.py` 和 `pyproject.toml` 均为 0.45.6。该目录内有 Git 元数据，HEAD 为 `2c75dc1`（2026-11-03，tag `v0.44.0`）。两份版本文件相对 HEAD 有本地差异。沙箱内 Git 先报仓库归属不同，在宿主账户只读查到提交。 |
| `D:/ComfyUI_windows_portable/run_nvidia_gpu.bat` | 以内置 Python 执行 `ComfyUI/main.py --windows-standalone-build`，脚本无显式监听参数 |
| `D:/ComfyUI_windows_portable/run_nvidia_gpu_fast_fp16_accumulation.bat` | 同上，另加 `--fast fp16_accumulation` |
| `D:/ComfyUI_windows_portable/run_cpu.bat` | 内置 Python 运行 `main.py`，加 `--cpu --windows-standalone-build` |
| `D:/ComfyUI_windows_portable/start_comfyui.bat` | 委托 `run_nvidia_gpu.bat`，提示 `127.0.0.1:8188` |
| `D:/ComfyUI_windows_portable/start_comfyui_server.bat` | 内置 Python 运行 `main.py`，含 `--windows-standalone-build --disable-auto-launch --listen 127.0.0.1 --port 8188` |
| 运行状态 | 未发现运行中的 ComfyUI 进程或 8188 TCP 监听 |
| 外部模型路径 | 安装根路径仅发现 `ComfyUI/extra_model_paths.yaml.example`；发现两份仓库测试用途 YAML，未发现生产用 `extra_model_paths.yaml` 或模型子目录链接 |

`custom_nodes/` 实有目录为 `ComfyUI-GGUF`、`ComfyUI-Index-TTS`、`ComfyUI-Manager`、`ComfyUI-MuseTalk_FSH`、`__pycache__`。重点节点中，GGUF 与 Manager 已有目录；WanVideoWrapper、VideoHelperSuite、rgthree-comfy、KJNodes 未发现。安装目录存在与运行时可加载是两项不同的检查，本次未启动验证。

模型根目录为 `D:/ComfyUI_windows_portable/ComfyUI/models/`，共 125 个文件，目录逻辑总量 **72,718,804,382 B（67.72 GiB）**。D: 同次宿主查询剩余 **66.27 GiB**。下表目录大小含辅助文件，文件列仅列权重及模型二进制。

| 子目录 | 总量（GiB） | 模型文件名与字节数 |
| --- | ---: | --- |
| `diffusion_models` | 11.69 | `minimax_h3_image_pruned_w4a8.safetensors`（12,549,794,530 B） |
| `IndexTTS-2.5` | 9.89 | `campplus_cn_common.bin`（28,036,335 B）<br>`codec.pth`（607,290,935 B）<br>`feat1.pt`（57,170 B）<br>`feat2.pt`（374,866 B）<br>`gpt.pth`（3,259,599,833 B）<br>`s2mel.pth`（414,908,601 B）<br>`wav2vec2bert_stats.pt`（9,343 B）<br>`bigvgan/bigvgan_generator.pt`（449,228,171 B）<br>`qwen0.6bemo4-merge/model.safetensors`（1,192,135,096 B）<br>`w2v-bert-2.0/conformer_shaw.pt`（2,329,131,983 B）<br>`w2v-bert-2.0/model.safetensors`（2,322,063,736 B） |
| `loras` | 1.82 | `minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors`（1,956,193,000 B） |
| `text_encoders` | 22.51 | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`（15,687,142,551 B）<br>`qwen3vl-32B-MiniMax-H3-Q2_K.gguf`（8,487,968,160 B） |
| `tts` | 4.21 | `Qwen3-TTS-1.7B-CustomVoice/model.safetensors`（3,833,402,552 B）<br>`Qwen3-TTS-1.7B-CustomVoice/speech_tokenizer/model.safetensors`（682,293,092 B） |
| `unet` | 10.77 | `MiniMax-H3-FL2VA-Pruned-Q4_K_M.gguf`（11,564,180,576 B） |
| `vae` | 6.81 | `ae.safetensors`（335,304,388 B）<br>`minimax_h3_audio_vae_fp32.safetensors`（605,254,808 B）<br>`minimax_h3_image_vae_fp16.safetensors`（1,168,505,312 B）<br>`minimax_h3_video_vae_fp16.safetensors`（5,207,808,496 B） |
| `vae_approx` | 0.01 | `taef1_decoder.safetensors`（2,464,414 B）<br>`taef1_encoder.safetensors`（2,464,424 B）<br>`taesd_decoder.safetensors`（2,450,590 B）<br>`taesd_encoder.safetensors`（2,450,568 B）<br>`taesdxl_decoder.safetensors`（2,450,590 B）<br>`taesdxl_encoder.safetensors`（2,450,568 B） |

未发现权重的子目录为 `audio_encoders`、`background_removal`、`checkpoints`、`clip`、`clip_vision`、`configs`、`controlnet`、`detection`、`diffusers`、`embeddings`、`frame_interpolation`、`geometry_estimation`、`gligen`、`hypernetworks`、`latent_upscale_models`、`model_patches`、`optical_flow`、`photomaker`、`style_models`、`upscale_models`。未发现 Wan 2.1/2.2（T2V、I2V、TI2V，含 FP8/GGUF）、UMT5、Wan VAE 或 LightX2V LoRA。已有 MiniMax H3 系列文件，其中 GGUF、VAE 和 Turbo LoRA 归属于 MiniMax H3。

## 4. 其他视频／图像模型资产

| 路径 | 盘点 |
| --- | --- |
| `D:/AI-Models/ComfyUI-downloads/` | 14,222,682,192 B（13.25 GiB）。其中便携归档 2,054,382,457 B，`ae.safetensors` 335,304,388 B，`qwen_3_4b_fp8_mixed.safetensors` 5,631,994,051 B，`z_image_turbo_int8_convrot.safetensors` 6,201,001,296 B。 |
| `D:/AI-Models/Easy-Wav2Lip/` | 534,107,571 B |
| `D:/AI-Models/Wav2Lip_ms/` | 435,811,379 B |
| `D:/AI-Models/MuseTalk_ms/` | 27,753 B；仅为目录统计，无法确认权重齐备 |

检查常见安装位置及 D:、E: 可枚举目录，未发现独立的 Wan、Hunyuan 或 LTX 权重，未发现 SD WebUI 或 Fooocus 安装目录。受限或未枚举位置无法确认。

## 5. Tailscale

| 项目 | 实测 |
| --- | --- |
| 安装与版本 | `C:/Program Files/Tailscale/tailscale.exe`，1.106.4 |
| 服务 | `Tailscale` 正在运行，启动类型 Automatic |
| 登录与在线 | `tailscale status --json` 返回 `BackendState=Running`，本机 Online |
| Tailnet | MagicDNS 网络名 `tailb91c4d.ts.net` |
| 本机 | `dagecheng`，MagicDNS `dagecheng.tailb91c4d.ts.net`，IPv4 `100.123.190.57` |
| 同网设备 | `plaza-server` |
| Serve / Funnel | 两个 `status` 查询均无当前配置。历史上是否启用过无法确认。 |

沙箱内 LocalAPI 管道拒绝访问。宿主账户查询成功，输出仅保留文档要求的网络字段。

## 6. 网络可达性

以本机现有网络环境执行 `curl.exe -I`，上限 12 秒。

| 域名 | 结果 |
| --- | --- |
| huggingface.co | 两次超时，复核 HTTP 000、curl 退出码 28 |
| github.com | HTTP 200 |
| pypi.org | HTTP 200 |

当前检测到代理相关进程 `v2rayN`、`xray`。

## 7. 端口与常驻服务

以下为 `Get-NetTCPConnection -State Listen` 快照，按进程归并并去除 IPv4/IPv6 重复项。

| 进程 | TCP 端口 |
| --- | --- |
| svchost | 135、5040、7680、10498、10499 |
| System | 139、445、1462、5357 |
| sdp_engine | 1000、3301、3401、3601 |
| wpscloudsvr | 4708、4709、19724、38605 |
| python | 8767（程序用途无法确认，进程命令字段未匹配 ComfyUI、Blender 或 SoVITS） |
| 微信开发者工具 | 9420、13374、32123、42348、45607、50092、58301、62289 |
| lsass / wininit / spoolsv / services | 10496／10497／10500／10538 |
| xray | 10808 |
| Weixin | 14013、14016、14019、14022、14023 |
| AI助手-612 | 14521（AI 相关应用进程，接口用途无法确认） |
| cockpit-tools | 19528、54728 |
| MSI.TerminalServer | 26822 |
| MSI.CentralServer | 32683、33683 |
| ChatGPT | 35735（AI 相关应用进程，接口用途无法确认） |
| GameViewerServer | 40257、59805 |
| tailscaled | 54685、59516 |
| edrservice | 61000 |

未发现 ComfyUI 8188、GPT-SoVITS 9880 或可确认为本地生视频 API 的监听。开机项查到公共启动目录的 `Tailscale`，服务亦为自动启动。相关启动项和开机／登录计划任务中未发现 ComfyUI、GPT-SoVITS、Qwen3-TTS 或其他明确的 AI 服务条目。

## 8. 已知资产复核

| 资产 | 路径与方式 |
| --- | --- |
| Blender | `D:/Blender Foundation/Blender 5.2/blender.exe`，`--version` 确认 5.2.0 LTS |
| Qwen3-TTS | `D:/venvs/qwen3-tts/Scripts/python.exe` 与 `D:/AI-Models/Qwen3-TTS-12Hz-1.7B-Base` 均存在。仓库约定以该解释器运行本地 Python 推理，加载 Base 权重和固定参考音，详见 [旁白 TTS 使用说明](../tools/NARRATION-TTS.md)。本次仅确认路径。 |

## 结论

ComfyUI 便携版已存在但当前未运行，Tailscale 已登录在线；本次未发现 Wan 2.2、UMT5、Wan VAE、LightX2V、若干指定节点或兼容 Seedance 的服务监听，且本机访问 Hugging Face 超时。

### 回传日志

首次 git push origin main 返回 Recv failure: Connection was reset；同命令重试返回 Failed to connect to github.com:443 after 21074 ms。保留原远端，继续用原命令回传。
