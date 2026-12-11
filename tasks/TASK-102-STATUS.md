# TASK-102 本地生视频引擎实测回执

## CP1 · ComfyUI 启动、API 与节点

两次 git pull --ff-only 直连均在约 21 秒后报 curl 28 与 fatal: expected flush after ref listing。使用单次命令代理参数 git -c http.proxy=http://127.0.0.1:10808 pull --ff-only 同步成功，main 从 49a1050 快进至 726ff2f。

以 D:/ComfyUI_windows_portable 为工作目录，隐窗后台启动：

```powershell
& 'D:/ComfyUI_windows_portable/python_embeded/python.exe' -s ComfyUI/main.py --windows-standalone-build --disable-auto-launch --listen 127.0.0.1 --port 8188
```

启动日志保存在仓库本地的 __pycache__/task102-comfy.stdout.log 与 __pycache__/task102-comfy.stderr.log。首次查询时端口尚未就绪，返回「由于目标计算机积极拒绝，无法连接。 (127.0.0.1:8188)」。初始化完成后，GET /system_stats 与 GET /object_info 均返回有效 JSON。

- ComfyUI 0.45.6，Python 3.13.14，PyTorch 2.14.1+cu130。
- RTX 5060 Ti，系统报告显存总量 17,102,864,384 B，查询时空闲 15,911,092,224 B。
- PID 37500，仅监听 127.0.0.1:8188。
- GGUF 节点已注册，包括 UnetLoaderGGUF、UnetLoaderGGUFAdvanced、CLIPLoaderGGUF、DualCLIPLoaderGGUF、TripleCLIPLoaderGGUF、QuadrupleCLIPLoaderGGUF。
- 启动日志另提示 Installed comfy-kitchen version 0.2.40 is lower than the recommended version 0.2.41.

### 未覆盖的启动错误

GGUF 导入成功，但 ComfyUI-MuseTalk_FSH 节点导入失败。以下为启动日志原文。

```text
[WARNING] Traceback (most recent call last):
  File "D:\ComfyUI_windows_portable\ComfyUI\nodes.py", line 2276, in load_custom_node
    module_spec.loader.exec_module(module)
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^
  File "<frozen importlib._bootstrap_external>", line 1023, in exec_module
  File "<frozen importlib._bootstrap>", line 488, in _call_with_frames_removed
  File "D:\ComfyUI_windows_portable\ComfyUI\custom_nodes\ComfyUI-MuseTalk_FSH\__init__.py", line 1, in <module>
    from .nodes import MuseTalk,LoadVideo,PreViewVideo,CombineAudioVideo,MuseTalkRealTime
  File "D:\ComfyUI_windows_portable\ComfyUI\custom_nodes\ComfyUI-MuseTalk_FSH\nodes.py", line 3, in <module>
    from .inference import MuseTalk_INFER
  File "D:\ComfyUI_windows_portable\ComfyUI\custom_nodes\ComfyUI-MuseTalk_FSH\inference.py", line 14, in <module>
    from mmpose.apis import init_model
ModuleNotFoundError: No module named 'mmpose'

[WARNING] Cannot import D:\ComfyUI_windows_portable\ComfyUI\custom_nodes\ComfyUI-MuseTalk_FSH module for custom nodes: No module named 'mmpose'
```

首次 CP1 回传时按旧版文档停下。同步到 eb895fb 后，补充条款明确忽略 MuseTalk 导入失败。复核 GET /system_stats 返回 0.45.6，GET /object_info 确认 UnetLoaderGGUF 与 CLIPLoaderGGUF 已注册。两项标准均满足，**CP1 通过**。ComfyUI 保持本机监听。

## CP2 · MiniMax H3 冒烟通过

通过 CP1 后首次提交成功。用 PIL 绘制 720×1280 小人图，写入 D:/ComfyUI_windows_portable/ComfyUI/input/task102-stickman.png。调用本机 POST /prompt，工作流见 task102-h3-workflow.json。返回 prompt_id de36a027-37dc-4317-a9bb-013748de9a31，node_errors 为空，history 状态为 success。

按本机现有 H3 竖屏示例选 352×608，8 步采样，124 帧、24 fps。服务日志耗时 164.47 秒，从 API 提交到轮询取回结果为 165.743 秒。约每两秒用 nvidia-smi 采样，整卡显存峰值 15,844 MiB。

