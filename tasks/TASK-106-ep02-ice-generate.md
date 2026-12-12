# TASK-106 EP02《古人夏天吃冰》24镜批量生成

## 输入
assets/EP02_v2_古人夏天吃冰_24镜分镜图片/ 下 24 张 PNG（01-24）。

## 任务
用本地 videogen 服务（H3 引擎，纯视频无音轨 audio:false）逐镜图生视频，输出到 renders/ep02-ice/shots/，命名 shot-01.mp4 … shot-24.mp4。每镜约3秒，480x832，24fps。

## 运动提示词（英文，逐镜）
通用后缀：big exaggerated cartoon motion, fast lively movement, camera slowly pushes in, no speech, no subtitles, no text, characters keep same design
1. vendor proudly presents ice bowl to camera, cold vapor rising
2. crowd gathers around ice stall, people pointing in amazement, camera pans right
3. neighbor fans himself furiously, sweat drops flying, shaking head
4. vendor lifts cellar door, cold mist bursts out, neighbor leans in shocked
5. camera glides through ice cellar corridor, mist drifting
6. workers chop ice on frozen river, ice chips flying
7. close-up chisel cracking ice, cracks spreading fast
8. workers tie ice blocks with ropes, ox waiting
9. ox cart carries ice blocks through snowy night, torch flickering
10. workers lower ice block into cellar with ropes
11. cross-section view, camera pushes in toward underground cellar
12. long queue at ice stall, people shuffling forward
13. vendor smashes ice and pours red syrup, splashing
14. customer holds up coin string eagerly
15. crowd reaches for ice bowls, vendor spinning busy
16. official raises chilled wine cup laughing
17. neighbor slumps on steps fanning, sweat pouring
18. neighbor secretly buries ice block in yard at night
19. neighbor digs hole, finds only water, jaw drops
20. vendor laughs and hands ice bowl to neighbor
21. neighbor eats ice happily, vendor crosses arms proudly
22. sunset street, stall closing, people walking away, camera pulls back
23. close-up ice bowl in sunset light, vapor rising
24. night cross-section, moon rises over town, cellar ice intact

## 验收
24 个 mp4 全部生成、无音轨、可播放；完成后在 STATUS 记录并 commit push。失败的镜重试一次，仍失败记录镜号不要卡住全批。
