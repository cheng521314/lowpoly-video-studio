# TASK-103 本地生视频服务：Seedance 兼容封装 + Tailscale 访问

## 背景

TASK-102 两引擎均跑通：MiniMax H3（352×608，164 秒/镜，显存峰值
15,844 MiB）、Wan 2.2 I2V（480×832，251 秒/镜，峰值 14,544 MiB，
LightX2V LoRA 有 331 条键未加载警告待核）。本任务把引擎包成
Seedance 风格 API 服务，供远程 Orion 经 Tailscale 调用。
服务代码已由 Orion 写好在仓库 `service/`（server.py + 两个工作流模板
+ config.example.json），本任务只做部署与验收，不改服务代码逻辑；
发现代码 bug 把报错原文记入 STATUS 停下，不要自行改代码。

> 例外（2026-12-11 用户授权）：简单明确的代码错误（None 缺省处理、
> 拼写、参数名对不上这类一眼能定位的）可以自行修复，不用停下等 Orion：
> 修完把改动 diff 摘要和验证结果写进 STATUS 并随回传点 commit。
> 涉及逻辑结构、接口形状、安全边界（绑定地址、鉴权）的改动仍须停下报告。

## 铁律

- 按 CP1→CP3 推进，每到回传点更新 `tasks/TASK-103-STATUS.md`
  并 commit + push。
- **api_key 绝不进 git、绝不写进 STATUS**。config.json 只留在本机
  （确认 .gitignore 覆盖它，没覆盖先补上再 commit）。
- 服务只绑 Tailscale 地址 100.123.190.57:8790，不绑 0.0.0.0，
  不开 Funnel/公网。ComfyUI 继续只监听 127.0.0.1:8188。
- 文档没覆盖的情况停下写 STATUS 推送，不要换方案。

## CP1 部署并本地验收

1. 生成 api_key：`python -c "import secrets;print(secrets.token_urlsafe(32))"`，
   按 config.example.json 写 `service/config.json`（bind_host 用
   100.123.190.57，路径按本机实际）。确认 config.json 被 .gitignore 排除。
2. 兼容层：用 ComfyUI 内置 Python 建 overlay 目录
   `D:/ComfyUI_windows_portable/compat-site`，在其中装
   sentencepiece==0.2.2 与 protobuf==3.20.3
   （`python_embeded\python.exe -m pip install --target D:/ComfyUI_windows_portable/compat-site sentencepiece==0.2.2 protobuf==3.20.3`），
   不动内置环境原有版本。config 的 compat_pythonpath 指向它，
   服务拉起 ComfyUI 时会带 PYTHONPATH。
3. 若旧 ComfyUI 进程还在运行，先停掉它（让服务自己拉起带兼容层的实例），
   记录操作。用系统 Python 3.10 或 3.12 后台启动
   `service/server.py`，日志留 `service/service.log`（不进 git）。

> 补充（2026-12-11 CP1 首次回执后）：两个 bug 已由 Orion 修复并推送——
> seed 缺省转 int(None) 崩溃；内置 Python 忽略 PYTHONPATH，改用
> `service/comfy_bootstrap.py` 把兼容 overlay 插入 sys.path 再拉起 ComfyUI。
> 同步后停掉旧服务与旧 ComfyUI 进程，用新代码重启服务，
> 从 CP1 本地验收的任务提交一步继续。
4. 本地验收（curl 带 Authorization 头，key 从 config.json 读，
   不要把 key 打进 STATUS）：
   - `GET http://100.123.190.57:8790/healthz` 返回 ok
   - 无 key 请求任务接口返回 401
   - 提交一个 wan2.2-i2v 任务：content 里 text 用英文小人挥手提示词，
     image_url 用 data URI 形式传现有测试图
     `D:/ComfyUI_windows_portable/ComfyUI/input/task102-stickman.png`
     的 base64，role=first_frame，duration=5，ratio=9:16，resolution=480p
   - 轮询到 succeeded，下载 /files/<id>.mp4，ffprobe 验证
     480×832 / 81 帧 / 16fps，记录全程耗时
   - 从 ComfyUI 日志统计本次 LoRA 未加载警告条数，摘录 10 条
     未加载键名原文进 STATUS（供 Orion 诊断 331 条警告）

## CP2 ComfyUI-GGUF 节点版本核查

1. 记录 custom_nodes/ComfyUI-GGUF 的 git HEAD 与日期。
2. 若远端有更新：先记录当前 HEAD 以便回滚，git pull 后重启服务
   （连带 ComfyUI），重跑 CP1 的同一任务，比较 LoRA 警告条数与耗时；
   变差或报错则 checkout 回原 HEAD 并记录。
3. 无更新或 pull 失败（网络）：记录事实，跳过，不强求。

## CP3 留服务运行并回传

1. 确认服务与 ComfyUI 都在后台运行，healthz 正常。
2. STATUS 写明：服务 base URL（http://100.123.190.57:8790）、
   config.json 本机路径（不写 key）、开机自启是否已设（未设就写未设，
   本任务不要求设置）、CP1/CP2 结果。
3. 推送后停下。后续由用户把 api_key 经安全渠道交给 Orion，
   Orion 从远程实测一镜真实关键帧。