本地成片 D:/ComfyUI_windows_portable/ComfyUI/output/task102/h3_00001_.mp4，160,865 B。ffprobe 验证 352×608、124 帧、24 fps、5.166667 秒。FFmpeg 在 0.25、2.50、4.75 秒各抽取一张 JPG。三张图可见抬起的手臂改变角度、人物逐渐变大，与挥手及缓推指令相符。

## CP3 · 镜像可达，指定 Wan 主权重仓库阻塞

CP2 已推送（71750fa）。curl HEAD 直连 https://hf-mirror.com/ 返回 HTTP 200。按任务表从镜像的 /api/models/.../tree/main 路径核对。D 盘在检查时剩余 56,650,436,608 B。

| 核对项 | 镜像实测 |
| --- | --- |
| city96/Wan2.2-I2V-A14B-GGUF | HTTP 401，无法列出两个高／低噪声 Q5_K_M GGUF，实际文件名和大小无法确认。 |
| city96/umt5-xxl-encoder-gguf | HTTP 200，umt5-xxl-encoder-Q5_K_M.gguf 为 4,145,878,880 B。 |
| Comfy-Org/Wan_2.2_ComfyUI_Repackaged | HTTP 200，split_files/vae/wan2.2_vae.safetensors 为 1,409,400,960 B。 |
| lightx2v/Wan2.2-Distill-Loras | HTTP 200，目录列出 wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors（634,645,944 B）与 wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors（739,472,104 B），名称与清单示意有差异。 |

用进程级 HTTPS_PROXY=http://127.0.0.1:10808 重试指定主权重仓库。镜像首次响应重定向 HTTP 308，curl 跟随跳转后及原站同一仓库目录均返回以下响应。

```text
{"error":"Invalid username or password."}
HTTP 401
```

401 只证明本次请求无法读取目录，仓库是否存在或需要额外权限无法确认。按文档在下载前停止，未下载任何模型，未重启 ComfyUI。

### CP3 修订清单复核

拉取修订提交 79d7347。hf-mirror 首页 HEAD 返回 200。以下六个目录项均在镜像 API 查到（HTTP 200），因此无需使用 401 备选仓库。

| 仓库与实际路径 | 目录报告字节数 | 目标子目录 |
| --- | ---: | --- |
| QuantStack/Wan2.2-I2V-A14B-GGUF 的 HighNoise/Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf | 10,792,055,296 | diffusion_models |
| 同仓库 LowNoise/Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf | 10,792,055,296 | diffusion_models |
| 同仓库 VAE/Wan2.1_VAE.safetensors | 253,815,318 | vae |
| city96/umt5-xxl-encoder-gguf 的 umt5-xxl-encoder-Q5_K_M.gguf | 4,145,878,880 | text_encoders |
| lightx2v/Wan2.2-Distill-Loras 的 wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors | 634,645,944 | loras |
| 同仓库 wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors | 739,472,104 | loras |

传输步骤与结果：

1. curl 使用 --continue-at - 从 hf-mirror 下载 HighNoise，直连传输缓慢，切换工具前约 68.6 MB。直连 16 MiB 区间抽查报 curl: (28) Operation timed out after 20156 milliseconds with 3258639 out of 16777216 bytes received。
2. 本机代理可完成首个 16 MiB 区间，中段区间报 curl: (28) Operation timed out after 18064 milliseconds with 159107 out of 16777216 bytes received。
3. 以 aria2 --continue=true、8 路连接经本机代理续传同一个镜像 URL。下载跳转至 Hugging Face 的文件 CDN。多个连接报 errorCode=5 Too slow Downloading speed: 8368 <= 10240(B/s), host:us.aws.cdn.hf.co。最后只剩 1 路，14:18:49 显示 463 MiB（4%）、50 KiB/s，预计该文件仍需 55 小时 39 分钟。停止该次传输，保留 D:/ComfyUI_windows_portable/ComfyUI/models/diffusion_models/ 中的 HighNoise .part 和 .part.aria2 断点。分段写入产生的文件长度不代表已下载字节数。
4. VAE 另用官方 huggingface_hub，HF_ENDPOINT 指向同一镜像并经本机代理。临时 .incomplete 文件持续为 0 B，停止该次运行。其余四件未开始传输。

