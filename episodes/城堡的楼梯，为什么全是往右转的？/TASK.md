# EP01 执行任务：《城堡的楼梯，为什么全是往右转的？》

执行前先读 `AGENTS.md`、`episodes/EP-TEMPLATE.md`、本目录 `script.md` 与 `episode.json`。回执写本目录 `STATUS.md`。本任务 3 个回传点。

## CP1：配音 + 动画片段对照表

1. 按 `tools/NARRATION-TTS.md` 用固定音色逐句合成 script.md 的 7 句旁白，wav 存本目录 `配音/line01.wav`…`line07.wav`（不进 git），实测时长写 `配音/timing.json` 并提交。
2. 列出 `Rig_Medium_General.glb` 与 `Rig_Medium_MovementBasic.glb` 里的全部动画片段名，做一张对照表写进 STATUS：本集需要的动作（单手剑攻击、攻击起手、受击/跌倒、倒地、走路、待机）分别对应哪个片段。
   - 找不到语义对应的片段时，用最接近的并在 STATUS 标明"替代"；倒地姿势可用跌倒动画末帧定格。
   - episode.json 里带 PLACEHOLDER 的动画名以本对照表为准替换，不要把占位符直接拿去构建。

## CP2：540×960 预览构建 + 每镜关键帧

1. 写构建脚本 `build_ep001.py`（放本目录）：程序化螺旋楼梯（顺时针版与 S7 用的逆时针镜像版）、Castle Kit 墙体围合、按 episode.json 摆位与相机；每镜帧数 = timing.json 对应句时长 + 0.25 秒。
   - 走路速度按 STAGE-NOTES 做步幅标定；推近终点占比 ≤90%。
   - S5 楼梯中段做 2–3 级明显高低异常的台阶。
2. 以 540×960 渲染每镜 1 张关键帧（取该镜中段帧）到本目录 `分镜/s1.png`…`s7.png`，提交推送，等 Orion 看图验收后再进 CP3（STATUS 里写明"等待验收"，不要自行继续全量渲染）。

## CP3：全量渲染 + 合成（Orion 验收 CP2 后另行通知执行）

1. 1080×1920 全量渲染本集（EEVEE），帧序列留本地。
2. 用 `tools/compose.py` 合成：旁白轨（按 timing 拼接）+ 逐字蹦字字幕，输出 `episodes/城堡的楼梯，为什么全是往右转的？/成片/城堡的楼梯，为什么全是往右转的？.mp4`（不进 git）。
3. ffprobe 核验双流/时长/分辨率；抽 4 张成片帧（含 2 张带字幕帧）提交到本目录 `分镜/final1..4.png`。
4. STATUS 写结论：总渲染耗时、成片时长、本地完整路径、本集未加 BGM 一事明示。

## 禁止

- 不要改 script.md 的旁白文字；不要改标题。
- 不要动 `assets/local/` 原文件；螺旋楼梯在构建脚本里程序化生成，不要去下载外部模型。
- CP2 未获验收前不要执行 CP3。
