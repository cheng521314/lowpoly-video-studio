# TASK-103 回执

## CP1 · 服务已启动，Wan 任务在工作流构建处失败

- 同步至 `5551e85`，完整阅读 `AGENTS.md` 和任务文档。确认 Tailscale 网卡地址为 `100.123.190.57`。
- 用系统 Python 3.10.11 生成凭据并写入本机 `E:/aiWork/火柴人视频制作/lowpoly-video-studio/service/config.json`。补充 `.gitignore`，并用 `git check-ignore` 确认覆盖配置、服务日志、ComfyUI 日志与本地任务及输出目录。服务 stdout 保存在本地 `__pycache__/task103-service.stdout.log`，stderr 保存在 `service/service.log`。
- 用 ComfyUI 内置 Python 和本地 wheel 对 `D:/ComfyUI_windows_portable/compat-site` 执行 `pip install --target`。安装返回 `Successfully installed protobuf-3.20.3 sentencepiece-0.2.2`。pip 提示 `descript-audiotools` 要求 protobuf `<3.20`，另行核验共享环境仍是 `sentencepiece 0.2.2` 和 `protobuf 3.19.6`。配置的 `compat_pythonpath` 指向独立目录。
- 确认旧 ComfyUI 队列空闲后停止 TASK-102 实例 PID 4160。用系统 Python 3.10.11 后台启动仓库的 `service/server.py`。监听核验显示封装服务 PID 9708 只绑 `100.123.190.57:8790`，由服务启动的 ComfyUI 0.45.6 PID 31924 只绑 `127.0.0.1:8188`。开机自启未设。
- 本地 curl 直连 Tailscale 地址，`GET /healthz` 返回 HTTP 200 `{"ok": true}`，无认证头的任务 POST 返回 HTTP 401 `{"error": "unauthorized"}`。
- 按文档使用 TASK-102 英文挥手提示词、原测试图的 data URI 和 `role=first_frame`，以 `wan2.2-i2v`、`duration=5`、`ratio=9:16`、`resolution=480p` 提交。POST 返回 HTTP 200，任务 `task-0645d9c64cbc4b43` 进入 `queued` 后转为 `running`。从提交至 curl 取回 `failed` 为 20.36 秒。任务接口返回的原始错误如下。

```text
int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
```

`service/server.py:294` 在请求省略 `seed` 时将 `None` 写入任务记录，`service/server.py:135` 的 `task.get("seed", ...)` 随后取到 `None` 并调用 `int()`。本次在提交 ComfyUI 工作流之前失败，没有可下载的 MP4。`service/comfyui.log` 中 `lora key not loaded` 匹配为 0 条，本轮未进入 LoRA 加载阶段，因此无键名可摘录。

另一次只读探针用同一个内置解释器及服务传入的 `PYTHONPATH` 设置验证依赖解析。`sys.path` 未包含 `compat-site`，导入的 `google.protobuf` 仍为 3.19.6。当前 `python313._pth` 启动配置下，单独设置 `PYTHONPATH` 未让 overlay 生效。

按任务规定在该服务代码报错处停止，未修改服务源码、工作流或内置 Python 的启动配置。

### CP1 复测 · 修复版通过 seed 处理，尺寸校验失败

- 同步至 `fbc71ac` 并阅读任务补充。确认旧 ComfyUI 队列为空，停止服务 PID 9708 和 ComfyUI PID 31924。保留本机配置及已安装的 overlay，用系统 Python 3.10.11 启动新服务 PID 22508。此次服务使用 `service/comfy_bootstrap.py` 启动 ComfyUI，监听 PID 40976。核验监听仍为 `100.123.190.57:8790` 和 `127.0.0.1:8188`。本地 curl 重验 `GET /healthz` 返回 HTTP 200，无认证头的任务 POST 返回 HTTP 401。
- 沿用 CP1 请求提交 `wan2.2-i2v`，`duration=5`、`ratio=9:16`、`resolution=480p`，使用原英文提示词和原测试图的 data URI。任务 `task-af1983ad5bfc4c2a` 从 `queued` 转为 `running`，在提交后 16.23 秒取回 `failed`，API 错误原文为 `HTTP Error 400: Bad Request`。输入图已上传，ComfyUI 已收到工作流，原 `seed` 崩溃未再发生。
- `service/comfyui.log` 的校验报错原文如下。

```text
[ERROR] Failed to validate prompt for output 15:
[ERROR] * WanImageToVideo 10:
[ERROR]   - Failed to convert an input value to a INT value: height, None, int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
[ERROR]   - Failed to convert an input value to a INT value: width, None, int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
[ERROR] Output will be ignored
```