停止时 D 盘剩余 47,158,059,008 B。没有文件达到目录报告的长度，未发布任何 .part 为正式权重，未重启 ComfyUI。CP3 因大文件链路反复超时、传输降速和连接中止而停下，未切换模型来源。

### CP3 完成 · 魔搭手动下载核验

用户完成浏览器下载。魔搭 ModelScope 的公开目录及六个文件链接已核对，归档目录为 D:/ComfyUI_windows_portable/ComfyUI/models/。下表六个文件名、目录与目录所报字节数一致，合计 27,357,922,838 B。三个 GGUF 文件头为 GGUF v3，三个 safetensors 的 JSON 头及张量偏移与文件长度一致。未记录浏览器下载耗时。核验时 D 盘剩余 29,318,516,736 B。

| 相对 models 的路径 | 核验字节数 |
| --- | ---: |
| `diffusion_models/Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf` | 10,792,055,296 |
| `diffusion_models/Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf` | 10,792,055,296 |
| `vae/Wan2.1_VAE.safetensors` | 253,815,318 |
| `text_encoders/umt5-xxl-encoder-Q5_K_M.gguf` | 4,145,878,880 |
| `loras/wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors` | 634,645,944 |
| `loras/wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors` | 739,472,104 |

[QuantStack 魔搭仓库](https://modelscope.cn/models/QuantStack/Wan2.2-I2V-A14B-GGUF/files) · [city96 魔搭仓库](https://modelscope.cn/models/city96/umt5-xxl-encoder-gguf/files) · [LightX2V 魔搭仓库](https://modelscope.cn/models/lightx2v/Wan2.2-Distill-Loras/files)

按原参数重启 ComfyUI。GET /system_stats 返回 0.45.6，PID 50732 只监听 127.0.0.1:8188。GET /object_info 的 UnetLoaderGGUF、CLIPLoaderGGUF、VAELoader 和 LoraLoaderModelOnly 均已列出对应的新文件。CP3 通过。

## CP4 · Wan 提交后在 tokenizer 导入处阻塞

CP3 提交 95ad016 已推送。沿用 CP2 的 task102-stickman.png 和完整英文提示词。工作流 task102-wan-workflow.json 采用 480×832、81 帧、16 fps、CFG 1。高、低噪声专家分别挂对应的 4 步 LightX2V LoRA，用 Euler/simple 分别采样第 0–2 步和第 2–4 步。

POST /prompt 接受工作流，node_errors 为空，任务 ID f1c9b6d8-9f08-464e-93a8-cb85ea6d7e0f。GET /history 显示节点 5 CLIPLoaderGGUF 执行错误。日志原文如下。

```text
ImportError: cannot import name 'builder' from 'google.protobuf.internal' (D:\ComfyUI_windows_portable\python_embeded\Lib\site-packages\google\protobuf\internal\__init__.py)
ImportError: Please make sure sentencepiece and protobuf are installed.
pip install sentencepiece protobuf
```

内置 Python 的 find_spec 能定位 sentencepiece 和 google.protobuf。错误来自 sentencepiece_model_pb2.py 导入 google.protobuf.internal.builder，加载 UMT5 GGUF tokenizer 时中止。服务日志 9.45 秒，API 提交至取回失败状态 10.513 秒，整卡显存采样峰值 2,303 MiB，仅代表失败前的加载。本次未到采样阶段，也未触发 OOM。按任务在未覆盖的依赖错误处停止，未换编码器或安装依赖。没有输出视频或预览帧。

### CP4 补充 · UMT5 tokenizer 三步兼容重试

同步任务文档 f101011。ComfyUI 内置 Python 初始为 sentencepiece 0.2.2、protobuf 3.19.6。用同一份 480×832、81 帧、16 fps 工作流重试，每次都由 API 接收、随后在节点 5 CLIPLoaderGGUF 导入阶段失败。

| 顺序 | 操作及版本 | 任务 ID | 服务器日志中的底层报错原文 | API 耗时／失败前采样峰值 |
| --- | --- | --- | --- | --- |
| 1 | 仅在启动进程设置 PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python，版本 0.2.2／3.19.6 | f4de5903-e329-439e-bfdf-6c6cdec9ab1d | `ImportError: cannot import name 'builder' from 'google.protobuf.internal'` | 10.487 秒／1,999 MiB |
| 2 | 内置 Python 执行 pip install --upgrade sentencepiece，0.2.2 → 0.2.3，protobuf 保持 3.19.6，并保留本次启动变量 | cf7b6852-fc25-4b7f-b33d-58d3ee9b1f6c | `ImportError: cannot import name 'runtime_version' from 'google.protobuf'` | 10.535 秒／2,035 MiB |
| 3 | 内置 Python 执行 pip install protobuf==3.20.3，3.19.6 → 3.20.3，sentencepiece 保持 0.2.3，并保留本次启动变量 | ee7813d1-c04d-4f1b-ba8c-1b378e259d1a | `ImportError: cannot import name 'runtime_version' from 'google.protobuf'` | 12.451 秒／2,085 MiB |

三次 API 都把上述错误包装为 `Please make sure sentencepiece and protobuf are installed.`。第二步 pip 安装成功，但提示未能清理临时目录 `~entencepiece`。第三步 pip 安装成功，并报告 `descript-audiotools 0.7.2 requires protobuf<3.20,>=3.9.2, but you have protobuf 3.20.3 which is incompatible.`。直接导入 sentencepiece_model_pb2 也复现第三步的 runtime_version 错误。

当时仅修改了 ComfyUI 内置 Python，测试结束时其中的版本为 sentencepiece 0.2.3、protobuf 3.20.3。三步均未进入采样，也未触发 OOM。日志位于本地 `__pycache__/task102-wan-{pure-python,sentencepiece,protobuf3203}.stderr.log`。

### CP4 完成 · 隔离 tokenizer 依赖后生成视频

收到自行修复的授权后，用实际 UMT5 GGUF 和原 `ComfyUI-GGUF` loader 验证 `sentencepiece 0.2.2` 搭配 `protobuf 3.20.3` 可加载 tokenizer，词表为 256,384，并成功编码样本文本。0.2.2 的生成代码使用 3.19.6 缺少的 `google.protobuf.internal.builder`。0.2.3 的生成代码改为导入 `google.protobuf.runtime_version`，3.19.6 和 3.20.3 均缺少该模块。

已将共享的 ComfyUI 内置 Python 恢复为 `sentencepiece 0.2.2` 和 `protobuf 3.19.6`，满足 `descript-audiotools` 对 protobuf 的版本范围。Wan 测试进程以内置 Python 加载本地 `__pycache__/wan-tokenizer-compat/wheel` 中的 `sentencepiece 0.2.2` 和 `protobuf 3.20.3`。重启此测试实例时，确认 8188 已空闲，再从仓库根目录执行 `D:/ComfyUI_windows_portable/python_embeded/python.exe -B -s __pycache__/task102-wan-launch.py --windows-standalone-build --disable-auto-launch --listen 127.0.0.1 --port 8188`。常规启动会使用共享环境。

沿用已提交的 `task102-wan-workflow.json`。本机 API 任务 `395a8e3a-3894-4067-9e93-6310147471c5` 的 history 为 `success`，两段采样完成，无 OOM。ComfyUI 日志记录 250.71 秒，从 API 提交至取回结果为 251.663 秒。以约两秒间隔采样，整卡显存峰值为 14,544 MiB。

输出为 `D:/ComfyUI_windows_portable/ComfyUI/output/task102/wan_00001_.mp4`，339,849 B。ffprobe 解码计数确认 H.264、480×832、81 帧、16 fps、5.062012 秒。在 0.25、2.50、4.75 秒抽取 `task102-wan-frame1.jpg`、`task102-wan-frame2.jpg`、`task102-wan-frame3.jpg`。三张图中前臂角度变化，人物在画面中逐渐放大。

服务日志 `__pycache__/task102-wan-overlay.stderr.log` 有 331 条 `lora key not loaded` 警告，例如 `diffusion_model.blocks.0.diff_m`。本次生成成功，两个 LightX2V LoRA 的全部参数是否生效仍待核验。

## 结论

CP1 至 CP4 已完成。H3 单镜服务耗时 164.47 秒，采样显存峰值 15,844 MiB。Wan 2.2 单镜服务耗时 250.71 秒，采样显存峰值 14,544 MiB，输出已验证。Wan 日志记录了部分 LoRA 键未加载的警告。
