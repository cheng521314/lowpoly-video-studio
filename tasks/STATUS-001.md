# TASK-001 环境自检与资产下载回执

## CP1 环境自检

| 检查项 | 实测结果 |
| --- | --- |
| Windows | 26H2，内部版本 26300.9974，Pro for Workstations |
| Blender | 5.2.0 LTS，构建 fbe6228777e7。直接运行 blender --version 提示命令不存在。C 盘默认安装目录不存在，部分卸载注册表项访问受限。通过开始菜单快捷方式定位到 D 盘。沙箱内查询无输出，在本机运行以下命令成功。 |
| 显卡和显存 | nvidia-smi --query-gpu=name,memory.total --format=csv 输出 NVIDIA GeForce RTX 5060 Ti, 16311 MiB |
| Python | python --version 输出 Python 3.14.6 |
| Git | git --version 输出 git version 2.55.0.windows.3 |
| 仓库所在磁盘 | E 盘可用 59,285,979,136 字节（约 55.21 GiB） |

```powershell
& 'D:\Blender Foundation\Blender 5.2\blender.exe' --version
```

仓库已克隆到 E:\aiWork\火柴人视频制作\lowpoly-video-studio。首次克隆提示 Could not resolve host: github.com，获准联网后克隆成功。

## CP1 回传阻塞

git add 已暂存回执。执行 git commit -m "TASK-001 CP1: 记录环境自检结果" 失败，输出如下。

```text
Author identity unknown
fatal: unable to auto-detect email address (got '大哥成@dagecheng.(none)')
```

在沙箱外运行 git var GIT_AUTHOR_IDENT 同样失败。回执尚无可推送的提交。已停在 CP1，等待指定 Git 作者姓名和邮箱。CP2 烟雾测试与 CP3 资产下载尚未开始。
用户已指定仓库级 Git 作者身份，现重新提交 CP1。

## CP2 烟雾测试

CP1 提交 24fdd6a 已推送到 origin/main。默认场景无头渲染一帧，PNG 输出位于 renders/task001-smoke.png。Blender 日志在进程启动后 4.812 秒报告 Saved，整条命令耗时 5.351 秒（含启动和退出）。

```powershell
& 'D:\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_x=540; s.render.resolution_y=960; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.filepath='E:/aiWork/火柴人视频制作/lowpoly-video-studio/renders/task001-smoke.png'; bpy.ops.render.render(write_still=True)"
```

## CP3 资产下载与核验

CP2 提交 2cf711d 已推送到 origin/main。PNG 文件头实测 540×960，299557 字节。

下表目录均相对于仓库根目录。每个成功包的本地压缩文件与解压目录同路径，文件名多一个 .zip 后缀。使用 Invoke-WebRequest 下载、Expand-Archive 解压、Get-ChildItem -Recurse -File 递归统计扩展名。.glb 单列，不计入 .gltf。

| 包及版本 | 来源页面 | 服务器下载文件名 | 解压目录 | .blend | .fbx | .gltf | .glb |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| KayKit Adventurers Free 2.0 | https://kaylousberg.itch.io/kaykit-adventurers | KayKit_Adventurers_2.0_FREE.zip | assets/local/kaykit-adventurers/ | 0 | 70 | 31 | 8 |
| City Kit Suburban 2.0 | https://kenney.nl/assets/city-kit-suburban | kenney_city-kit-suburban_20.zip | assets/local/city-kit-suburban/ | 0 | 40 | 0 | 40 |
| Nature Kit 2.1 | https://kenney.nl/assets/nature-kit | kenney_nature-kit.zip | assets/local/nature-kit/ | 0 | 329 | 0 | 329 |
| Castle Kit 2.0 | https://kenney.nl/assets/castle-kit | kenney_castle-kit.zip | assets/local/castle-kit/ | 0 | 76 | 0 | 76 |
| Pirate Kit 2.1 | https://kenney.nl/assets/pirate-kit | kenney_pirate-kit.zip | assets/local/pirate-kit/ | 0 | 72 | 0 | 72 |
| Quaternius Ultimate Animated Character Pack | https://quaternius.com/packs/ultimatedanimatedcharacter.html | 下载受限 | 未解压 | — | — | — | — |

KayKit 的 GitHub 组织接口返回 404，清单所列作者 itch.io 页面提供 Free 2.0。City Kit 取官方 Suburban 包，四个 Kenney 版本号取自包内 License.txt。

Quaternius 首次查询的页面路径返回 404，随后从作者首页找到上表页面。官方 Google Drive 目录可列出 Blends、FBX、glTF、OBJ 等内容，但实际请求 Blends 中的模型及 License.txt 均收到 HTML 页面「Google Drive - Quota exceeded」。按 TASK 步骤 3 跳过。

结论：本机渲染环境齐备，烟雾测试通过。六个首批资产包已就绪五个，缺 Quaternius 角色包。
