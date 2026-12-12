# TASK-110 文件接口增加第二个根目录

在 service/server.py 文件接口增加根目录白名单：
- root=repo（默认）：仓库根目录，现有行为不变
- root=videoedit：E:\aiWork\微信公众号\视频编辑

list/download/upload 增加可选参数 root，默认 repo。路径仍限定在对应根目录内，拒绝 .. 越界，单文件上限500MB，鉴权不变。
完成后重启服务，自测 root=videoedit 列目录，STATUS记录。
