# TASK-121 东北民间故事 EP03《五大仙争老大，狐狸跳起来赢了》

## CP1 成片交付与验收

- 重启后 Windows 识别 C 盘系统管理分页文件及 D 盘 32768 MiB 分页文件，提交上限升至 73.93 GiB。首镜 task-e973f50adfbd458a 使用原 GPU 配置在 196.83 秒内完成。全批次采样到的最大提交内存为 58.189 GiB，C 盘当时空余 10.426 GiB。上次 C 盘扩容试验的上限为 51.468 GiB。此次模型加载、采样和 VAE 解码均完成，批次未再崩溃。内存采样日志保留在本机 __pycache__/task121-post-reboot.csv。
- MiniMax H3 原配置 480×832、8 步、24 fps，无源音轨。28 镜均为 73 帧并逐镜通过解码。第 11 镜补拍保留「比一场！」，第 21 镜补拍让冰片清晰可辨，采用 task-e13fa9243ba44bdd 和 task-01747d84ba484ecb。其他原有提示框抽查保留。[28 镜中帧预览](TASK-121-preview.jpg)
- episodes/五大仙争老大/ne03-sfx.mp4 共 98506885 字节，Lanczos 放大、轻锐化、硬切，H.264 CRF20，1080×1920，24 fps，1675 帧，69.791667 秒。FFmpeg 完整解码零错误，无烧录字幕、无旁白。
- 逐镜铺设雪地脚步、争吵声、鸡狗、鼓、冰片、欢呼与风声。录音来源包括 Mixkit [雪地](https://mixkit.co/free-sound-effects/discover/snow/)、[鸡叫](https://mixkit.co/free-sound-effects/discover/chicken/)、[冰块](https://mixkit.co/free-sound-effects/discover/ice/)和[鼓](https://mixkit.co/free-sound-effects/discover/drum/)。AAC 48 kHz 双声道音轨与视频同长，峰值 −12.06 dBFS，逐镜 RMS −39.55 至 −28.49 dBFS。
- episodes/五大仙争老大/ne03.srt 共 28 条，逐句匹配原文且与切点一致。成片和字幕按标题硬链接归档，文件接口下载均 HTTP 200，逐字节匹配。
- 两队列空闲后 ComfyUI POST /free 返回 200。可用内存 7.03 → 19.90 GiB，显存占用 13579 → 977 MiB，封装服务 healthz 200。

## 历史排查记录

## 首镜阻塞，成片待续

- 核对任务指定的旧编号 EP02 分镜共 28 张，按原顺序归档到 episodes/五大仙争老大/分镜。
- 已生成 episodes/五大仙争老大/ne03.srt。28 句按原文、314 个汉字计时，标点不计，每镜至少 1.8 秒，按 24 fps 对齐。计划时长 69.791667 秒，尚无成片可做切点验收。
- 逐镜立体声音效初混保存在本机 __pycache__/121edit/fx.wav，48 kHz，峰值 −12.00 dBFS。场景音包括雪地脚步、人群、鸡狗、鼓、冰片和风声，尚未合成进视频。
- 首镜以任务指定的 MiniMax H3、480×832、8 步、24 fps、无音轨提交。task-698360c306fa4493 在 65.30 秒失败。封装服务按原有流程启动 ComfyUI 后，以相同设置重试。task-6abdefda6b694b01 在 100.38 秒再次失败。两次均无首镜输出。过程日志为 __pycache__/task121-progress.jsonl。
- 客户端两次报错均为 `<urlopen error [WinError 10061] 由于目标计算机积极拒绝，无法连接。>`。service/comfyui.log 记录 `Windows fatal exception: access violation`，重试时堆栈包含 PyTorch 的 torch.nn.Module convert/_apply。检查系统日志未发现此次故障同时间段的 Windows 资源耗尽事件 2004，暂未确认根因。
- 封装服务 healthz 返回 HTTP 200，Lowpoly-Video-Studio 后台计划任务为 Running。ComfyUI 8188 无法连接，/free 无法调用。退出后测得可用内存 17.91 GiB、显存占用 1704 MiB。
- 依仓库规则暂停。28 镜生成、ne03-sfx.mp4 合成及全片解码自检均待完成。

## 手动启动后复试

- 通过 Windows 计划任务 Lowpoly-Video-Studio 启动两项服务，确认 8188 接口正常且队列为空后再提交。第 1 镜 task-2568b38475294a0f 于 70.20 秒后返回 WinError 10061，仍无镜头文件。ComfyUI 日志再次报 Windows fatal exception: access violation，堆栈包含 ComfyUI-GGUF ops.py 第 58 行与 model_use_more_vram。
- 故障后已通过同一计划任务恢复服务。封装服务 healthz 正常，ComfyUI 队列为 0，可用内存 16.91 GiB、显存占用 1510 MiB。生成仍暂停在首镜，待解决模型加载崩溃。

## GPU 崩溃排查

- 原任务 GPU 推理在 GGUF 权重设备迁移时反复触发 Windows access violation。动态显存关闭、异步迁移关闭、临时运行库替换和 CUDA 分配器切换均未通过首镜。CPU 编码曾用于定位故障，按用户要求已撤回，保留原 GPU 配置。
- 写时复制映射试验 task-64248326223848ed 在 UnetLoaderGGUF 报 WinError 1455（页面文件太小，无法完成操作）。该次观测 C 盘仅余约 2.1 GiB，唯一分页文件在 C 盘，D 盘约余 60 GiB。1455 是已确认的阻塞，尚不能据此断定先前 access violation 的根因。当前进程无管理员权限，未更改系统分页文件。
- GGUF 加载器、便携 Python 运行库以及 ComfyUI 启动参数均已恢复试验前版本。恢复服务后 ComfyUI 队列为零，封装服务正常。首镜无输出，ne03.srt 及音效初混仍在，28 镜与成片验收待续。

## 清理 C 盘后使用原 GPU 参数复测

- C 盘起始空余 13.97 GiB。提交内存从 25.55 / 37.71 GiB 起步。自动扩展分页文件后，采到的峰值为 51.452 / 51.468 GiB，C 盘仅余 0.243 GiB。采样记录位于本机 __pycache__/task121-cleanup-trial.csv。
- task-6bb213e8036040c5 首次通过前次崩溃的模型装载阶段，并完成 8/8 步采样。最终载入 VAE 解码时 ComfyUI 报 access violation，服务任务失败，未生成镜头。为避免 C 盘逼近耗尽时继续提交，已停止批量客户端。原 GPU 配置保留。
- 当前仍需扩大分页文件所在盘的可用空间，优先在 D 盘增加分页文件，再用同样参数复测首镜。提交内存接近耗尽已实测，尚未验证扩容后能否完成解码。
