# TASK-002 舞台模板 v1：角色导入、换装、场景与渲染测速

执行前先读 `AGENTS.md`（注意：Blender 用全路径调用）。回执写到 `tasks/STATUS-002.md`。本任务 3 个回传点，到点立即 commit + push。

## 步骤 0（附带，不阻塞）：Quaternius 重试

- 按更新后的 `assets/ASSETS.md`，从 itch.io（quaternius.itch.io）下载 Ultimate Animated Character Pack，解压到 `assets/local/quaternius-ultimate/`，记录文件统计。
- 仍下不动就记录原因跳过，本步骤结果写进 STATUS 开头一节即可，不设单独回传点。

## 步骤 1：KayKit 资产盘点

- 递归列出 `assets/local/kaykit-adventurers/` 的全部文件，按"角色本体 / 动画 / 配件道具 / 其他"分类，写成清单 `stage/ASSET-INVENTORY.md`：每个文件的相对路径、格式、大小。
- 明确指出：哪个文件是带骨骼的角色本体、动画是内嵌在角色文件里还是独立文件、服装/职业变体有哪些（骑士/法师/盗贼等逐个列出）。
- → **回传点 CP1**：提交 `stage/ASSET-INVENTORY.md` + STATUS（步骤 0 与步骤 1 结果）。

## 步骤 2：舞台模板 v1 + 三张预览图

写一个 bpy 构建脚本 `stage/build_stage_v1.py`，做到：

1. 新建场景，导入主角（KayKit Adventurers 中第一个带骨骼的角色本体，FBX 或 glTF 哪个能完整导入骨骼+动画用哪个，并在 STATUS 里注明用了哪个文件、为什么）。
2. 若动画是独立文件：给主角套上一个待机或走路动画（与角色同骨骼的动画文件直接导入合并；合并不了就在 STATUS 记录现象，改用静态站姿出图，不要卡死在这一步）。
3. 场景：加一块地面、KayKit 或 Kenney 的简单道具 2–3 件（如栅栏/树/箱子），三点布光（主光+补光+轮廓光），背景纯色浅灰。
4. 相机：竖屏构图，预览分辨率 540×960，EEVEE 渲染引擎，GPU。
5. 保存工程到本地 `stage/stage-v1.blend`（大文件不进 git，已被 .gitignore 排除）。
6. 渲染三张预览图到 `renders/`：
   - `task002-a-front.png`：主角全身正面、中景
   - `task002-b-variant.png`：换一个职业/服装变体角色，同机位
   - `task002-c-scene.png`：主角放进 Kenney Castle 或 Nature 的几件场景件中间，全景
- → **回传点 CP2**：提交构建脚本、三张预览图、STATUS 更新（每张图的渲染耗时也记上）。

## 步骤 3：动画渲染测速

- 用步骤 2 的工程，给主角播走路动画，无头渲染连续 24 帧（540×960，EEVEE），输出到本地临时目录（不进 git），记录总耗时与平均单帧耗时。
- 按面积比例换算 1080×1920 的预估单帧耗时，并估算一条 60 秒片（24fps、1440 帧）的总渲染时间，写进 STATUS。
- → **回传点 CP3**：提交最终版 STATUS（含结论：舞台模板是否可用、画面观感自评一句话、测速结论）。

## 禁止

- 不要修改 `assets/local/` 里资产包的原文件；导入/合并都在工程内进行。
- 不要渲染 1080×1920 正式规格，本任务全部用 540×960 预览。
- 步骤 2 的动画合并若报错，按上面写的降级方案走并记录，不要换用清单外工具或插件。
