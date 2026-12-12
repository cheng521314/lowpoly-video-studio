# TASK-109 给本地服务加文件接口

目标：Orion 通过现有服务（100.123.190.57:8790）直接读写仓库文件，不再走GitHub中转。

在 service/server.py 增加（沿用现有鉴权：trusted_ips来源IP白名单）：
1. GET /api/v1/files/list?path=<相对路径> 列目录，返回JSON [{name,size,mtime,is_dir}]
2. GET /api/v1/files/download?path=<相对路径> 下载文件（二进制流）
3. POST /api/v1/files/upload?path=<相对路径> 上传文件（请求体为文件二进制），自动建父目录，返回 {ok,size}

安全：路径限定在仓库根目录内，拒绝 .. 越界；拒绝 .git 目录读写；单文件上限500MB。

完成后重启服务，STATUS记录接口说明与自测结果（list根目录、上传测试文件再下载校验）。
