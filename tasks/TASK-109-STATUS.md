# TASK-109 文件接口交付记录

基于 main 的 a47f294 修改 `service/server.py`。服务仅监听 `http://100.123.190.57:8790`，沿用 trusted_ips 来源 IP 白名单或 Bearer 鉴权。Orion 可直接访问下列接口。path 按 UTF-8 进行 URL 编码，用仓库相对路径，根目录传 `.`。

| 方法与路径 | 用法和返回 |
| --- | --- |
| GET /api/v1/files/list?path=. | JSON 数组，每项含 name、size（字节）、mtime（Unix 秒）、is_dir（布尔值） |
| GET /api/v1/files/download?path=renders/ep03/ep03-bamboo-final.srt | 返回 application/octet-stream 和 Content-Length |
| POST /api/v1/files/upload?path=assets/example.bin | 请求体直接放二进制，提供 Content-Length，不用 multipart 或分块传输。自动创建父目录，完整接收后替换同名文件，返回 `{"ok":true,"size":字节数}` |

上传和下载均按 500 MiB（524288000 字节）限制，按 1 MiB 分块读写。拒绝绝对路径、上级目录、.git 路径、符号链接及 Windows 重解析点。额外保护包含密钥的本机 service/config.json。授权客户端可覆盖仓库中的普通文件，包括代码。

## 本机验收

- `python -m py_compile service/server.py` 和 `git diff --check` 通过。重启前无 queued/running 任务。首次组合命令被执行策略拒绝，复核进程命令行后仅重启封装服务，PID 42316 → 2116。未操作 ComfyUI。
- `curl.exe --noproxy "*" http://100.123.190.57:8790/healthz` 返回 HTTP 200、`{"ok":true}`。本机使用 Bearer 测试，未从 Orion 设备实测白名单。
- GET list 根目录返回 200，共 13 项，包含 assets、renders、service、tasks 等，字段齐全，未列出 .git。列 service 未显示 config.json。
- POST 上传至临时目录下的 `子目录 + 空格/回传.bin` 返回 200、`{"ok":true,"size":2097155}`。GET 下载 200，逐字节一致，SHA-256 为 `b40c160a5d2eab1fb20bd023b1dea082db23a3a4957458aeab51cffcca3af833`。
- 声明 524288001 字节的上传返回 413，原文件下载校验仍一致。零字节覆盖后下载 200，长度 0。自测临时目录已清理。
- 三个接口无凭据均返回 401，正反斜杠上级路径、混合大小写或嵌套 .git、绝对路径及本地配置均返回 403。下载不存在的文件返回 404。
