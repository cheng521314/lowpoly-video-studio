# TASK-108 EP03《竹水管》交付回执

基于 main 的 8c35171 和 EDITING-STANDARD.md 制作无字幕版。成片 [ep03-bamboo-final.mp4](../renders/ep03/ep03-bamboo-final.mp4) 时长 **67.708333 秒**，共 1,625 帧，102,458,963 字节。

## 生成与剪辑

- `assets/EP03_竹水管_28镜分镜图片/` 28 张首帧按编号配对文档逐镜动作和通用后缀。本机 MiniMax-H3 请求 duration=3、480×832、audio=false。批处理输出 verified=28, expected=28。每镜 ffprobe 实测 H.264、24 fps、73 帧、3.041667 秒、音轨 0，逐镜解码通过。源片保留在 `renders/ep03/shots/shot-01.mp4` 至 `shot-28.mp4`。
- 第 7 镜生成后很快转成立竹，重跑一次后选首版开头凿竹部分。第 21 镜出现与“一滴不流”矛盾的水柱，原提示重跑两次，选第二版前 16 帧。两镜裁切并运动补偿慢放，核对首、中、尾帧，避开错误动作。第 7 镜末竹管略抬起。其余按旁白裁切或放慢。
- Qwen3-TTS 1.7B Base 从原参考音提取音色向量，按中文原稿逐句合成至 `renders/ep03/tts/01.wav` 至 `28.wav`。Whisper large-v3 复核全部原音，第 14 段“泉沿”重生成后转写为“泉眼”。最终 24 段转写一致，6、8、11、24 段有同音字差异（拖/脱、钎/签、接/街和桐/铜、服/福），未发现整句缺失。机器转写复核，未经人工听审。
- 去首尾空白，atempo=1.1，旁白对齐帧界，310 个汉字净时长 60.708 秒，约 306 字/分。每镜另留 6 帧即 0.25 秒。低音量合成流水、砍竹、凿击、喷水、欢呼和漫画框 pop，音效相对旁白整体 RMS 为 −24.23 dB。
- 硬切，Lanczos 放大居中裁切、轻锐化，libx264 CRF 20。初版 113,286,903 字节，改用 veryslow 和 animation 后 106,124,543 字节。为适配 GitHub 文件大小，4、12、18 镜从源片按同一 CRF 加 VBV 13M/10M 重编码。未加字幕或贴字。逐镜抽取中间帧，1、3、8、16、21、27 镜原画漫画框文字在抽帧中可读。

## 成片核验

`ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,sample_rate:format=duration,size renders/ep03/ep03-bamboo-final.mp4`

- H.264 1080×1920，24/1，1625 帧，67.708333 秒。
- AAC 48000 Hz，67.708333 秒。无字幕流。
- `ffmpeg -v error -xerror -i renders/ep03/ep03-bamboo-final.mp4 -map 0:v -map 0:a -f null -` 完整解码退出 0，错误 0。
- SHA-256 `d73ddc907eb200532f06ddda2c016965c20c5f3de14e87ea79d818a88f8cd574`

## 选用源片和时间线

| 镜号 | 本地服务任务 | 成片起始帧（从 0 起） | 镜长（帧） |
|---|---|---:|---:|
| 01 | task-8aa4728e6cc04289 | 0 | 70 |
| 02 | task-7748e9833be54998 | 70 | 58 |
| 03 | task-566c1b9ce73f46cf | 128 | 71 |
| 04 | task-b7c366457c7a4f78 | 199 | 51 |
| 05 | task-0a65c73b36ba4ade | 250 | 46 |
| 06 | task-51d9417e453d49de | 296 | 34 |
| 07 | task-76c6e4504fc548be | 330 | 47 |
| 08 | task-1e1b3e5aa26e454a | 377 | 61 |
| 09 | task-0ad57d65ee144b70 | 438 | 57 |
| 10 | task-8abdb3c85f084617 | 495 | 58 |
| 11 | task-9ec01baf653a4a94 | 553 | 82 |
| 12 | task-13a80a7ace2444f4 | 635 | 61 |
| 13 | task-86b1eea59b164924 | 696 | 68 |
| 14 | task-5ac0acfd5f54480d | 764 | 60 |
| 15 | task-6d23877a5a3549ff | 824 | 58 |
| 16 | task-0c3a1f12da5a4120 | 882 | 57 |
| 17 | task-f9fb8e75d71b45be | 939 | 51 |
| 18 | task-62b57e7029674686 | 990 | 55 |
| 19 | task-aff3e1d809ce4623 | 1045 | 44 |
| 20 | task-287a7cb914fb492e | 1089 | 44 |
| 21 | task-0de581581e724e3c | 1133 | 59 |
| 22 | task-6b65ae2fc9774e5c | 1192 | 94 |
| 23 | task-3784f10f84e04379 | 1286 | 47 |
| 24 | task-1563995e2d654331 | 1333 | 48 |
| 25 | task-d7b0be91d26b4bbd | 1381 | 57 |
| 26 | task-389cf21123a84771 | 1438 | 59 |
| 27 | task-5b64c046315c49c1 | 1497 | 59 |
| 28 | task-63d9cb465bf9441d | 1556 | 69 |
