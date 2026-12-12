# TASK-110 文件接口双根目录验收

修改 `service/server.py`。三个接口共用固定白名单。省略 root 等同于 `root=repo`，指向仓库。指定 `root=videoedit` 时从 `E:/aiWork/微信公众号/视频编辑` 读写。path 使用相对路径并做 UTF-8 URL 编码。沿用来源 IP 白名单或 Bearer 鉴权，单文件上限 500 MiB。

- 列目录示例 `GET /api/v1/files/list?root=videoedit&path=.`
- 下载示例 `GET /api/v1/files/download?root=videoedit&path=example.bin`
- 上传示例 `POST /api/v1/files/upload?root=videoedit&path=example.bin`，发送二进制请求体并提供 Content-Length。上传会覆盖同名文件。

## 本机自测

- Python 编译和 git diff --check 通过。重启前排队和运行中任务均为 0。仅重启封装服务，PID 2116 → 40320，监听 100.123.190.57:8790。GET /healthz 返回 200 和 `{"ok":true}`。
- 本机 Bearer 请求 videoedit 根目录返回 200，共 26 项，含 25 个目录，已与磁盘核对。省略 root 与显式 repo 的列表一致。
- 在两个根目录分别通过接口上传中文及空格子路径下的 1048832 字节测试文件，下载结果、原始数据和磁盘内容一致。SHA-256 为 `dd7e5c49d123e860c8bb7016bada722b5d0baa37ef8b19d5e270cf2a3000c31d`。切换根目录后读取同一测试路径返回 404。临时文件和目录已清理。
- list、download、upload 无凭据均返回 401，未知、空值或重复 root 返回 400，上级路径、绝对路径和 .git 返回 403。声明 524288001 字节的上传返回 413，原文件未改变。
