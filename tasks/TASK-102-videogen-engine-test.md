# TASK-102 本地生视频引擎实测：MiniMax H3 现有模型 + Wan 2.2 下载实测

## 背景

TASK-101 盘点结论：ComfyUI 便携版在 `D:/ComfyUI_windows_portable/`
（内置 Python 3.13.14，ComfyUI-GGUF 与 Manager 节点目录已存在），
Tailscale 在线（`dagecheng.tailb91c4d.ts.net`）。models 里已有 MiniMax H3
全套文件（FL2VA GGUF、qwen3vl 文本编码器、video VAE、turbo LoRA），
但没有 Wan 2.2。本任务分两条线实测，最终选一个引擎做本地生视频服务。

## 铁律

- 按回传点 CP1→CP4 推进，每到一个回传点立即更新
  `tasks/TASK-102-STATUS.md` 并 commit + push，不等全部做完。
- 文档没覆盖的情况（节点报错、模型加载失败、下载源不通）：停下，
  把现场（报错原文、已尝试步骤）写进 STATUS 并推送，不要换方案、不要猜。
- 不删除、不移动任何现有模型；新下载文件只进 ComfyUI models 对应子目录。
- 大文件（模型、成片 mp4）不进 git；预览帧 jpg（每测 3 张以内）可以进。
- ComfyUI 只监听 127.0.0.1:8188，不要改监听地址、不要开公网。

## CP1 启动 ComfyUI 并验证 API 与节点

1. 用 `start_comfyui_server.bat` 的方式启动（内置 Python，
   `--windows-standalone-build --disable-auto-launch --listen 127.0.0.1 --port 8188`），
   后台运行，日志留文件。
2. `GET http://127.0.0.1:8188/system_stats` 确认 API 通，记录版本与显存。
3. `GET /object_info` 确认 GGUF 相关节点存在（UnetLoaderGGUF、
   CLIPLoaderGGUF 等），记录实际节点名；若 GGUF 节点加载失败，
   把 ComfyUI 启动日志里的报错原文记入 STATUS 并停在此处推送。

> 补充（2026-12-11 CP1 回执后）：ComfyUI-MuseTalk_FSH 因缺 mmpose
> 导入失败是已知无关问题，本任务不用 MuseTalk，**忽略该报错继续**，
> 不要为它安装任何依赖。判断标准只有两条：API 可访问、GGUF 节点已注册，
> 两条都满足即 CP1 通过。其他无关节点的导入失败同理，记录后继续；
> 只有 GGUF 节点或 Wan/H3 相关节点加载失败才停下报告。

## CP2 MiniMax H3 现有模型冒烟测试

用 models 里现有的 H3 文件组图生视频工作流（经 API 提交，不用界面手点）：

- unet：`MiniMax-H3-FL2VA-Pruned-Q4_K_M.gguf`
- 文本编码器：`qwen3vl-32B-MiniMax-H3-Q2_K.gguf`（GGUF 版，优先用它省显存）
- VAE：`minimax_h3_video_vae_fp16.safetensors`
- LoRA：`minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors`（按其 8 步设定采样）

测试图：用 PIL 程序画一张 720×1280 简单场景图（纯色背景+圆形头+矩形身体的
小人即可），存到 ComfyUI input 目录。提示词用英文描述小人挥手、镜头缓推。
分辨率先用该模型原生支持的竖屏档（以节点可选值为准，记录实际值），时长约 5 秒。

记录：工作流 JSON 存 `tasks/task102-h3-workflow.json` 提交；
生成耗时、峰值显存（nvidia-smi 采样）、输出文件路径与大小；
用 ffmpeg 抽 3 帧预览存 `tasks/task102-h3-frame1..3.jpg` 提交。
若 H3 工作流组不起来（缺节点/参数对不上），把卡点原文记入 STATUS，
**不要在此处死磕超过 3 次尝试**，直接进 CP3，H3 线留待后续任务。

## CP3 下载 Wan 2.2 模型套件（走镜像）

huggingface.co 本机超时。先测 `https://hf-mirror.com` 可达性；
不通再试走本机代理 `http://127.0.0.1:10808`（环境变量方式，不改系统设置）；
两者都不通则停下推送 STATUS，等用户处理。

