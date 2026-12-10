# TASK-004 本地配音管线回执

## CP1 · 整合包下载阻塞

git pull --ff-only 成功，本地 main 从 3f3b1ed 快进至 ff1b36a。已读取 AGENTS.md 与 tasks/TASK-004-tts-setup.md。

[GPT-SoVITS 官方 GitHub 仓库 README](https://github.com/RVC-Boss/GPT-SoVITS) 可以访问。Windows 小节的整合包链接指向 lj1995/GPT-SoVITS-windows-package 中的 GPT-SoVITS-v3lora-20250228.7z。从本机对原链接进行了两次连接检查。

```powershell
curl.exe -sSIL --max-time 25 'https://huggingface.co/lj1995/GPT-SoVITS-windows-package/resolve/main/GPT-SoVITS-v3lora-20250228.7z?download=true'
curl.exe -sSIL --connect-timeout 12 --max-time 25 'https://huggingface.co/lj1995/GPT-SoVITS-windows-package/resolve/main/GPT-SoVITS-v3lora-20250228.7z?download=true'
```

```text
curl: (28) Failed to connect to huggingface.co:443 after 20687 ms: Could not connect to server
curl: (28) Connection timed out after 12000 milliseconds
```

两次均未收到 HTTP 响应。当前只能确认本机连接超时，服务器端文件状态待核实。按任务要求在步骤 1 停止。计划安装路径 E:\aiWork\tts\GPT-SoVITS 尚未创建，官方整合包未下载或解压。服务启动、端口连通性、实际运行版本及显存占用均待验证。

## CP2 · 待执行

三句试音未合成。E:\aiWork\tts\test-output 尚未创建，仓库未生成试听 MP3。单句合成耗时、音频时长和 RTF 暂无实测。