`service/server.py:292–293` 将请求中省略的 `width` 和 `height` 存为 `None`，而 `service/server.py:130–131` 在键存在时取其值，覆盖了 `480p`、`9:16` 对应的 480×832。ComfyUI 在校验阶段拒绝工作流。本轮未进入 tokenizer 或 LoRA 加载，没有可摘录的 LoRA 键、MP4 或 ffprobe 结果。按任务规定停下，服务源码与工作流均未修改。

### CP1 通过 · Wan 启动、生成与下载

同步至 `343e014`。该提交将尺寸覆盖改为 `task.get("width") or w` 与 `task.get("height") or h`，省略尺寸时使用 `480p`、`9:16` 的映射。停止服务 PID 22508 和空闲的 ComfyUI PID 40976，重启后服务 PID 7796 仅绑定 `100.123.190.57:8790`，bootstrap 拉起的 ComfyUI PID 37328 仅绑定 `127.0.0.1:8188`。`GET /healthz` 返回 HTTP 200 `{"ok": true}`，无认证头的 POST 返回 HTTP 401。

使用原英文提示词和原测试图的 data URI，提交 `wan2.2-i2v`、`duration=5`、`ratio=9:16`、`resolution=480p`。任务 `task-c709e39ec8f1422d` 从 `queued` 转为 `running` 和 `succeeded`。提交至取回成功状态耗时 267.47 秒，下载 `/files/task-c709e39ec8f1422d.mp4` 完成时为 267.50 秒，ComfyUI 日志记录执行 249.55 秒。下载副本与 `service/files/task-c709e39ec8f1422d.mp4` 的 SHA-256 一致。ffprobe 解码计数确认 H.264、480×832、81 帧、16 fps、5.062012 秒、252,294 B。该次成功加载 UMT5 并完成双段采样，未另改服务代码或工作流。

从服务重启后的 ComfyUI 日志统计到本次共有 331 条 `lora key not loaded`，与 TASK-102 的警告条数一致。前 10 条键名原文如下。

```text
diffusion_model.blocks.0.diff_m
diffusion_model.blocks.1.diff_m
diffusion_model.blocks.10.diff_m
diffusion_model.blocks.11.diff_m
diffusion_model.blocks.12.diff_m
diffusion_model.blocks.13.diff_m
diffusion_model.blocks.14.diff_m
diffusion_model.blocks.15.diff_m
diffusion_model.blocks.16.diff_m
diffusion_model.blocks.17.diff_m
```

## CP2 · GGUF 上游无更新

本机 `D:/ComfyUI_windows_portable/ComfyUI/custom_nodes/ComfyUI-GGUF` 在 `main`，工作区干净，HEAD 为 `6ea2651e7df66d7585f6ffee804b20e92fb38b8a`，提交时间 `2026-01-12T13:55:28+01:00`，主题 `Only include metadata on new comfy versions`。

已配置的 `ghproxy.net` 镜像远端查询超过 15 秒仍未返回，终止该查询。用原始 [GitHub 上游](https://github.com/city96/ComfyUI-GGUF) 执行 `git ls-remote`，确认 `refs/heads/main` 同为 `6ea2651e7df66d7585f6ffee804b20e92fb38b8a`。按无更新分支完成核查，无需拉取、重启、对比复测或回滚。LoRA 警告数和耗时沿用 CP1 实测。

## CP3 · 服务留在后台运行

- 服务 base URL 为 `http://100.123.190.57:8790`，PID 7796，`GET /healthz` 复验返回 HTTP 200 `{"ok": true}`。ComfyUI 0.45.6（PID 37328）仍只监听 `127.0.0.1:8188`，API 可用且队列为空。
- 本机配置为 `E:/aiWork/火柴人视频制作/lowpoly-video-studio/service/config.json`。复验 Git 已忽略该文件，且未跟踪。开机自启未设。
- CP1 已验证 Wan 任务生成、认证下载与视频规格，提交至下载完成 267.50 秒，记录 331 条 LoRA 未加载警告。CP2 查得 GGUF 与原始上游一致，无需更新或重跑。Orion 的远程实测留待凭据经安全渠道交接后进行。

### CP3 补充 · 部署 Orion 来源 IP 白名单

- 同步至 `267bf01`，在本机 `service/config.json` 设置 `trusted_ips` 为 `["100.83.154.33"]`，保留原有 Bearer key。配置文件继续由 Git 忽略。
- 仅重启封装服务，PID 从 7796 变为 36876，仍只监听 `100.123.190.57:8790`。ComfyUI 前后均为 PID 37328，仍只监听 `127.0.0.1:8188`。
- 本机 `GET /healthz` 返回 HTTP 200 `{"ok": true}`。从本机地址无认证访问任务查询接口返回 HTTP 401 `{"error": "unauthorized"}`。Orion 白名单来源的远程调用待实测。
