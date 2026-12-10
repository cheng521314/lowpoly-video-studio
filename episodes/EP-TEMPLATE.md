# 每集生产包格式（EP 模板）

每集一个文件夹 `episodes/epNNN-<slug>/`，由 Orion 在仓库里建好，本地 agent 按里面的 TASK 执行。

## 文件构成

- `script.md` — 文案定稿（用户提供或确认）+ 分镜表（每镜：时长目标、景别、角色与服装、动作、相机、对应台词）
- `episode.json` — 结构化镜头表，构建脚本的输入，字段：
  - `title`、`fps`（24）、`resolution`（[1080,1920]，预览时 [540,960]）
  - `shots[]`：`id`、`duration_sec`、`scene`（场景预设名）、`characters[]`（`asset` 角色文件、`costume` 变体、`animation` 动画名、`position`、`facing`）、`camera`（`shot_size` 全景/中景/特写、`move` 静止/推近/跟摇、`from_pct`/`to_pct` 推近起止占比）、`line`（本镜台词原文）
- `voice/` — 旁白音频（wav 不进 git；逐句一个文件，命名 `line01.wav`…与 shots 一一对应）+ `timing.json`（每句实测时长，agent 合成后回填，构建脚本按它定每镜帧数）。**配音统一按 `tools/NARRATION-TTS.md` 执行**：本机 Qwen3-TTS（模型 D:/AI-Models/Qwen3-TTS-12Hz-1.7B-Base）+ 固定参考音克隆，逐句生成中文旁白；音色变更须用户确认新参考音。
- `TASK.md` — 本集执行指令（构建→预览关键帧回传→全量渲染→合成），含回传点
- `STATUS.md` — 本集回执

## 固定流程

1. 用户给文案分镜 → Orion 建生产包（script.md + episode.json + TASK.md）并推送，给用户提示词
2. 本地用用户的 TTS 按句生成旁白 → 回填 timing.json
3. agent 跑构建脚本出预览关键帧 → 回传 CP → Orion 看图验收
4. 全量渲染（1080×1920）→ 合成（旁白+逐词字幕+BGM/音效）→ 成片留本地，用户亲验

## 字幕

逐词蹦字：WhisperX 对整轨旁白做词级对齐生成时间戳（工具在本地装，属工具链任务，不在本模板内）。
