# TASK-126 文件接口扩展验收

## CP1 接口已部署

修改 service/server.py，新增三个 POST 接口，沿用 Orion 来源 IP 白名单和 Bearer 鉴权。用户追加授权的火柴人剧场目录已加入根目录白名单。

| 接口 | 参数 | 行为 |
| --- | --- | --- |
| POST /api/v1/files/mkdir | root, path | 递归建目录，重复调用成功，文件冲突返回 409 |
| POST /api/v1/files/move | root, from, to | 同根移动文件或目录，自动建目标父目录，目标冲突及移动到自身子目录返回 409，源缺失返回 404 |
| POST /api/v1/files/delete | root, path | 文件或空目录移入该根的 .trash/YYYY-MM-DD/原相对路径，冲突补时间戳，非空目录返回 409，源缺失返回 404 |

root 可选 repo、videoedit、theater，默认 repo。theater 指向 E:/aiWork/火柴人视频制作/火柴人剧场。新写接口拒绝根目录本身、越界、受保护路径和直接写入或移动回收站，回收站仍可通过原接口查看和下载以核对软删除。日志记录带时区时间、操作、根和路径。既有上传和下载保留 500 MiB 上限。

## 本机自测

1. repo 建立 series/_api_test/a/b，list 可见，重复 mkdir 返回 200。
2. 上传测试文件并改名，下载字节一致。
3. 移到已有目标返回 409，双方内容完整。缺失源返回 404，文件同名 mkdir 和目录移入自身子目录返回 409。空目录可移动至新建父目录。
4. 软删除后原目录不再列出文件，日期目录内文件可下载且字节一致。重复文件名产生带时间戳的独立条目。回收站自身及内部 delete 返回 403。
5. 非空目录 delete 返回 409。文件和空目录测试项全部经软删除清理。
6. 三个新接口均拒绝越界、绝对路径、根目录本身和受保护的配置文件，返回 403。
7. 既有 list、upload、download 回归通过，三个根的 list 均返回 200，healthz 返回 200。
8. theater 实机完成 mkdir、upload、move、download 和 delete，验证回收站内容一致并清理临时目录。

Python 编译检查通过。仅重启 Lowpoly-Video-Studio 封装服务，ComfyUI PID 19312 保持运行。抽查后台日志有 root、路径和时间字段。测试回收站条目保留。
