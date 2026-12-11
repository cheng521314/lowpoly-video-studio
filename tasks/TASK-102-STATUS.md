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

CP1 的节点失败专条只说明 GGUF 导入失败的处理，未说明如何处理另一个自定义节点导入失败。按任务铁律在 CP1 回传后停止。ComfyUI 保持本机监听，未安装或更新依赖。

## CP2 · 待执行

H3 工作流尚未开始，尝试次数为 0。

## CP3 · 待执行

未开始测试镜像或下载 Wan 权重。

## CP4 · 待执行

未开始 Wan 工作流验证。

## 结论

ComfyUI API 与 GGUF 节点可用，MuseTalk 节点因缺少 mmpose 导入失败。H3 与 Wan 均尚未实测，暂无单镜耗时及峰值显存。
