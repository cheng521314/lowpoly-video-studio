# TASK-101 本地生视频服务环境盘点（只读检查，不安装不修改）

## 背景

计划在本机搭建一个本地视频生成服务：ComfyUI + Wan 2.2 图生视频模型，
外面包一层兼容 Seedance（火山方舟）接口风格的 API 服务，通过 Tailscale
供远程的 Orion 调用。本任务只做环境盘点，为后续搭建任务提供依据。

## 铁律

- **只读**：不安装、不升级、不删除、不改任何配置、不启动/停止任何服务
  （ComfyUI 若未运行，不要启动它；若正在运行，只记录）。
- 不记录任何密钥、token、密码；Tailscale 只记录机器名、tailnet 名和
  100.x 地址（这是内网地址，可以记录）。
- 检查不到的项写「未发现」或「无法确认」，不要猜。
- 结果写入 `tasks/TASK-101-STATUS.md`，完成后 commit + push 到本仓库。

## 检查清单

### 1. 硬件与系统
- GPU 型号、显存、驱动版本、CUDA 版本（nvidia-smi）
- 内存总量；每个盘符的总量与剩余空间
- Windows 版本

### 2. Python 与工具链
- 所有 Python 安装：路径 + 版本（where python / py -0p）
- pip 版本；是否有 uv / conda
- git、ffmpeg、Node.js：路径 + 版本（没有写未发现）
- Docker / WSL：是否安装、版本

### 3. ComfyUI（重点）
- 安装位置（完整路径）、是 portable 版还是 git clone、版本或最近提交
- 启动方式：启动脚本路径与内容要点（监听地址/端口参数，如 --listen --port）
- 当前是否在运行、监听端口
- custom_nodes 清单（目录名即可），特别标注是否存在：
  ComfyUI-GGUF、ComfyUI-WanVideoWrapper、ComfyUI-VideoHelperSuite、
  ComfyUI-Manager、rgthree-comfy、ComfyUI-KJNodes
- models 目录盘点：按子目录（diffusion_models / unet、vae、text_encoders / clip、
  loras、checkpoints、controlnet 等）列出已有模型文件名与大小；
  特别标注任何 Wan 系列模型（wan2.1 / wan2.2、t2v / i2v / ti2v、fp8 / gguf）、
  umt5 文本编码器、wan vae、LightX2V LoRA
- models 目录总大小、所在盘剩余空间
- 是否有 extra_model_paths.yaml 指向其他位置的模型

### 4. 其他视频/图像模型资产
- ComfyUI 之外，磁盘上是否还有其他模型目录（如 SD WebUI、Fooocus、
  独立的 Wan / Hunyuan / LTX 模型文件），位置与大小

### 5. Tailscale（重点）
- 是否安装、版本、服务是否在运行
- 登录状态、tailnet 名称、本机机器名（MagicDNS 名）、100.x 地址
- `tailscale status` 输出要点（同 tailnet 里还有哪些设备，只记名字）
- 是否用过 tailscale serve / funnel

### 6. 网络可达性（只测连通，不下载大文件）
- huggingface.co、github.com、pypi.org 是否可达（curl -I 或等效方式，记录状态码/超时）
- 是否有代理软件在运行（只记名称，不记配置与密钥）

### 7. 端口与常驻服务
- 当前监听中的 TCP 端口清单（端口 + 进程名），标注哪些与 AI 服务相关
- 开机自启项里与 ComfyUI / Tailscale / 其他 AI 服务相关的

### 8. 已知资产复核（快速确认即可）
- Blender 路径与版本
- Qwen3-TTS 的位置与启动方式

## STATUS 报告格式

`tasks/TASK-101-STATUS.md`，按上面 1–8 节组织，每节用表格或清单，
最后一节「结论」：用一句话总结 ComfyUI 与 Tailscale 的可用状态，
以及搭建本地生视频服务还缺什么（只列事实，不做方案决策）。