下载清单（先在镜像上核对仓库文件列表，文件名以仓库实际为准，
量级对不上就停下报告，不要下错文件）：

> 修正（2026-12-11 CP3 回执后）：初版把主权重仓库写成
> city96/Wan2.2-I2V-A14B-GGUF 是错的（city96 只做 GGUF 节点），
> 该仓库不存在，镜像返回 401 属正常。正确来源见下表。
> 另注意：I2V-A14B 用的是 Wan 2.1 VAE（约 254 MB），不是 wan2.2_vae
> （那是 TI2V-5B 的），不要下错。

| 文件 | 来源仓库 | 放到 |
| --- | --- | --- |
| Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf（约 10 GiB，在 HighNoise/ 子目录） | QuantStack/Wan2.2-I2V-A14B-GGUF | models/diffusion_models/ |
| Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf（约 10 GiB，在 LowNoise/ 子目录） | 同上 | models/diffusion_models/ |
| Wan2.1_VAE.safetensors（约 254 MB，在 VAE/ 子目录） | 同上 | models/vae/ |
| umt5-xxl-encoder-Q5_K_M.gguf（约 4–5 GiB） | city96/umt5-xxl-encoder-gguf；若 401 改下 Comfy-Org/Wan_2.2_ComfyUI_Repackaged 的 split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors（约 6.7 GiB） | models/text_encoders/ |
| wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors | lightx2v/Wan2.2-Distill-Loras（文件名以仓库列表为准，找 i2v + 4steps + high_noise） | models/loras/ |
| wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors | 同上（i2v + 4steps + low_noise） | models/loras/ |

QuantStack 仓库若也 401，备选 bullerwins/Wan2.2-I2V-A14B-GGUF
（扁平文件名 wan2.2_i2v_high_noise_14B_Q5_K_M.gguf /
wan2.2_i2v_low_noise_14B_Q5_K_M.gguf）。两个仓库都下不了再停下报告。

下载工具不限（curl / aria2 / huggingface_hub + HF_ENDPOINT 指向镜像），
要求断点续传。逐个记录：实际文件名、字节数、下载耗时、D 盘剩余空间。
全部下完后重启 ComfyUI，确认 /object_info 或模型列表能看到新文件。

## CP4 Wan 2.2 冒烟测试

原生节点组图生视频工作流（UnetLoaderGGUF ×2 高/低噪声专家 +
CLIPLoaderGGUF 加载 umt5 + VAELoader + WanImageToVideo + 双 KSampler 分段采样，
LightX2V 4 步 LoRA 分别挂高/低噪声专家，CFG 1）：

- 测试图与提示词同 CP2
- 分辨率 480×832（竖屏），81 帧，16 fps（约 5 秒）
- 记录：工作流 JSON 存 `tasks/task102-wan-workflow.json` 提交；
  生成耗时、峰值显存、输出路径大小；抽 3 帧
  `tasks/task102-wan-frame1..3.jpg` 提交
- 若 OOM：先把分辨率降到 384×672 重试一次并记录；仍 OOM 则停下报告，
  不要自行换量化等级重下模型

> 补充（2026-12-11 CP4 首次回执后）：UMT5 tokenizer 加载报
> `cannot import name 'builder' from 'google.protobuf.internal'`，
> 这是内置 Python 里 sentencepiece 与 protobuf 版本不兼容的已知问题，
> 按下面顺序处理，不要停在此处：
> 1. 先记录内置 Python 里 sentencepiece 与 protobuf 的当前版本；
> 2. 启动 ComfyUI 时加环境变量 `PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python`
>    重试 CP4；
> 3. 仍失败则用内置 Python 执行
>    `python_embeded\python.exe -m pip install --upgrade sentencepiece`，
>    记录升级前后版本，再重试；
> 4. 还失败再试 `pip install protobuf==3.20.3`（降级前记录原版本，
>    这是可逆操作），重试；
> 5. 三步都失败才停下，把每步的报错原文记入 STATUS 推送。
> 注意只动 ComfyUI 内置 Python 的环境，不要动系统 Python。

## STATUS 格式

`tasks/TASK-102-STATUS.md`，按 CP1–CP4 分节，每节记真实结果与报错原文，
最后一节「结论」：两个引擎各自是否跑通、单镜耗时、显存峰值。
