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

## CP2 · 未执行

CP1 阻塞，未检查或更新 ComfyUI-GGUF 的 git 版本，未进行 LoRA 对比复测。

## CP3 · 未执行

停止时服务和 ComfyUI 已在上述地址后台监听。CP3 未验收，Wan 端到端流程仍待通过。
